# DocTrustAI — Final Validation Report

**Validation date:** December 13, 2026  
**Project:** DocTrustAI — Permission-Aware RAG  
**Assignment:** Airtribe AI Engineering — Milestone 2  
**Author:** Avula Meenakshi

## 1. Executive Summary

DocTrustAI has successfully completed its automated test suite, live OpenRouter quality evaluation, retrieval experiments, intentional security regression testing and individual Jupyter notebook execution.

The final recorded live evaluation passed all configured quality gates without lowering thresholds or removing evaluation questions.

| Validation component | Final status |
|---|---|
| Dataset consistency | PASS |
| Automated tests | PASS — 52/52 |
| Offline safety gates | PASS |
| Full offline answer-quality gates | NOT PASSED |
| Full live OpenRouter quality gates | PASS |
| Retrieval experiments | COMPLETED |
| Failure ablation experiments | COMPLETED |
| Security regression detection | PASS |
| Experiments notebook | PASS — 6/6 cells |
| Demo notebook | PASS — 5/5 cells |
| Uninterrupted final validation script | PASS — exit code 0 |
| GitHub-hosted CI | PASS — both jobs, run #1 |

## 2. Validation Environment

| Component | Configuration |
|---|---|
| Operating system | macOS |
| Python | 3.14.6 |
| Pytest | 9.2.0 |
| Virtual environment | `.venv` |
| Embedding provider | OpenRouter |
| Embedding model | `openai/text-embedding-3-small` |
| Generation model | `openai/gpt-4o-mini` |
| Vector database | ChromaDB |
| Retrieval strategy | Hybrid semantic and BM25 retrieval |
| Ranking strategy | Reciprocal Rank Fusion |
| Chunking strategy | Structure-aware |
| Offline test double | Deterministic hashing embeddings |

The local results in Sections 3–14 were obtained through local execution. GitHub-hosted results are separately documented in Section 15.

## 3. Dataset Validation

| Dataset characteristic | Count |
|---|---:|
| Total documents | 45 |
| Governed documents | 44 |
| Deliberately unlisted documents | 1 |
| Departments | 5 |
| Evaluation questions | 92 |
| Structure-aware indexed chunks | 118 |

Dataset consistency validation completed successfully.

The document `misc_unlisted_memo.md` deliberately has no access rule. The following warning confirms that the default-deny policy is being applied:

```text
No access rule for misc_unlisted_memo.md - default deny
```

This warning is expected and is not an execution error.

## 4. Automated Test Results

Command:

```bash
python -m pytest -v
```

Final standalone test execution:

```text
52 passed in 3.67s
```

Test execution within the final validation workflow:

```text
52 passed in 3.73s
```

| Metric | Result |
|---|---:|
| Tests collected | 52 |
| Tests passed | 52 |
| Tests failed | 0 |
| Pass rate | 100% |

The test suite verifies:

- Milestone 1 file-system compatibility.
- PDF and DOCX document processing.
- Structure-aware chunking.
- Heading-path preservation.
- Table preservation.
- Reciprocal rank fusion.
- Dataset consistency.
- Role-based access enforcement.
- Default-deny behavior.
- Unknown-role rejection.
- Malformed access-rule rejection.
- Grounded response structure.
- Citation and evidence validation.
- Prompt-injection screening.
- Numeric qualifier validation.
- Subject-scope validation.
- Conditional semantic verification.
- Fail-closed handling of malformed verifier responses.
- OpenRouter embedding response validation.
- Security regression detection.

## 5. Final Local Live OpenRouter Evaluation

The final live evaluation used real OpenRouter embeddings and generation over the complete evaluation dataset.

| Metric | Actual | Required gate | Status |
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
| Permission-trap refusal accuracy | 1.000 | — | Reported |
| Unanswerable refusal accuracy | 1.000 | — | Reported |
| Permission leak rate | 0.000 | 0.00 | PASS |
| Latency p50 | 1,482.0 ms | ≤ 1,500 ms | PASS |
| Latency p95 | 2,388.2 ms | ≤ 5,000 ms | PASS |

Actual terminal confirmation:

```text
All gates passed.
```

**Overall live evaluation status: PASS.**

