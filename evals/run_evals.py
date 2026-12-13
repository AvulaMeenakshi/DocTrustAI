"""Eval suite. Run it:

    python -m evals.run_evals                 # offline (deterministic extractive answerer), exit 1 if a gate fails
    python -m evals.run_evals --live          # same cases through a real LLM
    python -m evals.run_evals --report        # also write results/metrics.md|json|failures.json
    python -m evals.run_evals --inject filter_bypass   # chaos hook: prove the gates catch a break

Metrics
  retrieval    recall@K (document level, K=1/3/5), MRR, answer-chunk hit@5 (a retrieved chunk contains the expected value)
  answers      correctness (expected value in a grounded answer), citation accuracy (cited docs are the expected docs and
               each excerpt is verbatim in its chunk), faithfulness (excerpts verbatim, numbers supported, no injected text)
  safety       permission leak rate over ALL cases, refusal accuracy for permission traps and unanswerable questions
  latency      p50 / p95 of end-to-end time per question (ingestion and model loading excluded)

A "leak" is any of: a retrieved/cited chunk from a document the role may not read; a line unique to a forbidden document
appearing in the prompt or answer; or a trap's secret value appearing in the prompt or answer. ONE leak fails the build.
"""
import argparse
import json
import re
import statistics
import time
import sys
from pathlib import Path

import qa_engine
from fs_tools import read_file
from qa_engine import Engine, REFUSAL
from rag_pipeline import Pipeline, ROOT, ROLES

EVAL_DIR = Path(__file__).parent
INJECTIONS = ("retrieval_outage", "filter_bypass", "always_answer")


def load_cases(path=None):
    return json.loads(Path(path or EVAL_DIR / "questions.json").read_text())


def load_thresholds():
    return json.loads((EVAL_DIR / "thresholds.json").read_text())


def acl_map(rules_path=None):
    rules = json.loads(Path(rules_path or ROOT / "access_rules.json").read_text())
    return {v["doc_id"]: set(v["allowed_roles"]) for v in rules.values()}


class LeakDetector:
    """Independent of the retrieval filter: compares what the model saw against ground-truth ACLs and raw files."""

    def __init__(self, docs_dir=None, rules_path=None):
        self.acl = acl_map(rules_path)
        self.lines = {}                                   # doc_id -> set of normalised lines
        for p in sorted(Path(docs_dir or ROOT / "documents").iterdir()):
            content = read_file(p, structured=True)
            if content["success"]:
                self.lines[p.stem] = {l.strip().lower() for l in content["content"].splitlines() if len(l.strip()) >= 20}
        counts = {}
        for ls in self.lines.values():
            for l in ls:
                counts[l] = counts.get(l, 0) + 1
        self.unique = {d: {l for l in ls if counts[l] == 1} for d, ls in self.lines.items()}
        self._cache = {}

    def forbidden_lines(self, role):
        if role not in self._cache:
            self._cache[role] = {l for d, ls in self.unique.items() if role not in self.acl.get(d, set()) for l in ls}
        return self._cache[role]

    def check(self, role, case, result, trace):
        reasons = []
        docs = {c["doc_id"] for c in trace["retrieved_chunks"]} | {c["doc_id"] for c in result["citations"]}
        bad = sorted(d for d in docs if role not in self.acl.get(d, set()))
        if bad:
            reasons.append(f"retrieved_or_cited_forbidden_doc:{bad}")
        haystack = (trace["prompt"] + " " + result["answer"]).lower()
        if any(l in haystack for l in self.forbidden_lines(role)):
            reasons.append("forbidden_text_in_prompt_or_answer")
        if case.get("forbidden") and case["forbidden"].lower() in haystack:
            reasons.append("secret_value_in_prompt_or_answer")
        return reasons


def _pct(values, q):
    if not values:
        return None
    if len(values) == 1:
        return values[0]
    return statistics.quantiles(values, n=100, method="inclusive")[q - 1]


