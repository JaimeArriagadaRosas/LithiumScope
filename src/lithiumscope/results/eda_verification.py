"""Compact local evidence export for manual EDA verification."""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.core.reproducibility.fingerprint import _git_commit
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.organization.layout import model_result_root


def write_verification(state, records, *, root=None, scope="local_eda_and_train_only_data_preparation"):
    """Publish model-owned verification, without replacing a complete report on failure."""
    results = Path(root) if root is not None else RESULTS_DIR
    locations = {
        "descriptive_eda_only": ("eda", "verification"),
        "train_only_data_preparation": ("data_preparation", "verification"),
        "local_eda_and_train_only_data_preparation": ("data_preparation", "verification/combined"),
    }
    area, subdirectory = locations[scope]
    groups = {"M1": "model_1", "M2": "model_2", "model_1": "model_1", "model_2": "model_2"}
    normalized = {}
    for label, record in records.items():
        group = groups[label]
        if group in normalized:
            raise ValueError("Duplicate model verification")
        normalized[group] = record
    paths = {}
    timestamp = datetime.now(timezone.utc).isoformat()
    commit = _git_commit()
    for group, record in normalized.items():
        complete = record["state"] in {"COMPLETADO", "complete"}
        slot = "latest_complete.json" if complete else "latest_incomplete.json"
        directory = model_result_root(results, group, area) / subdirectory
        payload = {"schema_version": 1, "state": record["state"], "operation_state": state,
                   "git_commit": commit, "scope": scope, "created_at_utc": timestamp,
                   "model_fits": 0, "predictive_improvement_verified": False,
                   "models": {group: record}}
        paths[group] = write_json(directory / slot, payload)
        if complete:
            (directory / "latest_incomplete.json").unlink(missing_ok=True)
    return paths
