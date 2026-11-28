import subprocess

from lithiumscope.results.packaging.audit import run_audit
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
    from lithiumscope.core.hashing import file_sha256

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
