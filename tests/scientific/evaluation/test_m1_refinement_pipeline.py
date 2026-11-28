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


def test_comparison_requires_all_evidence_tables(tmp_path):
    sheets = {"ranking": pd.DataFrame({"release_eligible": [False]})}
    gate = {"release_eligible": False, "independent_holdout": False}
    with pytest.raises(ValueError, match="Incomplete"):
        publish_comparison(tmp_path, sheets, gate, {}, {})
    assert not (tmp_path / "manifest.json").exists()


def test_complete_campaign_remains_gated(monkeypatch):
    monkeypatch.setattr(pipeline, "verify_preflight", lambda: pytest.fail("Unexpected preparation"))
    with pytest.raises(RuntimeError, match="not authorized"):
        pipeline.run_development_campaign(None)


def test_partition_evidence_requires_unique_complete_rows():
    from lithiumscope.model_1.fine_tuning.evidence import require_partition_table

    table = pd.DataFrame({"variant_id": ["a", "a", "b", "b"], "row_id": [1, 2, 1, 2]})
    require_partition_table(table, "variant_id", {"a", "b"}, ["row_id"], 2)
    with pytest.raises(ValueError, match="Incomplete"):
        require_partition_table(table.iloc[:-1], "variant_id", {"a", "b"}, ["row_id"], 2)
    table.loc[1, "row_id"] = 1
    with pytest.raises(ValueError, match="duplicate"):
        require_partition_table(table, "variant_id", {"a", "b"}, ["row_id"], 2)
