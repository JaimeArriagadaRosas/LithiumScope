"""Persist preboot evidence inside an identified session operation."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path
    from lithiumscope.runtime.preboot import PrebootReport


def _save_report(report: PrebootReport) -> Path:
    from dataclasses import asdict
    import json

    from lithiumscope.core.logging.session import current_session_directory, current_session_id
    from lithiumscope.core.logging.context import unique_id
    from lithiumscope.core.logging.session_manifest import utc_now
    from lithiumscope.results.atomic_exports import write_json, write_text

    session = current_session_directory()
    identity = unique_id("preboot")
    directory = session / "operations" / identity
    directory.mkdir(parents=True, exist_ok=False)
    path = directory / "preboot_report.json"
    report.report_path = str(path)  # Runtime UI may display the local location.
    payload = asdict(report)
    for field in ("core_ready", "ml_ready", "imagery_ready", "datasets_ready",
                  "model_1_ready", "model_2_ready", "training_ready"):
        payload[field] = getattr(report, field)
    payload.update(report_path="preboot_report.json", session_log="session.log",
                   error_log="errors.log", paths_relative_to="operation_and_session")
    write_json(path, payload)
    state = "completed" if report.core_ready else "failed"
    event = {"timestamp_utc": utc_now(), "session_id": current_session_id(),
             "operation_id": identity, "operation_category": "initialization",
             "state": state, "message": "PREBOOT_REPORT_SAVED"}
    write_text(directory / "operation.log", json.dumps(event) + "\n")
    write_json(directory / "operation.json", {
        "schema_version": 1, "session_id": current_session_id(),
        "operation_id": identity, "category": "initialization", "name": "preboot",
        "state": state, "recorded_at_utc": event["timestamp_utc"],
        "scope": "completed_report_not_full_preboot_trace",
        "operation_log": "operation.log", "report": "preboot_report.json",
        "paths_relative_to": "operation_directory", "resources": None,
    })
    return path
