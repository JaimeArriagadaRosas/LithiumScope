from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import sys

from lithiumscope.core.logging.retention import cleanup_expired_logs


def test_concurrent_operations_share_session_but_not_operation_logs(tmp_path):
    env = os.environ.copy()
    env["LITHIUMSCOPE_LOG_DIR"] = str(tmp_path)
    env.pop("LITHIUMSCOPE_SESSION_DIR", None)
    env.pop("LITHIUMSCOPE_WORKER_SESSION_DIR", None)
    env["PYTHONPATH"] = str(next(parent for parent in Path(__file__).resolve().parents if (parent / "pyproject.toml").is_file()) / "src")
    code = """
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from lithiumscope.core.logging.session import get_logger, run_log, finalize_logging
barrier = Barrier(2)
def work(name):
    with run_log("prediction", name):
        barrier.wait(timeout=10)
        get_logger("probe").info("message-" + name)
with ThreadPoolExecutor(max_workers=2) as executor:
    list(executor.map(work, ["alpha", "beta"]))
finalize_logging()
"""
    subprocess.run([sys.executable, "-c", code], env=env, check=True, timeout=30)
    sessions = list((tmp_path / "sessions").glob("session_*"))
    assert len(sessions) == 1 and sessions[0].is_dir()
    session = sessions[0]
    general = [json.loads(line) for line in (session / "session.log").read_text(encoding="utf-8").splitlines()]
    assert {row["session_id"] for row in general} == {session.name}
    operations = list((session / "operations").glob("*/operation.log"))
    assert len(operations) == 2
    for path in operations:
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        ids = {row["operation_id"] for row in rows}
        assert len(ids) == 1 and None not in ids
        messages = [r["message"] for r in rows]
        assert sum(any("message-" + name in m for m in messages) for name in ("alpha", "beta")) == 1
        assert (path.parent / "resources.jsonl").is_file()
        manifest = json.loads((path.parent / "operation.json").read_text())
        assert manifest["state"] == "completed" and manifest["operation_id"] in ids
    metadata = json.loads((session / "session.json").read_text())
    assert metadata["state"] == "closed" and len(metadata["operations"]) == 2
    index = json.loads((tmp_path / "index.json").read_text())
    assert index["sessions"][0]["path"] == f"sessions/{session.name}"


def test_retention_preserves_training_session_evidence(tmp_path):
    session = tmp_path / "sessions" / "session_old"
    training = session / "training" / "run"
    training.mkdir(parents=True)
    (training / "status.json").write_text('{"state":"interrupted"}')
    path = training / "events.log"
    path.write_text("evidence")
    now = datetime.now(timezone.utc)
    old = (now - timedelta(days=60)).timestamp()
    os.utime(path, (old, old))
    cleanup_expired_logs(tmp_path, 14, 30, now)
    assert path.exists() and (training / "status.json").exists()
