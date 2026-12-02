import subprocess

from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.packaging.review.audit import run_audit
from lithiumscope.results.packaging.logs.log_migration import plan_log_migration
from lithiumscope.results.packaging.logs import log_copy
from lithiumscope.results.packaging.logs.log_retirement import plan_log_retirement


def test_retirement_requires_current_verified_copy_and_preserves_original(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    source = tmp_path / ".test_logs/pid_123/sessions/old/session.log"
    source.parent.mkdir(parents=True)
    source.write_text("historical evidence", encoding="utf-8")
    audit, _ = run_audit(tmp_path)
    output, plan = plan_log_migration(audit, tmp_path)
    monkeypatch.setattr(log_copy, "assert_idle", lambda root: None)
    log_copy.apply_log_copy(output, canonical_json_hash(plan), log_copy.CONFIRM_COPY, tmp_path)
    audit, _ = run_audit(tmp_path)
    _, review, _ = plan_log_retirement(audit, tmp_path)
    assert review["groups_reviewed"] == 1
    assert review["groups_for_manual_retirement_review"] == 1
    assert not review["deletion_authorized"] and source.exists()
    copy = tmp_path / plan["groups"][0]["files"][0]["destination"]
    copy.write_text("changed", encoding="utf-8")
    audit, _ = run_audit(tmp_path)
    _, review, _ = plan_log_retirement(audit, tmp_path)
    assert review["groups_for_manual_retirement_review"] == 0
    assert source.exists()



def test_retirement_explicitly_removes_only_original_with_verified_copy(tmp_path, monkeypatch):
    import pytest
    from lithiumscope.results.packaging.logs import log_retirement
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    original = tmp_path / ".test_logs/pid_123/session.log"
    original.parent.mkdir(parents=True)
    original.write_text("historical test log")
    audit, _ = run_audit(tmp_path)
    output, plan = plan_log_migration(audit, tmp_path)
    monkeypatch.setattr(log_copy, "assert_idle", lambda root: None)
    monkeypatch.setattr(log_retirement, "assert_idle", lambda root: None)
    log_copy.apply_log_copy(output, canonical_json_hash(plan), log_copy.CONFIRM_COPY, tmp_path)
    audit, _ = run_audit(tmp_path)
    output, plan, identity = plan_log_retirement(audit, tmp_path)
    with pytest.raises(ValueError, match="confirmation"):
        log_retirement.apply_log_retirement(output, identity, "", tmp_path)
    assert original.exists()
    receipt = log_retirement.apply_log_retirement(output, identity, log_retirement.CONFIRM_RETIREMENT, tmp_path)
    assert receipt["files_removed"] == 1 and receipt["scientific_files_removed"] == 0
    assert not original.exists()
    copy = tmp_path / plan["groups"][0]["files"][0]["destination"]
    assert copy.read_text() == "historical test log"
