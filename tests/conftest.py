import os
import sys
from pathlib import Path

os.environ["DOCTRUST_EMBEDDER"] = "hashing"      # fast, dependency-free embeddings for unit tests
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402

from evals.run_evals import build_pipeline  # noqa: E402


@pytest.fixture(scope="session")
def pipeline():
    return build_pipeline("structure")


@pytest.fixture()
def engine(pipeline, tmp_path):
    from qa_engine import Engine
    return Engine(pipeline, trace_dir=tmp_path / "traces")
