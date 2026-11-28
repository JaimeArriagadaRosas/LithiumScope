"""Portable lifecycle records for newly generated log sessions and operations."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path

from lithiumscope.results.atomic_exports import write_json


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def start_session(directory: Path, identity: str, *, worker: bool) -> None:
    write_json(directory / "session.json", {
        "schema_version": 1, "session_id": identity,
        "process_scope": "worker_or_test" if worker else "session",
        "state": "running", "started_at_utc": utc_now(),
        "paths_relative_to": "session_directory",
        "session_log": "session.log", "errors_log": None,
    })


def close_session(directory: Path, *, warnings: dict, errors: int) -> None:
    path = directory / "session.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    operations = []
    for item in sorted((directory / "operations").glob("*/operation.json")):
        if item.is_symlink() or item.parent.is_symlink():
            continue
        operations.append(item.relative_to(directory).as_posix())
    record.update(state="closed", ended_at_utc=utc_now(), warnings=warnings,
                  errors=errors, operations=operations,
                  errors_log="errors.log" if (directory / "errors.log").is_file() else None,
                  maintenance="maintenance.json" if (directory / "maintenance.json").is_file() else None)
    write_json(path, record)


def operation_record(directory: Path, identity: str, session_id: str,
                     category: str, name: str, started: str, *, state: str,
                     duration: float | None = None, parent_id: str | None = None) -> None:
    payload = {"schema_version": 1, "session_id": session_id,
               "operation_id": identity, "parent_operation_id": parent_id,
               "category": category, "name": name, "state": state,
               "started_at_utc": started, "paths_relative_to": "operation_directory",
               "operation_log": "operation.log",
               "resources": "resources.jsonl" if (directory / "resources.jsonl").is_file() else None}
    if duration is not None:
        payload.update(duration_seconds=duration, ended_at_utc=utc_now())
    write_json(directory / "operation.json", payload)
