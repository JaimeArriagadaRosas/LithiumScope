import subprocess

import pytest

from lithiumscope.results.packaging.review.audit import run_audit
from lithiumscope.results.organization.migration import plan_result_migration
from lithiumscope.results.organization import relocation


def test_self_contained_group_relocated_without_byte_changes(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    original = tmp_path / "results/model_1/candidate_audit/old/table.csv"
    original.parent.mkdir(parents=True)
    original.write_text("rmse,r2\n1.0,0.5\n")
    audit, _ = run_audit(tmp_path)
    output, plan, identity = plan_result_migration(audit, tmp_path)
    assert plan["eligible_groups"] == 1
    monkeypatch.setattr(relocation, "assert_idle", lambda root: None)
    with pytest.raises(ValueError, match="confirmation"):
        relocation.apply_result_migration(output, identity, "", tmp_path)
    receipt = relocation.apply_result_migration(output, identity, relocation.CONFIRM_RELOCATION, tmp_path)
    assert receipt["state"] == "complete" and receipt["files_moved"] == 1
    assert not original.exists()
    assert (tmp_path / plan["groups"][0]["files"][0]["destination"]).read_text() == "rmse,r2\n1.0,0.5\n"
    from lithiumscope.results.organization.verification import verify_maintenance
    _, closure = verify_maintenance(audit, [("results", output)], root=tmp_path)
    assert closure["state"] == "complete"
    assert closure["relocated_files_verified"] == 1


def test_current_producer_blocks_physical_migration(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    original = tmp_path / "results/model_1/candidate_audit/old/table.csv"
    original.parent.mkdir(parents=True)
    original.write_text("x\n1\n")
    producer = tmp_path / "src/producer.py"
    producer.parent.mkdir()
    producer.write_text('folder = "candidate_audit"')
    audit, _ = run_audit(tmp_path)
    _, plan, _ = plan_result_migration(audit, tmp_path)
    assert plan["eligible_groups"] == 0
    assert "producer_or_consumer_reference" in plan["groups"][0]["blockers"]
    assert original.exists()


def test_root_entrypoint_blocks_physical_migration(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    original = tmp_path / "results/model_1/candidate_audit/old/table.csv"
    original.parent.mkdir(parents=True)
    original.write_text("x\n1\n")
    (tmp_path / "main.py").write_text('folder = "candidate_audit"')
    audit, _ = run_audit(tmp_path)
    _, plan, _ = plan_result_migration(audit, tmp_path)
    assert plan["eligible_groups"] == 0
    assert "main.py" in plan["groups"][0]["consumer_files"]


def test_result_relocation_rechecks_group_membership_before_rename(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    source = tmp_path / "results/model_1/candidate_audit/old/table.csv"
    source.parent.mkdir(parents=True)
    source.write_text("x\n1\n")
    audit, _ = run_audit(tmp_path)
    output, _, identity = plan_result_migration(audit, tmp_path)
    calls = 0

    def idle(root):
        nonlocal calls
        calls += 1
        if calls == 2:
            (source.parent / "unexpected.csv").write_text("x\n2\n")

    monkeypatch.setattr(relocation, "assert_idle", idle)
    with pytest.raises(ValueError, match="Source group differs"):
        relocation.apply_result_migration(output, identity, relocation.CONFIRM_RELOCATION, tmp_path)
    assert source.exists()
    assert (source.parent / "unexpected.csv").exists()
