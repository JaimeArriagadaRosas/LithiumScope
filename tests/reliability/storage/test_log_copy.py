import json
import subprocess

import pytest

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.packaging.review.audit import run_audit
from lithiumscope.results.packaging.logs.log_migration import plan_log_migration
from lithiumscope.results.packaging.logs import log_copy


def setup_plan(root):
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    source = root / ".test_logs/pid_123/sessions/old/session.log"
    source.parent.mkdir(parents=True)
    source.write_text("historical evidence", encoding="utf-8")
    audit, _ = run_audit(root)
    output, plan = plan_log_migration(audit, root)
    return source, output, plan


def test_copy_seals_without_removing_or_overwriting(tmp_path, monkeypatch):
    source, output, plan = setup_plan(tmp_path)
    monkeypatch.setattr(log_copy, "assert_idle", lambda root: None)
    identity = canonical_json_hash(plan)
    with pytest.raises(ValueError, match="confirmation"):
        log_copy.apply_log_copy(output, identity, "", tmp_path)
    receipt = log_copy.apply_log_copy(output, identity, log_copy.CONFIRM_COPY, tmp_path)
    assert receipt["state"] == "complete"
    assert receipt["files_copied"] == 1 and receipt["files_removed"] == 0
    assert receipt["protected_inputs_verified"] and source.exists()
    group = plan["groups"][0]
    target = tmp_path / group["files"][0]["destination"]
    assert file_sha256(target) == file_sha256(source)
    manifest = json.loads((tmp_path / group["destination"] / "manifest.json").read_text())
    assert manifest["originals_retained"] and not manifest["deletion_authorized"]
    index = json.loads((tmp_path / "logs/index.json").read_text())
    assert index["sessions"][0]["state"] == "imported_historical"
    with pytest.raises(ValueError, match="reconciliation"):
        log_copy.apply_log_copy(output, identity, log_copy.CONFIRM_COPY, tmp_path)


def test_changed_group_blocks_copy(tmp_path, monkeypatch):
    source, output, plan = setup_plan(tmp_path)
    monkeypatch.setattr(log_copy, "assert_idle", lambda root: None)
    source.write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="changed"):
        log_copy.apply_log_copy(output, canonical_json_hash(plan), log_copy.CONFIRM_COPY, tmp_path)
    assert source.exists()
    assert not (tmp_path / plan["groups"][0]["destination"]).exists()


def test_log_copy_rechecks_membership_before_copy(tmp_path, monkeypatch):
    import subprocess
    from lithiumscope.core.reproducibility import canonical_json_hash
    from lithiumscope.results.packaging.review.audit import run_audit
    from lithiumscope.results.packaging.logs.log_migration import plan_log_migration
    from lithiumscope.results.packaging.logs import log_copy

    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    source = tmp_path / ".test_logs/pid_123/session.log"
    source.parent.mkdir(parents=True)
    source.write_text("old log")
    audit, _ = run_audit(tmp_path)
    output, plan = plan_log_migration(audit, tmp_path)
    calls = 0

    def idle(root):
        nonlocal calls
        calls += 1
        if calls == 2:
            (source.parent / "unexpected.log").write_text("new log")

    monkeypatch.setattr(log_copy, "assert_idle", idle)
    with pytest.raises(ValueError, match="Source group differs"):
        log_copy.apply_log_copy(output, canonical_json_hash(plan), log_copy.CONFIRM_COPY, tmp_path)
    assert source.exists()
    assert not (tmp_path / plan["groups"][0]["destination"]).exists()
