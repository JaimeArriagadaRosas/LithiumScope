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


@pytest.mark.parametrize("confirmed", [False, None, 1, "yes"])
def test_campaign_requires_explicit_boolean_authorization(monkeypatch, confirmed):
    monkeypatch.setattr(pipeline, "verify_preflight", lambda: pytest.fail("Unexpected preparation"))
    with pytest.raises(RuntimeError, match="not authorized"):
        pipeline.run_development_campaign(None, confirmed=confirmed)


def test_confirmed_campaign_runs_verified_protocols_in_order(tmp_path, monkeypatch):
    from lithiumscope.model_1.fine_tuning.academic import pipeline as academic
    from lithiumscope.model_1.fine_tuning import finalization

    calls = []
    academic_report = {"state": "complete", "fits": 0, "promotion": False}
    report = {"state": "complete", "fits": 0, "promotion": False,
              "partition_changed": False, "academic": academic_report}
    verified = SimpleNamespace(report=report, academic=SimpleNamespace(report=academic_report))
    monkeypatch.setattr(pipeline, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(pipeline, "verify_preflight", lambda: calls.append("verify") or verified)

    def check(record, root):
        assert record is report and root == tmp_path.resolve()
        calls.append("inputs")

    def execute_spatial(data, device, *, confirmed):
        assert data is verified and device == "cpu" and confirmed is True
        assert list(tmp_path.glob("results/model_1/fine_tuning/preflight_*/preflight.json"))
        calls.append("spatial")
        return "spatial"

    def execute_academic(data, device, *, confirmed):
        assert data is verified and device == "cpu" and confirmed is True
        calls.append("academic")
        return "academic"

    def consolidate(root, spatial, academic_run):
        assert root == tmp_path and spatial == "spatial" and academic_run == "academic"
        calls.append("consolidate")
        return "summary"

    monkeypatch.setattr(pipeline, "_verify_inputs", check)
    monkeypatch.setattr(pipeline, "_execute_verified", execute_spatial)
    monkeypatch.setattr(academic, "execute_verified_academic", execute_academic)
    monkeypatch.setattr(finalization, "consolidate_development", consolidate)
    assert pipeline.run_development_campaign("cpu", confirmed=True) == "summary"
    assert calls == ["verify", "inputs", "spatial", "academic", "consolidate"]


def test_campaign_rejects_incomplete_preflight_before_any_fit(monkeypatch):
    monkeypatch.setattr(pipeline, "verify_preflight",
                        lambda: SimpleNamespace(report={"state": "partial"}, academic=None))
    monkeypatch.setattr(pipeline, "_execute_verified", lambda *a, **k: pytest.fail("Unexpected fit"))
    with pytest.raises(ValueError, match="Incomplete"):
        pipeline.run_development_campaign(None, confirmed=True)
