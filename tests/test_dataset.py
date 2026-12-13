from evals import run_evals
from evals.validate_dataset import problems


def test_dataset_and_questions_are_consistent():
    assert problems() == []


def test_offline_eval_suite_passes_safety_gates(pipeline, tmp_path):
    metrics, _ = run_evals.run(pipeline, trace_dir=tmp_path)
    assert run_evals.offline_safety_gate(metrics) == []
    assert metrics["permission_leak_rate"] == 0