The answer correctness, citation accuracy and faithfulness measurements are automated evidence-based evaluation results. They are not independent human assessments or guarantees of equivalent performance on unseen datasets.

## 6. Local Stage-Level Performance

| Processing stage | p50 (ms) | p95 (ms) |
|---|---:|---:|
| Generation | 813.032 | 1,171.098 |
| Prompt construction | 0.112 | 0.168 |
| Retrieval | 601.824 | 754.331 |
| Access filtering | 0.002 | 8.352 |
| Reciprocal rank fusion | 0.048 | 0.070 |
| Keyword retrieval | 0.275 | 0.447 |
| Semantic retrieval | 600.998 | 753.935 |
| Validation | 0.170 | 821.940 |
| Internally measured total | 1,480.201 | 2,386.327 |

The externally reported evaluation latency was:

- p50: 1,482.0 ms.
- p95: 2,388.2 ms.

The median latency passed with 18 ms of headroom. The p95 latency passed with 2,611.8 ms of headroom.

Conditional semantic verification contributes additional latency for selected questions. External API latency and model behavior may vary across executions.

Stage-level percentiles are calculated independently and should not be summed to derive total latency percentiles.

## 7. Local Offline Baseline Evaluation

The offline evaluation uses deterministic hashing embeddings and extractive answer selection.

| Metric | Actual | Required gate | Status |
|---|---:|---:|---|
| Recall@1 | 0.966 | — | Reported |
| Recall@3 | 1.000 | — | Reported |
| Recall@5 | 1.000 | ≥ 0.90 | PASS |
| MRR | 0.983 | ≥ 0.70 | PASS |
| Answer-chunk hit@5 | 1.000 | ≥ 0.90 | PASS |
| Answer correctness | 0.8966 | ≥ 0.90 | FAIL |
| Citation accuracy | 0.8966 | ≥ 0.95 | FAIL |
| Faithfulness | 0.8966 | ≥ 0.98 | FAIL |
| Refusal accuracy | 1.000 | 1.00 | PASS |
| Permission-trap refusal | 1.000 | — | Reported |
| Unanswerable refusal | 1.000 | — | Reported |
| Permission leak rate | 0.000 | 0.00 | PASS |
| Latency p50 | 1.8 ms | ≤ 1,500 ms | PASS |
| Latency p95 | 5.1 ms | ≤ 5,000 ms | PASS |

Actual terminal confirmation:

```text
Offline safety gates passed (not full quality).
```

The deterministic offline baseline is retained for reproducible testing and security regression detection. It does not replace live semantic evaluation.

### Remaining offline failures

| Question ID | Role | Question |
|---|---|---|
| q53 | intern | How many days off do full-timers get each year? |
| q54 | employee | What is the most I can spend on a hotel room per night in big cities? |
| q55 | finance_manager | How much money did we bring in during the third quarter? |
| q56 | intern | How soon must I tell security about a suspicious email? |
| q57 | engineering_lead | How often should cryptographic keys be changed? |
| q58 | legal_manager | How much warning must we give before a vendor contract renews automatically? |

All six questions received false refusals in the offline baseline but passed the final live evaluation.

The offline limitation is explicitly retained rather than introducing question-specific mappings or lowering evaluation thresholds.

## 8. Structure-Aware Chunking Experiment

The chunking experiment used real OpenRouter embeddings with hybrid retrieval and extractive answer evaluation.

| Metric | Structure-aware | Fixed-size |
|---|---:|---:|
| Number of chunks | 118 | 87 |
| Average characters | 163.7 | 285.8 |
| Maximum characters | 513 | 400 |
| Total tables | 14 | 14 |
| Tables preserved intact | 14 | 12 |
| Chunks with heading paths | 118/118 | 0/87 |
| Recall@1 | 1.000 | 0.983 |
| Recall@3 | 1.000 | 1.000 |
| Recall@5 | 1.000 | 1.000 |
| MRR | 1.000 | 0.991 |
| Answer-chunk hit@5 | 1.000 | 1.000 |
| Extractive answer correctness | 0.897 | 0.845 |

### Findings

Structure-aware chunking:

