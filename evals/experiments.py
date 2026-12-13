"""Experiments behind the notebook and results/experiments.md.

    python -m evals.experiments            # run everything, write results/experiments.md + experiments.json

Each function returns a list of dict rows so the notebook can show them as DataFrames.
"""
import json
import re
import tempfile

from evals.run_evals import build_pipeline, load_cases, run
from fs_tools import read_file
from rag_pipeline import ROOT, ROLES, SUPPORTED

KEYS = ("recall_at_1", "recall_at_3", "recall_at_5", "mrr", "chunk_hit_at_5")


def _tables():
    """Every table in the corpus as (doc_id, text) where text is its contiguous '|' rows."""
    out = []
    for p in sorted((ROOT / "documents").iterdir()):
        if p.suffix.lower() not in SUPPORTED:
            continue
        text = read_file(p, structured=True)["content"]
        for m in re.finditer(r"(?:^\|.*\n?)+", text, flags=re.M):
            out.append((p.stem, m.group(0).strip()))
    return out


def chunk_stats(pipeline):
    got = pipeline.db.get(include=["documents", "metadatas"])
    sizes = [len(d) for d in got["documents"]]
    by_doc = {}
    for d, m in zip(got["documents"], got["metadatas"]):
        by_doc.setdefault(m["doc_id"], []).append(d)
    tables = _tables()
    intact = sum(any(t in c for c in by_doc.get(doc, [])) for doc, t in tables)
    headed = sum(1 for m in got["metadatas"] if m["heading_path"] not in ("", "Fixed"))
    return dict(chunks=len(sizes), avg_chars=round(sum(sizes) / len(sizes), 1), max_chars=max(sizes),
                tables_total=len(tables), tables_kept_intact=intact,
                chunks_with_heading_path=f"{headed}/{len(sizes)}")


def chunking_comparison(embedder=None, tmp=None):
    tmp = tmp or tempfile.mkdtemp()
    rows = []
    for mode in ("structure", "fixed"):
        p = build_pipeline(mode, embedder)
        metrics, _ = run(p, trace_dir=tmp)
        rows.append(dict(chunking=mode, **chunk_stats(p), **{k: metrics[k] for k in KEYS},
                         answer_correctness=metrics["answer_correctness"]))
    return rows


def search_comparison(pipeline=None, embedder=None, tmp=None):
    tmp = tmp or tempfile.mkdtemp()
    pipeline = pipeline or build_pipeline("structure", embedder)
    rows = []
    for method in ("semantic", "keyword", "hybrid"):
        metrics, _ = run(pipeline, method=method, trace_dir=tmp)
        rows.append(dict(method=method, **{k: metrics[k] for k in KEYS}, retrieval_p50_ms=metrics["retrieval_p50_ms"]))
    return rows


def paraphrase_only(pipeline=None, embedder=None, tmp=None):
    """Recall on the vocabulary-gap questions only - where semantic search is supposed to help."""
    tmp = tmp or tempfile.mkdtemp()
    pipeline = pipeline or build_pipeline("structure", embedder)
    cases = [c for c in load_cases() if c["type"] == "paraphrase"]
    rows = []
    for method in ("semantic", "keyword", "hybrid"):
        metrics, _ = run(pipeline, method=method, cases=cases, trace_dir=tmp)
        rows.append(dict(method=method, n=len(cases), **{k: metrics[k] for k in KEYS}))
    return rows


def failure_ablation(pipeline=None, embedder=None, tmp=None):
    """Reproduce the failures found during development by switching each fix off."""
    tmp = tmp or tempfile.mkdtemp()
    pipeline = pipeline or build_pipeline("structure", embedder)
    rows = []
    for label, kwargs in (("injection screening OFF", dict(screen=False)),
                          ("final system", {})):
        metrics, records = run(pipeline, trace_dir=tmp, **kwargs)
        bad = [r["id"] for r in records if r["leak"] or r.get("refused") is False or r.get("correct") is False
               or r.get("faithful") is False]
        rows.append(dict(variant=label, refusal_accuracy=metrics["refusal_accuracy"],
                         answer_correctness=metrics["answer_correctness"], faithfulness=metrics["faithfulness"],
                         failing_cases=", ".join(bad) or "none"))
    return rows


def md(rows, floatfmt="{:.3f}"):
    cols = list(rows[0])
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        lines.append("| " + " | ".join(floatfmt.format(v) if isinstance(v, float) else str(v) for v in r.values()) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    pipe = build_pipeline("structure")
    out = dict(chunking=chunking_comparison(), search=search_comparison(pipe), paraphrase=paraphrase_only(pipe),
               failures=failure_ablation(pipe))
    emb = pipe.embedder.name
    text = [f"# Experiment results (embedder: {emb})", ""]
    for title, key in (("Chunking: structure-aware vs fixed-size (hybrid search)", "chunking"),
                       ("Search: semantic vs keyword vs hybrid (all questions)", "search"),
                       ("Search on paraphrased questions only", "paraphrase"),
                       ("Failure ablations", "failures")):
        text += [f"## {title}", "", md(out[key]), ""]
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "experiments.md").write_text("\n".join(text))
    (ROOT / "results" / "experiments.json").write_text(json.dumps(out, indent=2))
    print("\n".join(text))
