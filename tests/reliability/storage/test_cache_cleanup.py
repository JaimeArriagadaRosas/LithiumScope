import json
import subprocess

import pytest

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.packaging.maintenance import cache_cleanup as cleanup
from lithiumscope.results.packaging.review.audit import run_audit
from lithiumscope.results.packaging.cache_policy import cache_category


def put(root, relative, text="example"):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_allowlist_preserves_unknown_and_scientific_files():
    assert cache_category(".cache/python/a.cpython-312.pyc") == "python_bytecode"
    assert cache_category("src/a/__pycache__/b.cpython-312.pyc") == "python_bytecode"
    assert cache_category(".pytest_cache/v/cache/nodeids") == "pytest_cache"
    assert cache_category(".ruff_cache/0.17.6/123456") == "ruff_cache"
    for path in ("logs/a.pyc", "results/a/__pycache__/b.cpython-312.pyc",
                 ".cache/temporary/file", ".test_logs/a.log", ".cache/python/notes.txt",
                 ".pytest_tmp/data.csv", ".ruff_cache/unknown.txt"):
        assert cache_category(path) is None


def test_preview_and_apply_only_verified_untracked_cache(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    disposable = put(tmp_path, ".cache/python/a.cpython-312.pyc")
    changing = put(tmp_path, "src/a/__pycache__/b.cpython-312.pyc")
    linked = put(tmp_path, ".cache/python/linked.cpython-312.pyc")
    tracked = put(tmp_path, ".cache/python/tracked.cpython-312.pyc")
    subprocess.run(["git", "add", "-f", str(tracked)], cwd=tmp_path, check=True)
    evidence = put(tmp_path, "results/model_1/runs/source/predictions.csv")
    put(tmp_path, "results/model_1/fine_tuning/preflight_test/preflight.json", json.dumps({
        "state": "complete", "fits": 0, "inputs": {
            evidence.relative_to(tmp_path).as_posix(): file_sha256(evidence),
            linked.relative_to(tmp_path).as_posix(): file_sha256(linked)}}))
    directory, _ = run_audit(tmp_path)
    output, plan, identity = cleanup.plan_cache_cleanup(directory, tmp_path)
    assert plan["files"] == 2
    assert disposable.exists() and changing.exists()
    monkeypatch.setattr(cleanup, "assert_idle", lambda root: None)
    with pytest.raises(ValueError, match="confirmation"):
        cleanup.apply_cache_cleanup(output, identity, "", tmp_path)
    changing.write_text("changed")
    receipt = cleanup.apply_cache_cleanup(output, identity, cleanup.CONFIRMATION, tmp_path)
    assert receipt["files_removed"] == 1 and receipt["files_skipped"] == 1
    assert receipt["critical_inputs_verified"]
    assert not disposable.exists()
    assert all(p.exists() for p in (changing, linked, tracked, evidence))
    with pytest.raises(ValueError, match="already applied"):
        cleanup.apply_cache_cleanup(output, identity, cleanup.CONFIRMATION, tmp_path)


def test_busy_workspace_blocks_cleanup(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    path = put(tmp_path, ".cache/python/a.cpython-312.pyc")
    audit, _ = run_audit(tmp_path)
    output, _, identity = cleanup.plan_cache_cleanup(audit, tmp_path)

    def busy(root):
        raise RuntimeError("Other workspace runtime active")

    monkeypatch.setattr(cleanup, "assert_idle", busy)
    with pytest.raises(RuntimeError, match="runtime active"):
        cleanup.apply_cache_cleanup(output, identity, cleanup.CONFIRMATION, tmp_path)
    assert path.exists()
    assert not (output / "journal.jsonl").exists()


def test_empty_residual_directories_are_planned_and_rechecked(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    for name in ("%DST%/empty", ".pytest_cache/v/cache", ".pytest_tmp/empty",
                 ".ruff_cache", "src/a/__pycache__", ".cache/python/empty", ".github"):
        (tmp_path / name).mkdir(parents=True)
    log = put(tmp_path, ".test_logs/old/session.log")
    audit, _ = run_audit(tmp_path)
    output, plan, identity = cleanup.plan_cache_cleanup(audit, tmp_path)
    assert plan["files"] == 0
    assert {".pytest_cache", "%DST%", ".ruff_cache", ".pytest_tmp", "src/a/__pycache__"} <= set(plan["directories"])
    assert ".github" not in plan["directories"]
    assert ".cache/python" not in plan["directories"]
    assert ".test_logs" not in plan["directories"]
    new = put(tmp_path, "%DST%/empty/new.txt")
    monkeypatch.setattr(cleanup, "assert_idle", lambda root: None)
    events = []
    receipt = cleanup.apply_cache_cleanup(output, identity, cleanup.CONFIRMATION, tmp_path,
                                          progress=lambda *args: events.append(args))
    assert receipt["directories_removed"] > 0 and receipt["directories_skipped"] == 2
    assert new.exists() and log.exists()
    assert (tmp_path / ".github").is_dir() and (tmp_path / ".cache/python").is_dir()
    assert not (tmp_path / ".pytest_cache").exists()
    assert events[-1][0] == "directories"
    assert events[-1][1] == events[-1][2]