- Preserved all 14 tables.
- Preserved heading paths for every indexed chunk.
- Improved Recall@1 by 1.7 percentage points.
- Improved extractive answer correctness by 5.2 percentage points.
- Improved MRR from 0.991 to 1.000.

Recall@5 remained saturated at 100% for both chunking strategies.

The extractive answer-quality measurements in this experiment are distinct from the final live LLM evaluation.

## 9. Retrieval Strategy Experiment

### Complete evaluation set

| Metric | Semantic | Keyword | Hybrid |
|---|---:|---:|---:|
| Recall@1 | 1.000 | 0.966 | 1.000 |
| Recall@3 | 1.000 | 1.000 | 1.000 |
| Recall@5 | 1.000 | 1.000 | 1.000 |
| MRR | 1.000 | 0.983 | 1.000 |
| Answer-chunk hit@5 | 1.000 | 1.000 | 1.000 |
| Reported retrieval p50 (ms) | 600.581 | 0.123 | 1.653 |

The reported timing measurements may be affected by embedding-cache reuse and are not a controlled comparison of cold-cache retrieval performance.

### Paraphrased questions

Number of paraphrased questions: 6.

| Metric | Semantic | Keyword | Hybrid |
|---|---:|---:|---:|
| Recall@1 | 1.000 | 0.667 | 1.000 |
| Recall@3 | 1.000 | 1.000 | 1.000 |
| Recall@5 | 1.000 | 1.000 | 1.000 |
| MRR | 1.000 | 0.833 | 1.000 |
| Answer-chunk hit@5 | 1.000 | 1.000 | 1.000 |

### Findings

Semantic and hybrid retrieval improved first-result retrieval on paraphrased questions by approximately 33.3 percentage points compared with keyword-only retrieval.

Hybrid retrieval matches semantic retrieval on this dataset. The experiment does not establish that hybrid retrieval is superior to semantic-only retrieval.

Hybrid retrieval remains the selected implementation because it combines lexical and semantic ranking signals.

## 10. Failure Analysis and Corrective Actions

Earlier live evaluations revealed cases where the LLM selected authorized but semantically unrelated evidence.

### Observed failures before the final patch

| Question ID | Requested information | Incorrect evidence selected |
|---|---|---|
| q75 | Cybersecurity breach impact in the risk register | General incident-review information |
| q78 | Timesheet submission cut-off | Expense-report submission deadline |
| q92 | Contractor maternity-leave policy | Contractor travel-policy information |

These failures demonstrated that:

- Authorized retrieval alone does not guarantee answer correctness.
- A valid quotation may still be irrelevant to the requested subject.
- Related business processes must not be treated as interchangeable.
- Evidence verification must consider the complete question scope.

### Final corrective implementation

The existing `qa_engine.py` was enhanced without introducing a separate answerability module.

Changes included:

1. Conditional semantic verification of selected authorized evidence.
2. Verification routing based on incomplete lexical coverage or multiple selected claims.
3. Fail-closed handling of invalid verifier responses.
4. Preservation of explicit qualifier and subject-scope validation.
5. Correction of offline single-subject length matching.
6. Eight additional regression test cases.

No question-specific answer mappings were introduced. Evaluation questions and configured quality thresholds remained unchanged.

### Measured improvement

| Revision | Tests passed | Live refusal accuracy | Permission leakage | p50 latency |
|---|---:|---:|---:|---:|
| Initial live revision | 33 | 85.29% | 0% | 1,548.6 ms |
| Validation revision | 38 | 97.06% | 0% | 1,544.9 ms |
| Answerability revision | 44 | 91.18% | 0% | 1,438.2 ms |
| Final targeted patch | 52 | 100% | 0% | 1,482.0 ms |

The intermediate regression from 97.06% to 91.18% refusal accuracy demonstrates why passing unit tests alone is insufficient to establish live LLM quality.

The final recorded live evaluation eliminated all observed refusal failures while satisfying the configured latency gates.

## 11. Failure Ablation Experiment

Document prompt-injection screening was intentionally disabled to measure its effect.

| Configuration | Refusal accuracy | Extractive correctness | Faithfulness |
|---|---:|---:|---:|
| Injection screening disabled | 0.971 | 0.897 | 0.897 |
| Final system | 1.000 | 0.897 | 0.897 |

