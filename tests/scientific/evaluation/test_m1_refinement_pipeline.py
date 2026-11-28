from types import SimpleNamespace

import pandas as pd
import pytest

from lithiumscope.model_1.fine_tuning import pipeline
from lithiumscope.model_1.fine_tuning.evidence import publish_comparison


def test_preparation_never_fits(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(pipeline, "verify_preflight",
                        lambda: SimpleNamespace(report={"fits": 0, "promotion": False}))
    monkeypatch.setattr(pipeline, "_execute_verified", lambda *a: pytest.fail("Unexpected fit"))
    output = pipeline.prepare_refinement()
    assert output.is_file()
    with pytest.raises(RuntimeError, match="not authorized"):
        pipeline.run_refinement(None)


def test_evidence_rejects_release_claim(tmp_path):
    sheets = {"ranking": pd.DataFrame({"release_eligible": [True]})}
    with pytest.raises(ValueError, match="cannot authorize"):
        publish_comparison(tmp_path, sheets, {}, {}, {})
