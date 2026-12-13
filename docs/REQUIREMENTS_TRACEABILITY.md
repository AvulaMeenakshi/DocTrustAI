# Requirements traceability

| Requirement | Implementation | Evidence to collect |
|---|---|---|
| Milestone 1 reuse and structure-aware ingestion | fs_tools.py, rag_pipeline.py | compatibility and chunking tests |
| Embeddings, Chroma, BM25, RRF, top five | embeddings.py, rag_pipeline.py | real OpenRouter experiment reports |
| Default deny and retrieval ACL | access_rules.json, rag_pipeline.py | permission tests and regression gate |
| Cited answers and refusal | qa_engine.py | live eval and demo traces |
| Tracing | qa_engine.py | intern and finance demo logs |
| 30+ documents, 4+ departments, 25+ cases | documents/, evals/questions.json | dataset validation |
| Quality and latency gates | evals/run_evals.py, evals/thresholds.json | live metrics and CI artifacts |
| Chunking/search comparison and failure analysis | experiments.ipynb, evals/experiments.py | executed notebook and before/after evidence |
| PR CI | .github/workflows/evals.yml | actual passing and failing PR runs |
| Demo | demo.ipynb, DEMO_SCRIPT.md | 3–4 minute recording |

Thresholds and metadata are project defaults because the supplied brief omits their lists. Faithfulness is an exact-evidence proxy, not independent semantic entailment. Live evaluation is limited to trusted branches with secrets. Role selection is a demo input, not production authentication.
