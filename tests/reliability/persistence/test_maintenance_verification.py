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
