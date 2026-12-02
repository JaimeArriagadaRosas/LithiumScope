from pathlib import Path
import os
import subprocess
import sys


def _run_logging_probe(tmp_path: Path, code: str):
    env = os.environ.copy()
    env["LITHIUMSCOPE_LOG_DIR"] = str(tmp_path)
    env.pop("LITHIUMSCOPE_SESSION_DIR", None)
    env.pop("LITHIUMSCOPE_WORKER_SESSION_DIR", None)
    env["PYTHONPATH"] = str(next(parent for parent in Path(__file__).resolve().parents if (parent / "pyproject.toml").is_file()) / "src")
    return subprocess.run([sys.executable, "-c", code], check=True, capture_output=True, text=True, env=env, timeout=20)


def test_session_log_is_nonempty_and_errors_are_lazy(tmp_path):
    _run_logging_probe(
        tmp_path,
        "from lithiumscope.core.logging.session import configure_logging,get_logger,finalize_logging;"
        "configure_logging();get_logger('probe').info('hello');finalize_logging()",
    )
    sessions = list((tmp_path / "sessions").glob("session_*/session.log"))
    errors = list((tmp_path / "sessions").glob("session_*/errors.log"))
    assert len(sessions) == 1
    assert sessions[0].stat().st_size > 0
    text = sessions[0].read_text(encoding="utf-8")
    assert "SESSION_START" in text
    assert "SESSION_END" in text
    assert errors == []


def test_error_log_is_created_on_first_error(tmp_path):
    _run_logging_probe(
        tmp_path,
        "from lithiumscope.core.logging.session import configure_logging,get_logger,finalize_logging;"
        "configure_logging();get_logger('probe').error('boom');finalize_logging()",
    )
    errors = list((tmp_path / "sessions").glob("session_*/errors.log"))
    assert len(errors) == 1
    assert errors[0].stat().st_size > 0
    assert "boom" in errors[0].read_text(encoding="utf-8")


def test_owned_temporary_cleanup_and_maintenance_report(tmp_path):
    import json
    from lithiumscope.runtime.cache_manager import managed_temporary_directory
    from lithiumscope.runtime.maintenance import maintain_session

    cache = tmp_path / ".cache"
    unrelated = cache / "historical"
    unrelated.mkdir(parents=True)
    (unrelated / "keep.txt").write_text("preserve")
    session = tmp_path / "logs" / "sessions" / "session"
    session.mkdir(parents=True)
    with managed_temporary_directory(root=cache) as path:
        (path / "temporary.txt").write_text("scratch")
        assert path.is_dir()
    assert not path.exists()
    report = maintain_session(session, children_stopped=True, reason="normal")
    assert report["state"] == "completed"
    assert report["scientific_artifacts_deleted"] == 0
    assert (unrelated / "keep.txt").read_text() == "preserve"
    assert json.loads((session / "maintenance.json").read_text()) == report


def test_maintenance_skips_if_children_remain_active(tmp_path):
    from lithiumscope.runtime.maintenance import maintain_session
    assert maintain_session(tmp_path, children_stopped=False, reason="signal:SIGINT")["state"] == "skipped_children_active"
