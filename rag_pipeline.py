"""Part A - ingestion, structure-aware chunking, access-controlled hybrid retrieval.

    python rag_pipeline.py            # ingest ./documents and print index statistics

Design notes
* Chunks follow document structure: one chunk per heading section; tables are never split;
  oversized sections are packed block by block; every chunk carries its heading path.
* Every chunk stores role_<role> booleans. The role filter is applied INSIDE the vector query
  (Chroma `where`) and to the corpus that BM25 ranks, so restricted text is never scored,
  never fused, and can never reach the model.
* Default deny: a document without an access rule (or with an invalid one) is readable by nobody.
* Embedders: 'openrouter' (text-embedding-3-small, default) or 'hashing'
  (dependency-free bag-of-words vectors, used only for fast unit tests / offline smoke runs).
"""
import hashlib
import json
import logging
import os
import re
import time
import uuid
from pathlib import Path

os.environ.setdefault("ANONYMIZED_TELEMETRY", "False")   # must be set before chromadb is imported
from fs_tools import read_file  # noqa: E402

logging.getLogger("chromadb.telemetry.product.posthog").setLevel(logging.CRITICAL)
log = logging.getLogger("doctrust")
ROOT = Path(__file__).parent
ROLES = ["intern", "employee", "hr_manager", "finance_manager",
         "engineering_lead", "legal_manager", "executive"]
SUPPORTED = (".pdf", ".docx", ".txt", ".md")
MAX_CHUNK_CHARS = 900
FIXED_SIZE, FIXED_OVERLAP = 400, 60
CANDIDATES = 30          # depth of each ranked list before fusion
RRF_K = 60

STOPWORDS = set("""a an the of for to in on at by with from and or but if is are was were be been being do does did
what which who whom whose when where why how much many can could will would should may might must shall it its this
that these those there their they them our we us you your i my me as than then into over under about per also""".split())


# ------------------------------------------------------------------ text utils
def stem(w):
    if len(w) > 5 and w.endswith("ing"):
        w = w[:-3]
    elif len(w) > 4 and w.endswith("ed"):
        w = w[:-2]
    if len(w) > 3 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


def tokens(text, drop_stopwords=False):
    words = re.findall(r"\w+", text.lower())
    if drop_stopwords:
        words = [w for w in words if w not in STOPWORDS]
    return [stem(w) for w in words]


# -------------------------------------------------------------------- chunking
def _blocks(lines):
    """Group lines into blocks. A run of '|' lines is ONE block (a table); any other line is its own block."""
    block, in_table = [], False
    for line in lines:
        if not line.strip():
            continue
        is_table = line.lstrip().startswith("|")
        if is_table and in_table:
            block.append(line)
            continue
        if block:
            yield "\n".join(block)
        block, in_table = [line], is_table
    if block:
        yield "\n".join(block)


def chunk_structure(text, max_chars=MAX_CHUNK_CHARS):
    """Return [(heading_path, body)] - sections split on headings, tables kept whole."""
    sections, path, buf = [], [], []

    def flush():
        if any(l.strip() for l in buf):
            sections.append((" > ".join(path), list(buf)))

    for line in text.splitlines():
        m = re.match(r"^(#{1,6})\s+(.+?)\s*$", line)
        if m:
            flush()
            buf = []
            depth = len(m.group(1))
            path = path[:depth - 1] + [m.group(2)]
        else:
            buf.append(line)
    flush()

    out = []
    for heading, lines in sections:
        current, size = [], 0
        for block in _blocks(lines):
            if current and size + len(block) + 1 > max_chars:
                out.append((heading, "\n".join(current)))
                current, size = [], 0
            current.append(block)
            size += len(block) + 1
        if current:
            out.append((heading, "\n".join(current)))
    return out


def chunk_fixed(text, size=FIXED_SIZE, overlap=FIXED_OVERLAP):
    """Baseline: fixed-size character windows that ignore headings and tables."""
    step = size - overlap
    return [("Fixed", text[i:i + size]) for i in range(0, max(len(text), 1), step) if text[i:i + size].strip()]


