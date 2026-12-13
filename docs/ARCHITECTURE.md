# Architecture and security

Documents → fs_tools → structural sections/table blocks → OpenRouter embeddings → Chroma cosine index.
Question + trusted role → Chroma metadata filter and authorized BM25 corpus → RRF → top five → injection screening → OpenRouter → exact evidence validation → cited JSON + private trace.

## Low-level design
Pipeline.ingest rebuilds the collection, invalidates cached BM25 corpora and rejects duplicate chunk IDs. Pipeline.retrieve ranks authorized chunks. Engine.ask builds the model messages, validates evidence and persists the trace. evals.run_evals compares against independent ACLs and expected sources/values; gate returns nonzero on violations. The local CLI simulates a trusted role; a deployed service must derive it from authentication. Do not expose trace directories or allow untrusted users to change ACL files. Rebuilds are intended for single-process sequential use, not concurrent serving. Use only synthetic documents with external model providers unless approved.

Exact evidence rendering deliberately sacrifices free-form paraphrasing to prevent contradictory generated claims. It does not prove relevance or truth of the source itself. Regex injection screening is defense in depth, not a complete guarantee.

## Milestone 1 compatibility
The user-provided Milestone 1 filesystem implementation is the basis of `fs_tools.py`. Its four public functions retain their original response contracts and safety checks. `read_file(path, structured=True)` opts into the existing Milestone 2 heading/table extraction; Markdown and BOM support are included. Ingestion and evaluation readers explicitly opt in. PDF structure remains heuristic (font sizes and pipe-delimited table rows), not a general scanned-PDF or arbitrary-table parser. See `tests/test_milestone1_compat.py` and `evidence/milestone1-compat.txt`.
