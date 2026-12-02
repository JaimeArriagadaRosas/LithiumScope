"""Preboot status contract and operation-scoped evidence publication."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from lithiumscope.datasets.management.status import DatasetStatus
from lithiumscope.runtime.dependencies import DependencyStatus

REQUIRED_DATASETS = {"model_1_geochemistry", "model_2_sentinel2"}


@dataclass
class PrebootReport:
    python_ok: bool
    python_version: str
    platform: str
    core: list[DependencyStatus]
    ml: list[DependencyStatus]
    imagery: list[DependencyStatus]
    dev: list[DependencyStatus]
    datasets: list[DatasetStatus]
    configs_ok: bool
    writable_ok: bool
    placeholders_removed: int
    accelerator: str
    accelerator_name: str
    accelerator_diagnostic: str = ""
    nvidia_driver_available: bool = False
    nvidia_device_names: tuple[str, ...] = ()
    xgboost_cuda_available: bool = False
    virtualenv_active: bool = False
    visualization_backend: str = "unknown"
    report_path: str = ""
    dependency_repair: dict = field(default_factory=dict)

    @property
    def core_ready(self) -> bool:
        return (
            self.python_ok
            and self.configs_ok
            and self.writable_ok
            and all(item.available for item in self.core)
        )

    @property
    def ml_ready(self) -> bool:
        return all(item.available for item in self.ml)

    @property
    def imagery_ready(self) -> bool:
        return all(item.available for item in self.imagery)

    def dataset_ready(self, key: str) -> bool:
        return any(
            item.key == key and item.ready
            for item in self.datasets
        )

    @property
    def model_1_ready(self) -> bool:
        return (
            self.core_ready
            and self.ml_ready
            and self.dataset_ready("model_1_geochemistry")
        )

    @property
    def model_2_ready(self) -> bool:
        return (
            self.core_ready
            and all(item.available for item in self.ml if item.import_name not in {"torch", "pytorch_tabnet"})
            and self.dataset_ready("model_2_sentinel2")
        )

    @property
    def datasets_ready(self) -> bool:
        return all(
            self.dataset_ready(key)
            for key in REQUIRED_DATASETS
        )

    @property
    def training_ready(self) -> bool:
        return self.model_1_ready and self.model_2_ready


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