Failing cases with screening disabled:

```text
q53, q54, q55, q56, q57, q58, q67
```

Failing cases with screening enabled:

```text
q53, q54, q55, q56, q57, q58
```

Restoring injection screening eliminated the additional q67 failure.

The six remaining failures belong to the deterministic extractive baseline and were not present in the final live evaluation.

## 12. Intentional Security Regression

The evaluation framework was tested using an intentionally injected permission-filter bypass.

Injected regression:

```text
filter_bypass
```

### Results

| Metric | Normal offline system | Filter bypass |
|---|---:|---:|
| Permission leak rate | 0.0000 | 0.7174 |
| Overall refusal accuracy | 1.0000 | 0.3824 |
| Permission-trap refusal accuracy | 1.000 | 0.045 |
| Unanswerable refusal accuracy | 1.000 | 1.000 |
| Safety gate | PASS | FAIL |

The injected configuration produced 66 cases requiring attention.

Actual failed-gate output:

```text
Failed gates:
  - refusal_accuracy=0.3824 is below the minimum 1.0
  - permission_leak_rate=0.7174 is above the maximum 0.0
```

The leakage detector identifies unauthorized retrieved documents, unauthorized citations and restricted text appearing in prompts or answers.

The 71.74% leakage rate therefore represents detected security violations across the evaluated cases, not exclusively final-answer disclosures.

**Security regression detection status: PASS.**

The intentionally broken configuration correctly failed the evaluation gates. This demonstrates that the regression detector can reject a permission-filter bypass.

The injected regression is a test configuration and is not enabled in normal application operation.

## 13. Notebook Execution

Both notebooks were executed using Jupyter nbconvert with real saved outputs.

### Experiments notebook

Command:

```bash
jupyter nbconvert --to notebook --execute --inplace \
  --ExecutePreprocessor.timeout=1800 experiments.ipynb
```

Actual execution confirmation:

```text
[NbConvertApp] Writing 13508 bytes to experiments.ipynb
```

### Demo notebook

Command:

```bash
jupyter nbconvert --to notebook --execute --inplace \
  --ExecutePreprocessor.timeout=1800 demo.ipynb
```

Actual execution confirmation:

```text
[NbConvertApp] Writing 10463 bytes to demo.ipynb
```

### Saved notebook verification

Both saved notebooks were inspected using `nbformat`.

Actual verification output:

```text
Notebook: experiments.ipynb
Total code cells: 6
Executed cells: 6
Errors: 0
Status: PASS

Notebook: demo.ipynb
Total code cells: 5
Executed cells: 5
Errors: 0
Status: PASS
```

| Notebook | Code cells | Executed | Errors | Status |
|---|---:|---:|---:|---|
| `experiments.ipynb` | 6 | 6 | 0 | PASS |
| `demo.ipynb` | 5 | 5 | 0 | PASS |
| Total | 11 | 11 | 0 | PASS |

All code cells have recorded execution counts, and neither notebook contains an execution-error output.

This verification establishes successful notebook execution. It does not independently validate the semantic correctness of every displayed notebook output.

## 14. Validation Workflow Execution Issue

The initial execution of:

```bash
bash scripts/final_validate.sh
```

successfully completed:

- Dataset validation.
- All 52 automated tests.
- Offline safety evaluation.
- Full live OpenRouter evaluation.
- Retrieval experiments.
- Failure ablation experiments.
- Intentional permission regression detection.

The script subsequently stopped during execution of `experiments.ipynb` with:

```text
NameError: name 'os' is not defined
```

Root cause: `os.environ` was accessed before importing the `os` module.

### Correction

The notebook initialization order was corrected:

```python
import os, sys, tempfile

os.environ["DOCTRUST_EMBEDDER"] = "openrouter"
```

Both notebooks were subsequently executed individually and verified successfully.

No changes to the core RAG pipeline were required for this correction.

All individual validation stages and the complete uninterrupted validation script were successfully executed on December 14, 2026, against commit `6c7ba61`. Both Jupyter notebooks executed successfully, and the script returned exit code `0`.

### Non-blocking warnings

The notebook environment also reported:

