"""Lifecycle of the official validation operation; retain diagnostic evidence."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path

from .evidence import write_json


def _now():
    return datetime.now(timezone.utc).isoformat()


@contextmanager
def validation_operation(root, parent, run_id, *, standalone, scope="validation"):
    session_id = parent.name
    logs = parent / "operations" / run_id
    logs.mkdir(parents=True, exist_ok=False)
    from lithiumscope.results.validation_storage import run_directory
    results = run_directory(root, scope, run_id)
    started = _now()
    marker = logs / ".active.json"
    process_start = None
    try:
        import psutil
        process_start = psutil.Process().create_time()
    except (ImportError, OSError):
        pass
    write_json(marker, {"pid": os.getpid(), "process_start": process_start})
    if standalone:
        write_json(parent / "session.json", {
            "schema_version": 1, "session_id": session_id, "state": "running",
            "started_at_utc": started, "process_scope": "standalone_validation",
            "paths_relative_to": "session_directory", "session_log": "session.log",
        })
        (parent / "session.log").write_text(json.dumps({
            "timestamp_utc": started, "session_id": session_id,
            "message": "VALIDATION_SESSION_START"}) + "\n", encoding="utf-8")
    record = {"schema_version": 1, "session_id": session_id, "operation_id": run_id,
              "run_id": run_id, "category": "tests", "name": "software_validation",
              "state": "running", "result_scope": scope, "started_at_utc": started,
              "results_path": results.relative_to(root).as_posix(),
              "paths_relative_to": "operation_directory_except_results_path",
              "operation_log": "operation.log", "events": "events.jsonl",
              "progress": "progress.jsonl", "resources": None}
    write_json(logs / "operation.json", record)
    try:
        yield logs
    finally:
        # A crash or interrupted export must not be represented as a passed suite.
        state = "interrupted_or_unavailable"
        try:
            summary = json.loads((results / "summary.json").read_text(encoding="utf-8"))
            if summary.get("run_id") == run_id and summary.get("session_id") == session_id:
                state = summary.get("state", state)
                record["exit_code"] = summary.get("exit_code")
        except (OSError, ValueError, AttributeError):
            pass
        record.update(state=state, ended_at_utc=_now())
        if not (logs / "operation.log").is_file():
            record["operation_log"] = None
        write_json(logs / "operation.json", record)
        if standalone:
            with (parent / "session.log").open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"timestamp_utc": _now(), "session_id": session_id,
                    "message": "VALIDATION_SESSION_END", "validation_state": state}) + "\n")
            write_json(parent / "session.json", {
                "schema_version": 1, "session_id": session_id, "state": "closed",
                "started_at_utc": started, "ended_at_utc": _now(),
                "process_scope": "standalone_validation", "session_log": "session.log",
                "paths_relative_to": "session_directory", "validation_state": state,
                "operations": [f"operations/{run_id}/operation.json"],
            })
        marker.unlink(missing_ok=True)