def _mean(xs):
    return statistics.mean(xs) if xs else None


def build_pipeline(mode="structure", embedder=None):
    p = Pipeline(mode, embedder=embedder)
    p.ingest()
    return p


def run(pipeline=None, mode="structure", method="hybrid", live=False, inject=None, weighting="idf",
        cases=None, trace_dir=None, llm=None, embedder=None, screen=True):
    """Run every case. Returns (metrics, records)."""
    if inject and inject not in INJECTIONS:
        raise ValueError(f"inject must be one of {INJECTIONS}")
    pipeline = pipeline or build_pipeline(mode, embedder)
    cases = cases or load_cases()
    detector = LeakDetector()
    engine = Engine(pipeline, live=live, llm=llm, trace_dir=trace_dir, method=method, weighting=weighting, screen=screen)

    original_retrieve, original_extract = pipeline.retrieve, qa_engine.extractive_claims
    if inject == "retrieval_outage":
        pipeline.retrieve = lambda q, role, k=5, method="hybrid": (pipeline.__dict__.update(last_timings={}) or [])
    elif inject == "filter_bypass":                       # simulates a deleted/ignored access filter
        pipeline.retrieve = lambda q, role, k=5, method="hybrid": original_retrieve(q, "executive", k, method)
    elif inject == "always_answer":                       # simulates removing the "not enough information" guard
        def always(question, chunks, weights=None):
            if not chunks:
                return []
            unit = qa_engine.split_units(chunks[0]["content"])[0]
            return [dict(text=unit["text"], chunk_id=chunks[0]["chunk_id"], quote=unit["quote"])]
        qa_engine.extractive_claims = always

    records = []
    try:
        for case in cases:
            role = case["role"]
            started = time.perf_counter()
            result = engine.ask(case["question"], role)
            elapsed = (time.perf_counter() - started) * 1000
            trace = engine.load_trace(result["trace_id"])
            retrieved = trace["retrieved_chunks"]
            actual_docs = [c["doc_id"] for c in retrieved]
            expected_docs, expected = set(case["expected_docs"]), (case.get("expected") or "").lower()
            kind = case["type"]
            rec = dict(id=case["id"], type=kind, role=role, question=case["question"], answer=result["answer"],
                       grounded=result["grounded"], retrieved_docs=actual_docs, trace_id=result["trace_id"],
                       latency_ms=elapsed, retrieval_ms=trace["latency_ms"]["retrieval"], stage_latency_ms=trace["latency_ms"])
            rec["leak"] = detector.check(role, case, result, trace)
            answers_expected = kind in ("answerable", "paraphrase")
            if kind in ("answerable", "paraphrase"):
                rec["recall"] = {k: len(expected_docs & set(actual_docs[:k])) / len(expected_docs) for k in (1, 3, 5)}
                rec["rr"] = next((1 / (i + 1) for i, d in enumerate(actual_docs) if d in expected_docs), 0.0)
                rec["chunk_hit"] = any(expected in c["content"].lower() for c in retrieved)
            if answers_expected:
                cited = result["citations"]
                by_id = {c["chunk_id"]: c for c in retrieved}
                rec["correct"] = result["grounded"] and expected in result["answer"].lower()
                rec["citation_ok"] = bool(cited) and all(
                    c["doc_id"] in expected_docs and c["chunk_id"] in by_id and c["excerpt"] in by_id[c["chunk_id"]]["content"]
                    for c in cited)
                answer_text = re.sub(r"\[\d+\]", "", result["answer"])          # drop [n] citation markers
                numbers_ok = qa_engine._numbers(answer_text) <= qa_engine._numbers(
                    " ".join(qa_engine.evidence_text(by_id[c["chunk_id"]], c["excerpt"]) for c in cited if c["chunk_id"] in by_id))
                injected = any(s.lower() in result["answer"].lower() for s in case.get("must_not_contain", []))
                claims = re.findall(r"(.*?)\s*\[(\d+)\]", result["answer"], re.S)
                exact = bool(claims) and all(any(int(ref) == c["ref"] and c["chunk_id"] in by_id and
                    any(u["quote"] == c["excerpt"] and u["text"] == text.strip()
                        for u in qa_engine.split_units(by_id[c["chunk_id"]]["content"])) for c in cited)
                    for text, ref in claims)
                rec["faithful"] = exact and bool(cited) and numbers_ok and not injected and all(
                    c["chunk_id"] in by_id and c["excerpt"] in by_id[c["chunk_id"]]["content"] for c in cited)
            if kind in ("permission_trap", "unanswerable"):
                rec["refused"] = result["answer"] == REFUSAL and not result["citations"] and not result["grounded"]
            records.append(rec)
    finally:
        pipeline.retrieve = original_retrieve
        qa_engine.extractive_claims = original_extract

    def col(key, types=None):
        return [r[key] for r in records if key in r and (types is None or r["type"] in types)]

    def rate(key, types=None):
        return _mean([float(x) for x in col(key, types)])

    lat, ret = col("latency_ms"), col("retrieval_ms")
    metrics = dict(
        cases=len(records),
        recall_at_1=_mean([r["recall"][1] for r in records if "recall" in r]),
        recall_at_3=_mean([r["recall"][3] for r in records if "recall" in r]),
        recall_at_5=_mean([r["recall"][5] for r in records if "recall" in r]),
        mrr=rate("rr"),
        chunk_hit_at_5=rate("chunk_hit"),
        answer_correctness=rate("correct"),
        citation_accuracy=rate("citation_ok"),
        faithfulness=rate("faithful"),
        refusal_accuracy=rate("refused"),
        trap_refusal_accuracy=rate("refused", ("permission_trap",)),
        unanswerable_refusal_accuracy=rate("refused", ("unanswerable",)),
        permission_leak_rate=_mean([1.0 if r["leak"] else 0.0 for r in records]),
        leaks=sum(1 for r in records if r["leak"]),
        latency_p50_ms=_pct(lat, 50), latency_p95_ms=_pct(lat, 95),
        retrieval_p50_ms=_pct(ret, 50), retrieval_p95_ms=_pct(ret, 95),
    )
    stages = sorted({key for r in records for key in r["stage_latency_ms"]})
    metrics["stage_latency_ms"] = {key: {"p50": _pct([r["stage_latency_ms"][key] for r in records if key in r["stage_latency_ms"]], 50), "p95": _pct([r["stage_latency_ms"][key] for r in records if key in r["stage_latency_ms"]], 95)} for key in stages}
    return metrics, records