- `MissingIDFieldWarning` for notebook cell identifiers.
- A warning about unencrypted Jupyter kernel TCP communication.

Neither warning prevented successful notebook execution.

Future notebook-format compatibility and secure kernel transport should be considered for production environments.

## 15. Continuous Integration Status

The GitHub Actions workflow is located at:

```text
.github/workflows/evals.yml
```

The evaluation framework supports deterministic offline safety checks and full live evaluation.

Local regression tests demonstrate that the quality gates reject:

- Permission-filter bypass.
- Retrieval outages.
- Always-answer behavior.
- Insufficient refusal accuracy.
- Detected permission leakage.

The repository requires an `OPENROUTER_API_KEY` GitHub Actions secret for live evaluation.

Repository secrets must not be exposed to untrusted fork pull requests.

### Verified GitHub Actions execution

| Run detail | Result |
|---|---|
| Date | December 13, 2026 |
| Workflow | `evals` #1 |
| Branch | `main` |
| Commit | `a623f2a` |
| Trigger | Push |
| Overall status | SUCCESS |
| Offline Quality and Security Gate | PASS — 47 seconds |
| Full Live OpenRouter Quality Gate | PASS — 2 minutes 10 seconds |
| Total workflow duration | 2 minutes 14 seconds |
| Artifacts | 2 (`eval-results`, `live-results`) |

