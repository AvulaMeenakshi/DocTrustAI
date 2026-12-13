# Acceptance and evidence

Run dataset validation, pytest, OpenRouter embeddings offline and OpenRouter live evaluations, experiments and both notebooks. All answerable and paraphrase cases count toward correctness. Faithfulness checks exact evidence units, not independent semantic relevance. Latency measured around Engine.ask includes trace writing, excludes ingestion. Thresholds remain in evals/thresholds.json; do not lower them to hide failures. Run injected filter bypass and require a nonzero exit. Same-repository PRs run live evaluation with configured secrets; forks run offline checks only. Require trusted live checks before merging fork changes. Never use pull_request_target to execute untrusted code with secrets.

Evidence in this package is partial: dependency installation was blocked by network DNS. Historical hashing reports are not real OpenRouter embeddings evidence. Run the commands in FINAL_VALIDATION.md and retain results. No successful CI run is claimed.
