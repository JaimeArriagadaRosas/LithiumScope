import subprocess

from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.packaging.audit import run_audit
from lithiumscope.results.packaging.log_migration import plan_log_migration
from lithiumscope.results.packaging import log_copy
from lithiumscope.results.packaging.log_retirement import plan_log_retirement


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