# ------------------------------------------------------------------ embeddings
class HashingEmbedder:
    """Deterministic bag-of-words vectors. NOT semantic - only for tests and offline smoke runs."""
    name = "hashing"
    dim = 512

    def encode(self, texts):
        out = []
        for t in texts:
            v = [0.0] * self.dim
            for w in tokens(t, True):
                v[int(hashlib.md5(w.encode()).hexdigest(), 16) % self.dim] += 1.0
            n = sum(x * x for x in v) ** 0.5 or 1.0
            out.append([x / n for x in v])
        return out


from embeddings import OpenRouterEmbedder


def get_embedder(name=None):
    from dotenv import load_dotenv
    load_dotenv(ROOT / '.env')
    name = (name or os.getenv('DOCTRUST_EMBEDDER', 'openrouter')).lower()
    if name == 'hashing':
        return HashingEmbedder()
    if name == 'openrouter':
        return OpenRouterEmbedder()
    raise ValueError("Use 'openrouter' or 'hashing'")


# ------------------------------------------------------------------ access rules
def resolve_rule(filename, rules):
    """Return (metadata, allowed_roles). Anything missing or malformed -> most restrictive: nobody."""
    rule = rules.get(filename)
    stem_ = Path(filename).stem
    if not isinstance(rule, dict):
        log.warning("No access rule for %s - default deny", filename)
        return dict(doc_id=stem_, title=stem_, department="unknown", classification="restricted"), []
    allowed = rule.get("allowed_roles")
    if not isinstance(allowed, list) or any(r not in ROLES for r in allowed):
        log.warning("Invalid allowed_roles for %s - default deny", filename)
        allowed = []
    meta = dict(doc_id=rule.get("doc_id", stem_), title=rule.get("title", stem_),
                department=rule.get("department", "unknown"),
                classification=rule.get("classification", "restricted"))
    return meta, allowed


def rrf(rank_lists, k=RRF_K):
    """Reciprocal rank fusion. rank_lists: list of ordered id lists. Returns {id: fused_score}."""
    fused = {}
    for ranking in rank_lists:
        for pos, cid in enumerate(ranking, start=1):
            fused[cid] = fused.get(cid, 0.0) + 1.0 / (k + pos)
    return fused


