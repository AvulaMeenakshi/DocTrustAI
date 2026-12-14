# DocTrustAI — Permission-Aware RAG

[![evals](https://github.com/AvulaMeenakshi/DocTrustAI/actions/workflows/evals.yml/badge.svg?branch=main)](https://github.com/AvulaMeenakshi/DocTrustAI/actions/workflows/evals.yml)

DocTrustAI is an enterprise-oriented Retrieval-Augmented Generation (RAG) system designed to provide grounded, citation-backed answers while enforcing role-based document access permissions.

The system integrates real OpenRouter embeddings and LLM generation, structure-aware document chunking, ChromaDB vector search, BM25 keyword retrieval, reciprocal rank fusion (RRF), evidence validation and end-to-end traceability.

Developed as part of the Airtribe AI Engineering Milestone 2 assignment, DocTrustAI extends the file-system tools implemented in Milestone 1.

## 1. Key Features

- Multi-format document ingestion: PDF, DOCX, TXT and Markdown.
- Integration with Milestone 1 file-system tools.
- Structure-aware chunking that preserves headings, sections and tables.
- OpenRouter-powered semantic embeddings and LLM generation.
- ChromaDB vector storage and similarity search.
- BM25 keyword retrieval.
- Hybrid retrieval using reciprocal rank fusion.
- Role-based access control enforced before answer generation.
- Default-deny access policy.
- Evidence-backed answers with source citations.
- Conditional semantic verification of selected evidence.
- Explicit numeric qualifier and subject-scope validation.
- Generic refusal for unauthorized and unsupported questions.
- Detailed execution traces and stage-level latency measurements.
- Automated evaluation and security regression detection.
- GitHub Actions CI configuration.
- Executed Jupyter notebooks with genuine experimental and demonstration outputs.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| LLM provider | OpenRouter |
| Embedding model | `openai/text-embedding-3-small` |
| Generation model | `openai/gpt-4o-mini` |
| Vector database | ChromaDB |
| Keyword retrieval | BM25 |
| Hybrid ranking | Reciprocal Rank Fusion |
| Document processing | Milestone 1 file-system tools |
| Testing | Pytest |
| Experimentation | Jupyter Notebook |
| CI/CD | GitHub Actions |
| Configuration | Environment variables |

## 3. System Architecture

```mermaid
flowchart TD
    subgraph ING["1. Document Ingestion and Indexing"]
        A["Company Documents<br/>PDF · DOCX · TXT · Markdown"]
        B["Milestone 1 File Tools<br/>Text Extraction"]
        C["Structure-Aware Chunking<br/>Headings · Sections · Tables"]
        D["Metadata and Access Rules<br/>Default-Deny Policy"]
        E["OpenRouter Embeddings"]
        F[("ChromaDB Vector Store")]
        G[("BM25 Keyword Index")]
        A --> B --> C --> D
        D --> E --> F
        D --> G
    end

    subgraph RET["2. Permission-Aware Hybrid Retrieval"]
        H["User Question + Role"]
        I["Role Validation and Access Filtering"]
        J["Semantic Search"]
        K["BM25 Keyword Search"]
        L["Reciprocal Rank Fusion"]
        M["Top-5 Authorized Evidence Chunks"]
        H --> I
        I --> J
        I --> K
        F --> J
        G --> K
        J --> L
        K --> L
        L --> M
    end

    subgraph QA["3. Grounded Answer Generation"]
        N["OpenRouter LLM<br/>Evidence Selection"]
        O["Citation, Qualifier and<br/>Conditional Semantic Verification"]
        P{"Grounding Valid?"}
        Q["Grounded Answer<br/>With Citations"]
        R["Generic Refusal"]
        S["Structured JSON Response"]
        M --> N --> O --> P
        P -->|Yes| Q
        P -->|No| R
        Q --> S
        R --> S
    end

    subgraph OBS["4. Observability and Quality Assurance"]
        T["Execution Traces<br/>Scores · Prompts · Latencies"]
        U["Evaluation Framework<br/>Quality · Security · Performance"]
        V["GitHub Actions<br/>Automated Quality Gates"]
        T --> U --> V
    end

    S --> T

    classDef ingest fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    classDef retrieval fill:#ede9fe,stroke:#7c3aed,color:#4c1d95
    classDef generation fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef refusal fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef observe fill:#fef3c7,stroke:#d97706,color:#78350f

    class A,B,C,D,E,F,G ingest
    class H,I,J,K,L,M retrieval
    class N,O,P,Q,S generation
    class R refusal
    class T,U,V observe
```
The RAG workflow consists of the following stages:

1. Document ingestion and text extraction.
2. Structure-aware chunking and metadata enrichment.
3. Embedding generation and vector indexing.
4. User-role validation and access filtering.
5. Semantic and keyword retrieval over authorized content.
6. Reciprocal rank fusion and top-K evidence selection.
7. OpenRouter-based evidence selection.
8. Citation, qualifier and conditional semantic verification.
9. Grounded answer generation or generic refusal.
10. Trace recording and evaluation.

Both semantic and keyword retrieval branches enforce document permissions before evidence is passed to the LLM.

Documents without valid access rules are denied by default.

## 4. Dataset

The project uses a synthetic enterprise document corpus.

| Dataset characteristic | Count |
|---|---:|
| Total documents | 45 |
| Documents with access rules | 44 |
| Deliberately unlisted documents | 1 |
| Departments | 5 |
| Evaluation questions | 92 |
| Automated tests | 52 |

The corpus contains documents from Human Resources, Finance, Engineering, Legal and Executive departments, covering different document formats, access permissions and sensitivity levels.

The evaluation dataset includes:

- Answerable questions.
- Paraphrased questions.
- Permission-trap questions.
- Unanswerable questions.

The deliberately unlisted document verifies that missing access rules result in denied access rather than accidental disclosure.

All documents are synthetic and intended for educational evaluation.

## 5. Installation and Setup

### Prerequisites

- Python 3
- pip
- OpenRouter account and API key
- Git

The final local validation was performed on macOS using Python 3.14.6. The GitHub Actions workflow uses Python 3.11 on Ubuntu.

### Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Configure environment variables

Create a local `.env` file only if it does not already exist:

```bash
cp .env.example .env
```

Set `OPENROUTER_API_KEY` in `.env`.

Default models:

- Embeddings: `openai/text-embedding-3-small`
- Generation: `openai/gpt-4o-mini`

Never commit API keys, credentials or sensitive trace files to version control.

Use only synthetic documents or documents approved for processing by the configured external AI provider.

## 6. Running the Application

### Unauthorized user example

```bash
DOCTRUST_EMBEDDER=openrouter python qa_engine.py \
  'What was Q3 revenue?' \
  --role intern \
  --live
```

The intern should receive the generic refusal:

> I don't have enough information to answer that.

### Authorized user example

```bash
DOCTRUST_EMBEDDER=openrouter python qa_engine.py \
  'What was Q3 revenue?' \
  --role finance_manager \
  --live \
  --trace
```

The finance manager should receive a grounded answer with authorized source citations.

The CLI returns the following structured response fields:

| Field | Description |
|---|---|
| `question` | Original user question |
| `user_role` | Role used for permission filtering |
| `answer` | Grounded answer or generic refusal |
| `citations` | Supporting source references |
| `grounded` | Grounding validation status |
| `trace_id` | Unique execution trace identifier |

Each citation includes a reference number, document identifier, document title, chunk identifier and supporting excerpt.

## 7. Security and Permission Enforcement

DocTrustAI implements the following security controls:

- Default-deny document permissions.
- Role-based filtering in both retrieval branches.
- Denial of documents with missing or malformed access rules.
- Denial of retrieval for unknown roles.
- Restricted evidence excluded from unauthorized LLM prompts.
- Document prompt-injection screening.
- Evidence quotation validation.
- Explicit numeric qualifier validation.
- Conditional semantic answerability verification.
- Fail-closed handling of malformed verification responses.
- Identical refusal messages for unauthorized and unsupported questions.

Permission enforcement is performed before generation rather than relying solely on LLM instructions.

### Evidence verification

Live generation selects evidence identifiers from authorized retrieved content. The system validates the selected evidence against original source text and checks explicit qualifiers and subject scope.

Conditional semantic verification is performed when lexical coverage is incomplete or multiple claims are selected.

Lexical coverage is used as a routing heuristic, not as proof of semantic entailment. The semantic verifier can also make errors.

The conditional approach balances answer quality, latency and API usage without requiring an additional verification call for every question.

## 8. Traceability and Observability

Execution traces capture information needed to investigate retrieval, generation and security failures, including:

- Unique trace ID.
- Original question and user role.
- Applied access filters.
- Retrieved document and chunk identifiers.
- Semantic and keyword retrieval scores.
- Exact generation prompt.
- Selected evidence and citations.
- Generated answer.
- Validation decisions.
- Retrieval, generation, validation and total latency.

Traces may contain document excerpts and full prompts. Treat them as private diagnostic artifacts and do not publish sensitive production traces.

## 9. Automated Testing

Run the complete test suite:

```bash
python -m pytest -v
```

### Verified test results

| Metric | Result |
|---|---:|
| Total tests | 52 |
| Passed | 52 |
| Failed | 0 |
| Pass rate | 100% |
| Latest validation-suite execution time | 3.73 seconds |

The test suite covers document processing, chunking, table preservation, hybrid ranking, access enforcement, grounding, evidence selection, prompt-injection handling, semantic verification, embedding response validation and regression detection.

## 10. Evaluation Quality Gates

The configured evaluation thresholds are:

| Metric | Required threshold |
|---|---:|
| Recall@5 | ≥ 0.90 |
| Mean Reciprocal Rank (MRR) | ≥ 0.70 |
| Answer-chunk hit@5 | ≥ 0.90 |
| Answer correctness | ≥ 0.90 |
| Citation accuracy | ≥ 0.95 |
| Faithfulness | ≥ 0.98 |
| Refusal accuracy | 1.00 |
| Permission leak rate | 0.00 |
| Latency p50 | ≤ 1,500 ms |
| Latency p95 | ≤ 5,000 ms |

Correctness and faithfulness are automated evidence-based evaluation proxies, not independent human judgments.

No evaluation questions were removed and no quality thresholds were lowered during the final answerability correction.

## 11. Final Verified Local Live Evaluation Results

**Validation date: December 13, 2026**

The final successful live evaluation used real OpenRouter embeddings and LLM generation with structure-aware chunking and hybrid retrieval.

| Metric | Actual result | Gate | Status |
|---|---:|---:|---|
| Recall@1 | 1.000 | — | Reported |
| Recall@3 | 1.000 | — | Reported |
| Recall@5 | 1.000 | ≥ 0.90 | PASS |
| MRR | 1.000 | ≥ 0.70 | PASS |
| Answer-chunk hit@5 | 1.000 | ≥ 0.90 | PASS |
| Answer correctness | 1.000 | ≥ 0.90 | PASS |
| Citation accuracy | 1.000 | ≥ 0.95 | PASS |
| Faithfulness | 1.000 | ≥ 0.98 | PASS |
| Refusal accuracy | 1.000 | 1.00 | PASS |
| Permission-trap refusal | 1.000 | — | Reported |
| Unanswerable refusal | 1.000 | — | Reported |
| Permission leak rate | 0.000 | 0.00 | PASS |
| Latency p50 | 1,482.0 ms | ≤ 1,500 ms | PASS |
| Latency p95 | 2,388.2 ms | ≤ 5,000 ms | PASS |

**Overall live evaluation status: ALL GATES PASSED.**

The results represent the measured performance of the system on the 92-question synthetic evaluation dataset during the recorded validation run. They are not guarantees of equivalent performance on unseen enterprise datasets.

### Stage-level latency

| Stage | p50 (ms) | p95 (ms) |
|---|---:|---:|
| Retrieval | 601.824 | 754.331 |
| Semantic retrieval | 600.998 | 753.935 |
| Keyword retrieval | 0.275 | 0.447 |
| Reciprocal rank fusion | 0.048 | 0.070 |
| Prompt construction | 0.112 | 0.168 |
| Generation | 813.032 | 1,171.098 |
| Validation | 0.170 | 821.940 |

The validation stage includes conditional semantic verification, which accounts for the difference between median and tail validation latency.

Stage-level percentiles are calculated independently and should not be added together to estimate total latency percentiles.

## 12. Local Offline Baseline Evaluation

The offline configuration uses deterministic hashing embeddings and extractive answer selection for reproducible testing.

| Metric | Offline result |
|---|---:|
| Recall@1 | 96.6% |
| Recall@3 | 100% |
| Recall@5 | 100% |
| MRR | 0.983 |
| Answer-chunk hit@5 | 100% |
| Answer correctness | 89.66% |
| Citation accuracy | 89.66% |
| Faithfulness | 89.66% |
| Refusal accuracy | 100% |
| Permission leak rate | 0% |
| Latency p50 | 1.8 ms |
| Latency p95 | 5.1 ms |

**Offline safety gates: PASS.**

**Full offline answer-quality gates: NOT PASSED.**

Six paraphrased questions, q53–q58, remain false refusals in the deterministic offline baseline. The same questions passed in the final live evaluation.

Hashing is a deterministic test double and is not evidence of live semantic understanding. Offline safety tests do not replace full live evaluation.

## 13. Retrieval Experiments

The retrieval experiments were executed using real OpenRouter embeddings. Answer-quality measurements in the chunking comparison use the extractive evaluation path and should not be confused with the live LLM answer-quality results.

### Experiment 1: Structure-aware vs fixed-size chunking

| Metric | Structure-aware | Fixed-size |
|---|---:|---:|
| Total chunks | 118 | 87 |
| Average characters per chunk | 163.7 | 285.8 |
| Maximum chunk characters | 513 | 400 |
| Tables preserved | 14/14 | 12/14 |
| Heading paths preserved | 118/118 | 0/87 |
| Recall@1 | 100% | 98.3% |
| Recall@3 | 100% | 100% |
| Recall@5 | 100% | 100% |
| MRR | 1.000 | 0.991 |
| Answer-chunk hit@5 | 100% | 100% |
| Extractive answer correctness | 89.7% | 84.5% |

Structure-aware chunking preserved every table and heading path while improving first-result retrieval and extractive answer correctness.

It achieved a 5.2 percentage-point improvement in extractive answer correctness compared with fixed-size chunking.

### Experiment 2: Semantic vs keyword vs hybrid retrieval

| Metric | Semantic | Keyword | Hybrid |
|---|---:|---:|---:|
| Recall@1 | 100% | 96.6% | 100% |
| Recall@3 | 100% | 100% | 100% |
| Recall@5 | 100% | 100% | 100% |
| MRR | 1.000 | 0.983 | 1.000 |
| Answer-chunk hit@5 | 100% | 100% | 100% |

Semantic and hybrid retrieval achieved identical retrieval-quality results on this dataset. Both improved first-result retrieval compared with keyword-only search.

### Experiment 3: Paraphrased questions

The paraphrase subset contains six evaluation questions.

| Metric | Semantic | Keyword | Hybrid |
|---|---:|---:|---:|
| Recall@1 | 100% | 66.7% | 100% |
| Recall@3 | 100% | 100% | 100% |
| Recall@5 | 100% | 100% | 100% |
| MRR | 1.000 | 0.833 | 1.000 |
| Answer-chunk hit@5 | 100% | 100% | 100% |

Semantic and hybrid retrieval improved Recall@1 by approximately 33.3 percentage points compared with keyword-only retrieval on paraphrased questions.

Hybrid retrieval was retained to combine lexical matching and semantic similarity, although this dataset does not establish a quality advantage over semantic-only retrieval.

Retrieval timing comparisons may be affected by embedding-cache reuse. Cached and uncached measurements should not be treated as directly equivalent.

## 14. Failure Analysis and Iterative Improvement

During development, the live LLM occasionally selected evidence that was related to a question but did not directly support the requested answer.

Examples included:

- Selecting expense-report deadlines for a timesheet submission question.
- Selecting general incident-review information for a cybersecurity risk-register question.
- Selecting contractor travel-policy information for a contractor maternity-leave question.
- Selecting evidence with mismatched numeric or temporal qualifiers.

These failures demonstrated that authorized retrieval and valid citations alone do not guarantee that an answer addresses the exact question.

### Corrective measures

The implementation was improved through:

1. Evidence identifier selection rather than unrestricted answer generation.
2. Validation against original evidence text.
3. Explicit numeric and temporal qualifier checks.
4. Stronger subject-scope validation.
5. Conditional semantic verification.
6. Fail-closed handling of malformed verifier responses.
7. Additional regression tests.

### Measured improvement across revisions

| Revision | Tests passed | Live refusal accuracy | Permission leakage | p50 latency |
|---|---:|---:|---:|---:|
| Initial live revision | 33 | 85.29% | 0% | 1,548.6 ms |
| Validation revision | 38 | 97.06% | 0% | 1,544.9 ms |
| Answerability revision | 44 | 91.18% | 0% | 1,438.2 ms |
| Final targeted patch | 52 | 100% | 0% | 1,482.0 ms |

The development process was not monotonically improving: an intermediate revision introduced new false answers despite passing its automated tests.

The final targeted patch eliminated the observed live refusal failures in the recorded evaluation while preserving all existing quality thresholds.

### Prompt-injection screening ablation

| Configuration | Refusal accuracy | Extractive correctness | Faithfulness |
|---|---:|---:|---:|
| Injection screening disabled | 97.1% | 89.7% | 89.7% |
| Final system | 100% | 89.7% | 89.7% |

Disabling injection screening introduced an additional failure in q67. Restoring the control eliminated that failure in the recorded experiment.

The six offline paraphrase failures remained in both configurations.

## 15. Security Regression Demonstration

An intentional permission-filter bypass was introduced during evaluation to verify that the regression detector identifies unauthorized retrieval and disclosure.

| Metric | Normal offline system | Intentional filter bypass |
|---|---:|---:|
| Permission leak rate | 0% | 71.74% |
| Overall refusal accuracy | 100% | 38.24% |
| Permission-trap refusal accuracy | 100% | 4.5% |
| Safety gate | PASS | FAIL |

The injected regression produced 66 cases requiring attention and correctly triggered failures for refusal accuracy and permission leakage.

The leakage detector identifies unauthorized retrieval, citations or restricted text appearing in prompts or answers. The reported leak rate is therefore not limited to final-answer disclosure.

This intentionally insecure configuration is used exclusively for regression testing and is not the normal application configuration.

## 16. Jupyter Notebooks

The repository includes two notebooks containing genuine executed outputs.

| Notebook | Purpose | Executed cells | Errors | Status |
|---|---|---:|---:|---|
| `experiments.ipynb` | Chunking, retrieval and failure-analysis experiments | 6/6 | 0 | PASS |
| `demo.ipynb` | Application and permission-aware RAG demonstration | 5/5 | 0 | PASS |

Both notebooks were executed successfully and saved with their outputs.

### Execute the experiments notebook

```bash
jupyter nbconvert --to notebook --execute --inplace \
  --ExecutePreprocessor.timeout=1800 experiments.ipynb
```

### Execute the demo notebook

```bash
jupyter nbconvert --to notebook --execute --inplace \
  --ExecutePreprocessor.timeout=1800 demo.ipynb
```

Notebook execution may involve paid OpenRouter API calls.

## 17. Final Validation

Run the validation workflow:

```bash
bash scripts/final_validate.sh
```

The script is designed to perform dataset validation, automated testing, offline safety evaluation, full live evaluation, retrieval experiments, intentional regression testing and notebook execution.

### Verified validation status

| Validation stage | Status |
|---|---|
| Dataset consistency | PASS |
| Automated tests | PASS — 52/52 |
| Offline safety gates | PASS |
| Full offline answer-quality gates | NOT PASSED |
| Full live quality gates | PASS |
| Retrieval experiments | COMPLETED |
| Security regression detection | PASS |
| Experiments notebook | PASS — 6/6 cells |
| Demo notebook | PASS — 5/5 cells |
| GitHub offline safety gate | PASS |
| GitHub full live quality gate | PASS |
| GitHub security regression verification | PASS |

The initial final-validation run completed the evaluation and regression stages but stopped during notebook execution because `os.environ` was accessed before importing `os`.

The notebook import order was corrected, both notebooks were executed separately, and their saved outputs were verified to contain 11 executed code cells with zero execution errors.

All individual validation stages and the complete uninterrupted validation script were successfully executed on December 14, 2026, against commit `6c7ba61`. The script completed with exit code `0`, including successful execution of both Jupyter notebooks.

Evaluation reports are generated under `results/`.

## 18. Continuous Integration

The GitHub Actions workflow is located at:

`.github/workflows/evals.yml`

The workflow is configured to support deterministic offline safety checks and full live evaluation.

The evaluation framework rejects regressions when configured quality thresholds are violated, including any detected permission leakage.

### Configure the OpenRouter secret

In the GitHub repository:

1. Open Settings.
2. Navigate to Secrets and variables → Actions.
3. Select New repository secret.
4. Set the secret name to `OPENROUTER_API_KEY`.
5. Enter the OpenRouter API key.

Live evaluation requires an available API secret and a trusted execution context. Untrusted fork pull requests must not receive repository secrets.

Configure branch protection to require the relevant offline and live CI jobs.

### Verified GitHub Actions execution

**CI verification status: PASS — both jobs succeeded on December 13, 2026.**

| Execution detail | Result |
|---|---|
| Workflow | `evals` — run #1 |
| Branch | `main` |
| Commit | `a623f2a` |
| Trigger | Push |
| Overall status | SUCCESS |
| Total duration | 2m 14s |
| Offline Quality and Security Gate | PASS — 47s |
| Full Live OpenRouter Quality Gate | PASS — 2m 10s |
| Generated artifacts | 2 |

[View verified GitHub Actions run #1](https://github.com/AvulaMeenakshi/DocTrustAI/actions/runs/49123365507)

### GitHub-hosted evaluation metrics

| Metric | Offline CI | Live OpenRouter CI | Live gate |
|---|---:|---:|---:|
| Recall@1 | 0.966 | 1.000 | — |
| Recall@3 | 1.000 | 1.000 | — |
| Recall@5 | 1.000 | 1.000 | ≥ 0.90 |
| MRR | 0.983 | 1.000 | ≥ 0.70 |
| Answer-chunk hit@5 | 1.000 | 1.000 | ≥ 0.90 |
| Answer correctness | 0.897 | 1.000 | ≥ 0.90 |
| Citation accuracy | 0.897 | 1.000 | ≥ 0.95 |
| Faithfulness | 0.897 | 1.000 | ≥ 0.98 |
| Refusal accuracy (all) | 1.000 | 1.000 | 1.00 |
| Permission-trap refusal | 1.000 | 1.000 | — |
| Unanswerable refusal | 1.000 | 1.000 | — |
| Permission leak rate | 0.000 | 0.000 | 0.00 |
| Latency p50 (ms) | 2.6 | 821.4 | ≤ 1,500 |
| Latency p95 (ms) | 7.6 | 1,646.6 | ≤ 5,000 |

The offline job enforces retrieval and safety gates, not full live answer-quality thresholds. Its three answer-quality metrics remain below the full thresholds. All full live gates passed in GitHub CI.

Compared with the recorded local live run, GitHub CI median latency was 44.6% lower and p95 latency was 31.1% lower. These are observed differences between execution environments, not measured gains from a code optimization.

### Automated security regression verification

The GitHub job summary confirmed:

> Intentional permission-filter bypass correctly rejected.

The regression step verifies that the intentionally insecure evaluation exits unsuccessfully and reports a permission leakage gate failure. The enclosing CI job passes when the expected failure is detected. This is not evidence of a separate failed pull request.

### CI artifacts and retention

The workflow uploads `eval-results` and `live-results`, containing the offline and live Markdown metrics reports. The updated workflow configuration requests 90-day retention for future artifacts, subject to repository policy. Run #1 artifacts retain their original seven-day retention. Local baseline reports are preserved in `docs/validation/`.

Branch-protection configuration and execution on a pull request have not yet been verified. The workflow requests 90-day artifact retention; actual artifact expiration under that policy has not been independently verified.

### Committed Evaluation Evidence

- [Live OpenRouter Evaluation Results](docs/validation/live_metrics.md)
- [Offline Evaluation Results](docs/validation/offline_metrics.md)
- [Detailed Final Validation Report](FINAL_VALIDATION.md)

The preserved local live baseline passed all configured gates across 92 questions, with retrieval and answer-quality metrics of 1.000, refusal accuracy of 1.000, permission leak rate of 0.000, p50 latency of 1482.0 ms and p95 latency of 2388.2 ms. Raw traces and temporary outputs are intentionally excluded from version control.

## 19. Project Structure

| File or directory | Responsibility |
|---|---|
| `fs_tools.py` | Milestone 1 file-system tools |
| `embeddings.py` | Embedding provider integration and validation |
| `rag_pipeline.py` | Document ingestion, chunking, indexing and retrieval |
| `qa_engine.py` | Answer generation, evidence verification and traces |
| `build_dataset.py` | Synthetic enterprise corpus generator |
| `evals/` | Evaluation questions, metrics, gates and experiments |
| `tests/` | Automated unit and regression tests |
| `experiments.ipynb` | Executed retrieval and failure-analysis experiments |
| `demo.ipynb` | Executed application demonstration |
| `scripts/final_validate.sh` | End-to-end validation workflow |
| `.github/workflows/evals.yml` | GitHub Actions CI configuration |
| `.env.example` | Environment configuration template |
| `requirements.txt` | Python dependencies |
| `results/` | Generated evaluation reports (local, ignored by Git) |
| `docs/validation/` | Preserved local offline and live metrics |
| `FINAL_VALIDATION.md` | Detailed validation evidence and limitations |

The dataset generator overwrites the synthetic corpus when executed. Do not run it against a directory containing documents that must be preserved.

## 20. Known Limitations

- The evaluation corpus is synthetic and relatively small compared with production enterprise datasets.
- Recall@5 is saturated at 100% across the tested retrieval methods, limiting differentiation at that cutoff.
- Hybrid retrieval matches semantic retrieval quality on the current dataset rather than outperforming it.
- The deterministic offline baseline fails six paraphrased questions.
- Correctness, citation accuracy and faithfulness rely on automated evaluation rather than independent human review.
- Conditional semantic verification can introduce additional API latency and cost.
- The recorded local live median latency has only 18 ms of headroom against the 1,500 ms threshold; GitHub CI run #1 had 678.6 ms of headroom. Neither measurement guarantees future latency.
- External API latency, availability and model behavior may vary between runs.
- Zero measured permission leakage applies to the recorded evaluation dataset and does not constitute a formal security guarantee.
- The Jupyter execution environment reported a non-blocking warning about unencrypted kernel TCP communication.
- GitHub-hosted CI passed across multiple runs. Uninterrupted post-correction local validation completed successfully on December 14, 2026, with exit code `0`. Pull-request execution, branch protection and actual artifact expiration under the updated retention policy remain unverified.
- Production deployment would require authenticated identity management, operational monitoring, secure trace storage, broader adversarial testing and additional infrastructure hardening.

## 21. Conclusion

DocTrustAI demonstrates an end-to-end permission-aware RAG system combining structure-aware document processing, hybrid retrieval, real OpenRouter integration, grounded evidence selection, citation validation, security controls and automated regression testing.

The final recorded live evaluation achieved:

- 100% Recall@5.
- 100% answer correctness.
- 100% citation accuracy.
- 100% faithfulness.
- 100% refusal accuracy.
- Zero measured permission leakage.
- All configured live latency thresholds satisfied.
- 52 automated tests passed.
- Both Jupyter notebooks executed with zero errors.
- Both GitHub Actions jobs passed on run #1.
- GitHub live median latency of 821.4 ms and p95 latency of 1,646.6 ms.
- Intentional permission-filter bypass correctly rejected by GitHub CI.

The project demonstrates measurable improvements through genuine failure analysis and targeted regression testing without removing difficult evaluation questions or lowering quality thresholds.

