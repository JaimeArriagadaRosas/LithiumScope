import json
import subprocess

from lithiumscope.results.packaging.review.audit import run_audit
from lithiumscope.results.packaging.logs.log_migration import plan_log_migration


def put(root, relative, value="log"):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8")
    return path


def test_plan_preserves_source_group_and_activity_marker(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    log = put(tmp_path, ".test_logs/pid_123/sessions/s1/session.log")
    put(tmp_path, ".test_logs/pid_123/errors/error.log")
    put(tmp_path, ".test_logs/pid_456/sessions/s2/.active.json", '{"pid":456}')
    put(tmp_path, ".test_logs/pid_456/sessions/s2/session.log")
    put(tmp_path, "logs/preboot/preboot_old.json", "{}")
    put(tmp_path, ".pytest_tmp/test_case0/original.csv", "x")
    audit, _ = run_audit(tmp_path)
    output, plan = plan_log_migration(audit, tmp_path)
    groups = {g["source"]: g for g in plan["groups"]}
    assert plan["copy_preview_groups"] == 2
    assert plan["copy_preview_files"] == 3
    assert plan["blocked_groups"] == 1
    assert plan["fixture_review_groups"] == 1
    assert "activity_marker_requires_reconciliation" in groups[".test_logs/pid_456"]["blockers"]
    assert all(f["destination"].startswith("logs/sessions/imported_") for f in groups[".test_logs/pid_123"]["files"])
    assert log.exists()
    assert not (tmp_path / groups[".test_logs/pid_123"]["destination"]).exists()
    assert json.loads((output / "plan.json").read_text())["deletion_authorized"] is False


def test_changed_source_or_external_reference_blocks_whole_group(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    source = put(tmp_path, ".test_logs/pid_123/sessions/s1/session.log")
    put(tmp_path, "logs/preboot/preboot_old.json", "{}")
    # Preflight protection is checked separately; changed group membership is enough to block.
    audit, _ = run_audit(tmp_path)
    put(tmp_path, ".test_logs/pid_123/new.log")
    _, plan = plan_log_migration(audit, tmp_path)
    group = next(g for g in plan["groups"] if g["source"] == ".test_logs/pid_123")
    assert group["decision"] == "blocked"
    assert "changed_or_unsafe_source" in group["blockers"]
    assert source.exists()