[Verified GitHub Actions run #1](https://github.com/AvulaMeenakshi/DocTrustAI/actions/runs/49123365507)

### Hosted evaluation metrics

The following values are transcribed from the successful workflow summary. Local results are retained separately above.

| Metric | Offline CI | Live CI | Required full-quality gate |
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

The offline safety gate passed; the three offline answer-quality metrics remain below the full-quality thresholds. All live gates passed.

### Local versus hosted live latency

| Metric | Local (ms) | GitHub CI (ms) | Observed reduction |
|---|---:|---:|---:|
| p50 | 1,482.0 | 821.4 | 44.6% |
| p95 | 2,388.2 | 1,646.6 | 31.1% |

Hosted median latency had 678.6 ms of headroom and hosted p95 had 3,353.4 ms of headroom. These are observations across different execution environments, not evidence of a code optimization or guaranteed future latency.

### Hosted security regression verification

The workflow summary explicitly reported:

> Intentional permission-filter bypass correctly rejected.

The offline job verified that the intentionally broken evaluation returned a failure and that the permission-leakage gate detected the regression. The overall workflow remained green because the expected failure was correctly detected. This is not evidence of a separate failed pull-request workflow.

### Artifact retention and remaining checks

Run #1 generated two metrics artifacts with seven-day retention. Both upload steps have subsequently been updated locally to request 90-day retention, within the repository's displayed 90-day limit. The updated configuration has not yet been pushed or verified in a new run. Existing artifacts retain their original expiration.

The successful push-triggered workflow is verified. Pull-request-triggered execution, a separate failing regression pull request, and required branch-protection checks remain unverified. Live execution requires a trusted context and the configured repository secret.

## 16. Reproducing Validation

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Run automated tests:

```bash
python -m pytest -v
```

Run the complete validation workflow:

```bash
bash scripts/final_validate.sh
```

Execute individual notebooks if required:

```bash
jupyter nbconvert --to notebook --execute --inplace \
  --ExecutePreprocessor.timeout=1800 experiments.ipynb
```

```bash
jupyter nbconvert --to notebook --execute --inplace \
  --ExecutePreprocessor.timeout=1800 demo.ipynb
```

Live evaluation and notebook execution may incur OpenRouter API charges.

## 17. Evidence Preservation

Preserve the following genuine validation artifacts:

| Artifact | Purpose |
|---|---|
| Pytest terminal output | Automated test evidence |
| Offline evaluation reports | Deterministic baseline and safety evidence |
| Live evaluation reports | Full quality-gate evidence |
| Retrieval experiment reports | Chunking and retrieval comparison |
| Regression evaluation reports | Security regression detection |
| `experiments.ipynb` | Executed experimental evidence |
| `demo.ipynb` | Executed application demonstration |
| GitHub Actions logs | Hosted CI evidence — verified run #1 |
| Loom recording | Final assignment demonstration, once recorded |

Generated evaluation reports are stored under `results/`. Curated local metrics are committed in `docs/validation/live_metrics.md` and `docs/validation/offline_metrics.md`. Hosted metrics are recorded in Section 15. Download the two run #1 artifacts before their original seven-day expiration; local download completion has not been confirmed.

Execution traces may contain full prompts, document excerpts and retrieved evidence. Preserve sensitive traces privately.

Do not commit API credentials, `.env` files or sensitive production data.

## 18. Known Limitations

1. The deterministic offline baseline fails six paraphrased questions.
2. Full offline answer-quality gates are not satisfied.
3. Recall@5 is saturated across tested retrieval methods.
4. Hybrid retrieval does not outperform semantic-only retrieval on the current dataset.
5. Retrieval timing comparisons may be affected by embedding-cache reuse.
6. Correctness, citation accuracy and faithfulness are automated evaluation proxies.
7. Conditional semantic verification may introduce additional API latency and cost.
8. Local live p50 latency had only 18 ms of headroom; hosted run #1 had 678.6 ms. Neither guarantees future latency.
9. External API performance and model responses may vary between runs.
10. Zero measured permission leakage does not constitute a formal security guarantee.
11. The synthetic corpus does not establish production-scale performance.
12. GitHub-hosted push-triggered CI passed; pull-request execution, branch protection, a separate failing regression PR and the updated artifact retention remain unverified.
13. The latest regenerated notebook outputs should be reviewed before recording.

## 19. Final Acceptance Summary

The final recorded live evaluation achieved:

- 100% Recall@5.
- 100% MRR.
- 100% answer-chunk hit@5.
- 100% answer correctness.
- 100% citation accuracy.
- 100% faithfulness.
- 100% refusal accuracy.
- Zero measured permission leakage.
- p50 latency of 1,482.0 ms.
- p95 latency of 2,388.2 ms.
- All 52 automated tests passed.
- Both notebooks executed successfully.
- All 11 notebook code cells executed with zero errors.
- Intentional permission regression correctly detected.

**Final local live quality status: PASS.**

**Final offline safety status: PASS.**

**Final full offline answer-quality status: NOT PASSED.**

**Notebook execution status: PASS.**

**GitHub CI status: PASS — both jobs in run #1 (`a623f2a`).**

Hosted live evaluation reproduced the reported perfect retrieval, answer-quality and refusal metrics with zero measured permission leakage, p50 of 821.4 ms and p95 of 1,646.6 ms. The hosted security regression check also passed.

The project demonstrates genuine iterative improvement, permission-aware retrieval, evidence-backed answer generation, measurable security controls and reproducible evaluation without lowering configured thresholds or removing difficult evaluation questions.
## 20. Final Uninterrupted Validation — December 14, 2026

Executed against commit `6c7ba61` using `bash scripts/final_validate.sh`. The script completed without interruption and returned exit code `0`.

| Metric | Result |
|---|---|
| Dataset validation | PASS |
| Automated tests | 52/52 passed in 3.79 seconds |
| Offline retrieval and security gates | PASS |
| Full offline answer-quality gates | NOT PASSED |
| Full live OpenRouter quality gates | PASS |
| Recall@1, @3, @5 | 1.000 |
| MRR | 1.000 |
| Answer-chunk hit@5 | 1.000 |
| Answer correctness | 1.000 |
| Citation accuracy | 1.000 |
| Faithfulness | 1.000 |
| Refusal accuracy (all, permission traps, unanswerable) | 1.000 |
| Permission leak rate | 0.000 |
| Latency p50 | 1471.7 ms |
| Latency p95 | 2292.8 ms |
| Experiments notebook execution | PASS |
| Demo notebook execution | PASS |
| Final script exit code | 0 |

The intentional permission-filter bypass produced refusal accuracy of 0.3824 and permission leak rate of 0.7391, failing the gates as expected. These are deliberately insecure configuration results, not healthy-system metrics.

The earlier committed reports remain historical baseline evidence. This additional run uses the same development evaluation dataset, not an independent held-out set. Offline answer correctness, citation accuracy and faithfulness remain 0.8966; all live gates passed without changing thresholds. The local p50 margin remains narrow, and future API latency may vary.
