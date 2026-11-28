"""Finalization maintenance: process-owned cache only; historical cleanup is E2."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from lithiumscope.results.atomic_exports import write_json
from lithiumscope.runtime.cache_manager import finalize_owned_temporaries


def maintain_session(directory: Path, *, children_stopped: bool, reason: str) -> dict:
    report = {"schema_version": 1, "timestamp_utc": datetime.now(timezone.utc).isoformat(),
              "shutdown_reason": reason, "children_stopped": children_stopped,
              "historical_logs_deleted": 0, "scientific_artifacts_deleted": 0,
              "retention_policy": "historical_cleanup_deferred_until_E2"}
    if children_stopped:
        report.update(finalize_owned_temporaries())
        report["state"] = "partial" if report["pending_owned_temporaries"] else "completed"
    else:
        report["state"] = "skipped_children_active"
    write_json(directory / "maintenance.json", report)
    return report
