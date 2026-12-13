#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p evidence
export DOCTRUST_EMBEDDER=openrouter
python -m evals.validate_dataset | tee evidence/dataset-final.txt
python -m pytest -q | tee evidence/pytest-final.txt
DOCTRUST_EMBEDDER=hashing python -m evals.run_evals --offline-safety-only --report | tee evidence/offline-final.txt
python -m evals.run_evals --live --report | tee evidence/live-final.txt
python -m evals.experiments | tee evidence/experiments-final.txt
# Regression must fail the quality gate, not merely crash.
set +e
DOCTRUST_EMBEDDER=hashing python -m evals.run_evals --inject filter_bypass --offline-safety-only > evidence/regression-final.txt 2>&1
status=$?
set -e
cat evidence/regression-final.txt
if [[ $status != 1 ]] || ! grep -q 'Failed gates:' evidence/regression-final.txt || ! grep -q 'permission_leak_rate' evidence/regression-final.txt; then
  echo 'Regression evidence invalid'; exit 1
fi
python qa_engine.py 'What was Q3 revenue?' --role intern --live --trace > evidence/intern-demo.txt
python qa_engine.py 'What was Q3 revenue?' --role finance_manager --live --trace > evidence/finance-demo.txt
python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1800 experiments.ipynb
python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1800 demo.ipynb
echo 'Validation commands and notebook execution completed.' 
