import subprocess

from lithiumscope.results.packaging.review.audit import run_audit
from lithiumscope.results.organization.verification import verify_maintenance


def test_maintenance_verification_reports_modified_or_missing_scientific_file(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    source = tmp_path / "data/raw/model_1/data.csv"
    source.parent.mkdir(parents=True)
    source.write_text("x\n1\n")
    audit, _ = run_audit(tmp_path)
    _, clean = verify_maintenance(audit, root=tmp_path)
    assert clean["state"] == "complete"
    assert not clean["fine_tuning_authorized"]
    source.write_text("x\n2\n")
    _, changed = verify_maintenance(audit, root=tmp_path)
    assert changed["state"] == "blocked"
    assert changed["unexpected_changes"][0]["reason"] == "unexpected_content_change"
    source.unlink()
    _, missing = verify_maintenance(audit, root=tmp_path)
    assert missing["state"] == "blocked"
    assert missing["unexpected_changes"][0]["reason"] == "unexpected_missing_file"


def test_historical_missing_dependency_is_not_a_new_regression(tmp_path):
    import json
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    path = tmp_path / "results/model_2/runs/old/run.json"
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"source": "data/raw/old.csv"}))
    audit, _ = run_audit(tmp_path)
    _, report = verify_maintenance(audit, root=tmp_path)
    assert report["state"] == "partial"
    assert report["remaining_dependencies"] == 1
    assert report["new_unresolved_dependencies"] == []


def test_critical_input_failure_still_publishes_blocked_report(tmp_path):
    import json
    from lithiumscope.core.reproducibility.hashing import file_sha256

    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    source = tmp_path / "data/raw/input.csv"
    source.parent.mkdir(parents=True)
    source.write_text("x\n1\n")
    preflight = tmp_path / "results/model_1/fine_tuning/preflight_test/preflight.json"
    preflight.parent.mkdir(parents=True)
    preflight.write_text(json.dumps({"state": "complete", "fits": 0,
                                    "inputs": {"data/raw/input.csv": file_sha256(source)}}))
    audit, _ = run_audit(tmp_path)
    source.write_text("x\n2\n")
    directory, report = verify_maintenance(audit, root=tmp_path)
    assert (directory / "verification.json").is_file()
    assert report["state"] == "blocked"
    assert report["critical_inventory_verified"]
    assert report["critical_input_count"] == 2
    assert report["critical_inputs_verified"] == 1
    assert any(f["reason"] == "critical_input_changed" for f in report["unexpected_changes"])