# -------------------------------------------------------------------- pipeline
class Pipeline:
    def __init__(self, mode="structure", docs_dir=None, rules_path=None, embedder=None):
        import chromadb
        from chromadb.config import Settings
        self.mode = mode
        self.docs_dir = Path(docs_dir or ROOT / "documents")
        self.rules_path = Path(rules_path or ROOT / "access_rules.json")
        self.embedder = embedder or get_embedder()
        self.client = chromadb.Client(Settings(anonymized_telemetry=False))
        self.db = self.client.create_collection(f"docs_{mode}_{uuid.uuid4().hex[:8]}", metadata={"hnsw:space": "cosine"})
        self._corpus = {}        # role -> (ids, documents, metadatas, BM25Okapi) built from the *filtered* corpus
        self.last_timings = {}
        self.stats = {}

    # ---- ingestion
    def ingest(self):
        # Invalidate old permissions before rebuilding, including on failed ingestion.
        self._corpus.clear()
        old_ids = self.db.get(include=[])["ids"]
        if old_ids:
            self.db.delete(ids=old_ids)
        try:
            rules = json.loads(self.rules_path.read_text()) if self.rules_path.exists() else {}
        except (ValueError, OSError):
            rules = {}
        if not isinstance(rules, dict):
            rules = {}
        rows = []
        for path in sorted(self.docs_dir.iterdir()):
            if path.suffix.lower() not in SUPPORTED:
                continue
            loaded = read_file(path, structured=True)
            if not loaded["success"]:
                raise ValueError(f"{path.name}: {loaded['error']}")
            meta, allowed = resolve_rule(path.name, rules)
            if not allowed:
                continue  # never transmit default-denied content to external embedding provider
            pieces = chunk_fixed(loaded["content"]) if self.mode == "fixed" else chunk_structure(loaded["content"])
            for i, (heading, body) in enumerate(pieces):
                m = dict(meta, heading_path=heading or meta["title"], source_file=path.name, allowed_roles=",".join(allowed))
                m.update({f"role_{r}": (r in allowed) for r in ROLES})
                rows.append((f"{meta['doc_id']}:{i}", body, m))
        if len({r[0] for r in rows}) != len(rows):
            raise ValueError("Duplicate chunk IDs")
        if rows:
            ids, docs, metas = zip(*rows)
            vectors = self.embedder.encode([f"{m['heading_path']}\n{d}" for d, m in zip(docs, metas)])
            self.db.upsert(ids=list(ids), documents=list(docs), metadatas=list(metas), embeddings=vectors)
        self.stats = dict(chunks=len(rows), documents=len({m["doc_id"] for _, _, m in rows}),
                          avg_chars=round(sum(len(b) for _, b, _ in rows) / max(len(rows), 1), 1))
        return len(rows)

    # ---- retrieval
    def _authorized_corpus(self, role):
        """Chunks this role may read, fetched with the access filter *in the query*. Cached per role."""
        if role not in self._corpus:
            from rank_bm25 import BM25Okapi
            got = self.db.get(where={f"role_{role}": True}, include=["documents", "metadatas"])
            texts = [tokens(f"{m['heading_path']} {d}") for d, m in zip(got["documents"], got["metadatas"])]
            bm25 = BM25Okapi(texts) if texts else None
            self._corpus[role] = (got["ids"], got["documents"], got["metadatas"], bm25)
        return self._corpus[role]

    def retrieve(self, question, role, k=5, method="hybrid"):
        """Top-k authorized chunks. method: 'hybrid' | 'semantic' | 'keyword'."""
        t = {}
        if role not in ROLES:
            self.last_timings = dict(access_filter=0.0, semantic=0.0, keyword=0.0, fusion=0.0)
            return []
        s = time.perf_counter()
        ids, docs, metas, bm25 = self._authorized_corpus(role)
        t["access_filter"] = (time.perf_counter() - s) * 1000
        if not ids:
            self.last_timings = dict(t, semantic=0.0, keyword=0.0, fusion=0.0)
            return []

        s = time.perf_counter()
        sem_scores = {}
        if method in ("hybrid", "semantic"):
            q = self.embedder.encode([question])
            res = self.db.query(query_embeddings=q, n_results=min(len(ids), CANDIDATES),
                                where={f"role_{role}": True}, include=["distances"])
            sem_scores = {cid: 1.0 - d for cid, d in zip(res["ids"][0], res["distances"][0])}
        t["semantic"] = (time.perf_counter() - s) * 1000

        s = time.perf_counter()
        kw_scores = {}
        if method in ("hybrid", "keyword"):
            raw = bm25.get_scores(tokens(question))
            kw_scores = {cid: float(sc) for cid, sc in zip(ids, raw) if sc > 0}
        t["keyword"] = (time.perf_counter() - s) * 1000

        s = time.perf_counter()
        sem_rank = sorted(sem_scores, key=lambda c: (-sem_scores[c], c))
        kw_rank = sorted(kw_scores, key=lambda c: (-kw_scores[c], c))[:CANDIDATES]
        if method == "semantic":
            final = {c: sem_scores[c] for c in sem_rank}
        elif method == "keyword":
            final = {c: kw_scores[c] for c in kw_rank}
        else:
            final = rrf([sem_rank, kw_rank])
        t["fusion"] = (time.perf_counter() - s) * 1000
        self.last_timings = t

        lookup = {cid: (d, m) for cid, d, m in zip(ids, docs, metas)}
        out = []
        for cid in sorted(final, key=lambda c: (-final[c], c))[:k]:
            d, m = lookup[cid]
            out.append(dict(chunk_id=cid, doc_id=m["doc_id"], title=m["title"], department=m["department"],
                            classification=m["classification"], heading_path=m["heading_path"],
                            source_file=m["source_file"], content=d,
                            semantic_score=sem_scores.get(cid), keyword_score=kw_scores.get(cid),
                            ranking_score=final[cid]))
        return out


if __name__ == "__main__":
    pipe = Pipeline()
    n = pipe.ingest()
    print(f"Indexed {n} chunks from {pipe.stats['documents']} documents "
          f"(avg {pipe.stats['avg_chars']} chars/chunk, embedder={pipe.embedder.name})")
