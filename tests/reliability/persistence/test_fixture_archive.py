import subprocess

import pytest

from lithiumscope.results.packaging.audit import run_audit
from lithiumscope.results.organization import fixtures


def test_fixture_archive_preserves_bytes_and_requires_confirmation(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    original = tmp_path / ".pytest_tmp/test_case0/data.csv"
    original.parent.mkdir(parents=True)
    original.write_text("x,y\n1,2\n")
    audit, _ = run_audit(tmp_path)
    output, plan, identity = fixtures.plan_fixtures(audit, tmp_path)
    assert plan["eligible_groups"] == 1
    monkeypatch.setattr(fixtures, "assert_idle", lambda root: None)
    with pytest.raises(ValueError, match="confirmation"):
        fixtures.archive_fixtures(output, identity, "", tmp_path)
    receipt = fixtures.archive_fixtures(output, identity, fixtures.CONFIRM_FIXTURES, tmp_path)
    assert receipt["files_moved"] == 1 and receipt["scientific_files_deleted"] == 0
    assert not original.exists()
    assert (tmp_path / plan["groups"][0]["files"][0]["destination"]).read_text() == "x,y\n1,2\n"


def test_fixture_with_external_reference_is_not_archived(tmp_path):
    import json
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    original = tmp_path / ".pytest_tmp/test_case0/data.csv"
    original.parent.mkdir(parents=True)
    original.write_text("x\n1\n")
    owner = tmp_path / "results/tests/run/summary.json"
    owner.parent.mkdir(parents=True)
    owner.write_text(json.dumps({"source_path": original.relative_to(tmp_path).as_posix()}))
    audit, _ = run_audit(tmp_path)
    _, plan, _ = fixtures.plan_fixtures(audit, tmp_path)
    assert plan["eligible_groups"] == 0
    assert "incoming_reference" in plan["groups"][0]["blockers"]
