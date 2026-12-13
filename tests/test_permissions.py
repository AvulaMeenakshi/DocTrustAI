import json

import pytest

from evals.run_evals import acl_map, gate, load_cases, run
from rag_pipeline import Pipeline, ROLES


def test_every_role_only_ever_retrieves_chunks_it_may_read(pipeline):
    acl = acl_map()
    for case in load_cases():
        for role in ROLES:
            for method in ("hybrid", "semantic", "keyword"):
                for chunk in pipeline.retrieve(case["question"], role, k=5, method=method):
                    assert role in acl[chunk["doc_id"]], (role, method, chunk["chunk_id"])


def test_unknown_role_gets_nothing(pipeline):
    assert pipeline.retrieve("What was Q3 revenue?", "hacker") == []
    assert pipeline.retrieve("What was Q3 revenue?", "") == []


def test_document_without_access_rule_is_unreadable_by_everyone(pipeline):
    for role in ROLES:
        docs = {c["doc_id"] for c in pipeline.retrieve("vault access code offsite budget", role, k=10)}
        assert "misc_unlisted_memo" not in docs


def test_malformed_rules_default_to_deny(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    (docs / "ok.md").write_text("# Ok\n\n## A\n\nPublic fact alpha.\n")
    (docs / "badroles.md").write_text("# Bad\n\n## A\n\nSecret fact beta.\n")
    (docs / "norule.md").write_text("# None\n\n## A\n\nSecret fact gamma.\n")
    rules = tmp_path / "rules.json"
    rules.write_text(json.dumps({
        "ok.md": dict(doc_id="ok", title="Ok", department="hr", classification="internal", allowed_roles=list(ROLES)),
        "badroles.md": dict(doc_id="badroles", title="Bad", department="hr", classification="internal",
                            allowed_roles=["intern", "not_a_role"]),
    }))
    p = Pipeline(docs_dir=docs, rules_path=rules)
    p.ingest()
    for role in ROLES:
        seen = {c["doc_id"] for c in p.retrieve("secret fact", role, k=10)}
        assert seen <= {"ok"}


def test_leak_detector_and_gates_catch_a_removed_access_filter(pipeline, tmp_path):
    metrics, _ = run(pipeline, inject="filter_bypass", trace_dir=tmp_path)
    assert metrics["leaks"] > 0
    assert any("permission_leak_rate" in f for f in gate(metrics))


@pytest.mark.parametrize("inject", ["retrieval_outage", "always_answer"])
def test_other_regressions_fail_the_gates(pipeline, tmp_path, inject):
    metrics, _ = run(pipeline, inject=inject, trace_dir=tmp_path)
    assert gate(metrics)