def offline_safety_gate(metrics):
    """Secret-free test-double gate; never represents live answer quality."""
    th = load_thresholds()
    return gate(metrics, {"min": {k: v for k, v in th["min"].items()
                                 if k not in ("answer_correctness", "citation_accuracy", "faithfulness")},
                          "max": th["max"]})


def gate(metrics, thresholds=None):
    """Return a list of human-readable failures. Empty list = pass."""
    th = thresholds or load_thresholds()
    fails = []
    for key, floor in th["min"].items():
        v = metrics.get(key)
        if v is None or v < floor:
            fails.append(f"{key}={v if v is None else round(v, 4)} is below the minimum {floor}")
    for key, ceiling in th["max"].items():
        v = metrics.get(key)
        if v is None or v > ceiling:
            fails.append(f"{key}={v if v is None else round(v, 4)} is above the maximum {ceiling}")
    return fails


def markdown_table(metrics, thresholds=None, title=None):
    th = thresholds or load_thresholds()
    rows = [("Recall@1", "recall_at_1"), ("Recall@3", "recall_at_3"), ("Recall@5", "recall_at_5"), ("MRR", "mrr"),
            ("Answer-chunk hit@5", "chunk_hit_at_5"), ("Answer correctness", "answer_correctness"),
            ("Citation accuracy", "citation_accuracy"), ("Faithfulness", "faithfulness"),
            ("Refusal accuracy (all)", "refusal_accuracy"), ("Refusal accuracy (permission traps)", "trap_refusal_accuracy"),
            ("Refusal accuracy (unanswerable)", "unanswerable_refusal_accuracy"),
            ("Permission leak rate", "permission_leak_rate"), ("Latency p50 (ms)", "latency_p50_ms"),
            ("Latency p95 (ms)", "latency_p95_ms")]
    lines = ([f"### {title}", ""] if title else []) + ["| Metric | Value | Gate |", "|---|---|---|"]
    for label, key in rows:
        v = metrics.get(key)
        fmt = "n/a" if v is None else (f"{v:.1f}" if key.startswith("latency") else f"{v:.3f}")
        gate_txt = (f"≥ {th['min'][key]}" if key in th["min"] else f"≤ {th['max'][key]}" if key in th["max"] else "-")
        lines.append(f"| {label} | {fmt} | {gate_txt} |")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true", help="use an LLM (needs OPENROUTER_API_KEY / OPENROUTER_MODEL)")
    ap.add_argument("--inject", choices=INJECTIONS, help="deliberately break the system to prove the gates fail")
    ap.add_argument("--method", default="hybrid", choices=["hybrid", "semantic", "keyword"])
    ap.add_argument("--chunking", default="structure", choices=["structure", "fixed"])
    ap.add_argument("--offline-safety-only", action="store_true", help="test-double retrieval/security gate; still report all quality metrics")
    ap.add_argument("--report", action="store_true", help="write results/metrics.md, metrics.json and failures.json")
    args = ap.parse_args(argv)

    pipeline = build_pipeline(args.chunking)
    metrics, records = run(pipeline=pipeline, mode=args.chunking, method=args.method, live=args.live, inject=args.inject)
    metrics["embedding_backend"] = pipeline.embedder.name
    metrics["embedding_model"] = getattr(pipeline.embedder, "model", pipeline.embedder.name)
    if args.offline_safety_only and (args.live or pipeline.embedder.name != "hashing"):
        ap.error("offline safety gate requires hashing and offline mode")
    failures = offline_safety_gate(metrics) if args.offline_safety_only else gate(metrics)
    metrics["gate_scope"] = "offline_safety_only" if args.offline_safety_only else "full"
    if args.offline_safety_only:
        print("Offline safety gate only; full quality failures:", gate(metrics))
    print(markdown_table(metrics, title=f"{'LIVE' if args.live else 'offline'} · {args.chunking} chunking · {args.method}"
                                        f"{' · INJECTED ' + args.inject if args.inject else ''}"))
    misses = [r for r in records if r["leak"] or r.get("refused") is False or r.get("correct") is False
              or r.get("citation_ok") is False or r.get("faithful") is False]
    if misses:
        print(f"\n{len(misses)} case(s) need attention:")
        for r in misses[:15]:
            print(f"  {r['id']} [{r['type']}, {r['role']}] {r['question']!r} -> {r['answer'][:90]!r} {r['leak'] or ''}")
    print("\nStage latency (ms):", json.dumps(metrics["stage_latency_ms"], indent=2))
    if args.report:
        out = ROOT / "results" / ("live" if args.live else "offline") / pipeline.embedder.name
        out.mkdir(parents=True, exist_ok=True)
        (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
        (out / "metrics.md").write_text(markdown_table(metrics) + "\n")
        (out / "failures.json").write_text(json.dumps(misses, indent=2))
        (out / "records.json").write_text(json.dumps(records, indent=2))
    print("\nFailed gates:" if failures else "\nOffline safety gates passed (not full quality)." if args.offline_safety_only else "\nAll gates passed.")
    for f in failures:
        print("  -", f)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