def test_missing_receipt_still_publishes_blocked_report(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    audit, _ = run_audit(tmp_path)
    missing = tmp_path / "results/packaging/migrations/cache_missing"
    directory, report = verify_maintenance(audit, [("cache", missing)], root=tmp_path)
    assert (directory / "verification.json").is_file()
    assert report["state"] == "blocked"
    assert report["operations"][0]["state"] == "blocked_receipt_unverified"


def test_root_entrypoint_changes_are_detected(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    main = tmp_path / "main.py"
    main.write_text("print(1)\n")
    audit, _ = run_audit(tmp_path)
    main.write_text("print(2)\n")
    _, report = verify_maintenance(audit, root=tmp_path)
    assert report["state"] == "blocked"
    assert {"path": "main.py", "reason": "unexpected_content_change"} in report["unexpected_changes"]


def test_interrupted_flow_is_blocked_even_if_all_baseline_files_match(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    audit, _ = run_audit(tmp_path)
    _, report = verify_maintenance(audit, root=tmp_path, interrupted=True)
    assert report["state"] == "blocked"
    assert report["flow_interrupted"] is True
    assert not report["unexpected_changes"]


def test_unplanned_scientific_addition_blocks_closure(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    audit, _ = run_audit(tmp_path)
    added = tmp_path / "results/model_1/runs/new/table.csv"
    added.parent.mkdir(parents=True)
    added.write_text("x\n1\n")
    _, report = verify_maintenance(audit, root=tmp_path)
    assert report["state"] == "blocked"
    assert {"path": added.relative_to(tmp_path).as_posix(),
            "reason": "unexpected_new_file"} in report["unexpected_changes"]


def _operational_fixture(root, monkeypatch):
    import json
    from lithiumscope.core.configuration import loading
    from lithiumscope.results.packaging.maintenance import operational_repair
    from lithiumscope.results.packaging.maintenance import operational_retention

    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    run = root / "results/model_1/runs/training_example"
    tables = run / "tables"
    tables.mkdir(parents=True)
    (run / "run.json").write_text(json.dumps({
        "run_id": run.name, "state": "completed",
        "summary": {"training_signature": "a" * 64,
                    "reduced_training": {"selected_treatment": "trim_only"}},
    }), encoding="utf-8")
    for variant, value in (("rf__identity", 1), ("hgb__identity", 2)):
        (tables / f"robustness_{variant}.csv").write_text(f"rmse,mae\n{value},0.5\n")
        (tables / f"fold_metrics_{variant}.csv").write_text(f"fold,rmse\n1,{value}\n")
    (tables / "numeric_correlations.csv").write_text(",Li\nLi,1\n")
    history = root / "results/model_1/experiments/historical/robustness_rf.csv"
    history.parent.mkdir(parents=True)
    history.write_text("rmse,mae\n7,0.5\n")
    originals = {p: p.read_bytes() for p in tables.iterdir()}
    original_read = loading.read_group

    def config(name, directory):
        if name == "model_1_fine_tuning":
            return {"candidate": {"source_run": run.name, "source_signature": "a" * 64,
                                  "evidence": {"fold_metrics_rf__identity.csv": "protected"}}}
        return original_read(name, directory)

    monkeypatch.setattr(loading, "read_group", config)
    monkeypatch.setattr(operational_repair, "assert_idle", lambda root: None)
    monkeypatch.setattr(operational_retention, "assert_idle", lambda root: None)
    return run, originals, history


def test_operational_repair_groups_variants_without_touching_sources(tmp_path, monkeypatch):
    from openpyxl import load_workbook
    from lithiumscope.results.packaging.maintenance.operational_repair import refresh_operational_views

    _, originals, history = _operational_fixture(tmp_path, monkeypatch)
    historic_bytes = history.read_bytes()
    audit, _ = run_audit(tmp_path)
    preview = refresh_operational_views(audit, tmp_path, preview_only=True)
    assert preview["state"] == "preview"
    assert not (tmp_path / "results/packaging/current").exists()
    report = refresh_operational_views(audit, tmp_path)
    assert report["state"] == "complete"
    workbook = load_workbook(report["directory"] / "model_1/training/latest.xlsx", read_only=True)
    try:
        assert "Diccionario" in workbook.sheetnames
        assert list(workbook["fold_metrics"].values)[0] == ("variant_id", "fold", "rmse")
        assert workbook["fold_metrics"].max_row == 3
        assert workbook["numeric_correlations"]["A1"].value == "variable"
    finally:
        workbook.close()
    assert all(path.read_bytes() == data for path, data in originals.items())
    assert history.read_bytes() == historic_bytes


def test_operational_compaction_preserves_exact_originals_and_protected_inputs(tmp_path, monkeypatch):
    import pandas as pd
    from zipfile import ZipFile
    from lithiumscope.results.packaging.maintenance.operational_repair import refresh_operational_views
    from lithiumscope.results.packaging.maintenance.operational_retention import compact_operational

    run, originals, history = _operational_fixture(tmp_path, monkeypatch)
    historic_bytes = history.read_bytes()
    audit, _ = run_audit(tmp_path)
    report = refresh_operational_views(audit, tmp_path)
    directory, receipt = compact_operational(audit, report["selected"], tmp_path, reports=report["reports"])
    assert receipt["state"] == "complete"
    assert receipt["removed"] == 2
    assert receipt["generated"] == 1
    merged = pd.read_csv(run / "tables/robustness.csv")
    assert set(merged["variant_id"]) == {"rf__identity", "hgb__identity"}
    assert sorted(merged["rmse"]) == [1, 2]
    with ZipFile(directory / "retired_operational.zip") as archive:
        for path, data in originals.items():
            if path.name.startswith("robustness_"):
                assert not path.exists()
                assert archive.read(path.relative_to(tmp_path).as_posix()) == data
            else:
                assert path.read_bytes() == data
    assert history.read_bytes() == historic_bytes
    _, closure = verify_maintenance(audit, [("operational", directory)], root=tmp_path)
    assert not closure["unexpected_changes"]
    assert closure["state"] != "blocked"


def test_operational_compaction_rolls_back_on_locked_input(tmp_path, monkeypatch):
    from pathlib import Path
    import pytest
    from lithiumscope.results.packaging.maintenance.operational_retention import compact_operational

    run, originals, _ = _operational_fixture(tmp_path, monkeypatch)
    audit, _ = run_audit(tmp_path)
    rename = Path.rename

    def locked(path, target):
        if path == run / "tables/robustness_rf__identity.csv":
            raise PermissionError("locked")
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", locked)
    with pytest.raises(PermissionError):
        compact_operational(audit, {}, tmp_path)
    assert all(path.read_bytes() == data for path, data in originals.items())
    assert not (run / "tables/robustness.csv").exists()
