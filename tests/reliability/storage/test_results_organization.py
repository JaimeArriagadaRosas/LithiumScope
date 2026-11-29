import json

import pytest

from lithiumscope.results.organization.layout import model_result_root, classify_result
from lithiumscope.results.packaging.audit import run_audit


def test_producer_layout_preserves_current_paths(tmp_path):
    assert model_result_root(tmp_path, "model_1", "runs") == tmp_path / "model_1/runs"
    assert model_result_root(tmp_path, "model_2", "eda") == tmp_path / "model_2/eda"
    with pytest.raises(ValueError):
        model_result_root(tmp_path, "../outside", "runs")


def test_historical_experiments_get_logical_model_identity():
    logical, physical, category, state = classify_result(
        "results/generalization/model_1_oasis_like/run/manifest.json")
    assert physical == "results/generalization/model_1_oasis_like/run"
    assert logical == "results/model_1/experiments/benchmarks/oasis/run"
    assert category == "experiments" and state == "historical_contract"


def test_audit_catalog_preserves_physical_results(tmp_path):
    path = tmp_path / "results/generalization/model_1_old/run/data.csv"
    path.parent.mkdir(parents=True)
    path.write_text("x,y\n1,2\n")
    record = tmp_path / "results/model_1/runs/active/run.json"
    record.parent.mkdir(parents=True)
    record.write_text(json.dumps({"source_path": path.relative_to(tmp_path).as_posix()}))
    directory, report = run_audit(tmp_path)
    layout = json.loads((directory / "results_layout.json").read_text())
    legacy = next(g for g in layout["groups"] if g["layout"] == "historical_contract")
    assert legacy["external_links"] == 1
    assert "external_dependencies" in legacy["blockers"]
    assert not legacy["physical_move_authorized"]
    assert layout["files_moved"] == 0 and path.exists()
    assert report["result_groups"] == 2


def test_source_reference_never_persists_external_absolute_path(tmp_path):
    from lithiumscope.results.organization.layout import source_reference
    root = tmp_path / "project"
    source = root / "data" / "samples.csv"
    assert source_reference(source, root=root) == {"source_path": "data/samples.csv",
        "source_name": "samples.csv", "source_scope": "workspace"}
    outside = tmp_path / "external" / "samples.csv"
    assert source_reference(outside, root=root) == {"source_path": None,
        "source_name": "samples.csv", "source_scope": "external"}


def test_generalization_campaigns_have_model_owned_paths(tmp_path):
    from lithiumscope.results.organization.layout import experiment_result_root
    from lithiumscope.results.organization.relocations import GENERALIZATION_RELOCATIONS, canonical_reference

    assert len(GENERALIZATION_RELOCATIONS) == 32
    for old, new in GENERALIZATION_RELOCATIONS.items():
        campaign = old.rsplit("/", 1)[-1]
        assert experiment_result_root(tmp_path, campaign) == tmp_path / new.removeprefix("results/")
        assert canonical_reference(old + "/run/manifest.json") == new + "/run/manifest.json"
    assert experiment_result_root(tmp_path, "model_1_expansion_families/catboost").name == "catboost"
    with pytest.raises(ValueError):
        experiment_result_root(tmp_path, "unknown")
    with pytest.raises(ValueError):
        experiment_result_root(tmp_path, "model_1/../outside")


def test_treatment_reference_does_not_duplicate_tables(tmp_path):
    from lithiumscope.results.treatment_verification import write_treatment_reference
    run = tmp_path / "model_1/experiments/generalization/screening/run"
    run.mkdir(parents=True)
    (run / "manifest.json").write_text("{}")
    (run / "summary.csv").write_text("metric\n1\n")
    complete = write_treatment_reference(tmp_path, "model_1", "complete", scope="development_only", run=run)
    record = json.loads(complete.read_text())
    assert record["run"] == "model_1/experiments/generalization/screening/run"
    assert set(record["files"]) == {"manifest.json", "summary.csv"}
    assert "summary" not in record
    failed = write_treatment_reference(tmp_path, "model_1", "error", scope="development_only", reason="test")
    assert failed.is_file() and complete.is_file()
