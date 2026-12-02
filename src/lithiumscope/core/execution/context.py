from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
import json
from pathlib import Path
import shutil

from lithiumscope.core.execution.tracker import ExperimentTracker
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import CONFIG_DIR, RESULTS_DIR, project_relative_path
from lithiumscope.core.configuration.layout import DEFAULT_CONFIG_FILES, CONFIG_GROUPS
from lithiumscope.core.configuration.loading import read_group
from lithiumscope.results.organization.layout import model_result_root
from lithiumscope.core.execution.resume import find_compatible_run


def _new_run_id() -> str:
    local = datetime.now().astimezone()
    offset = local.strftime("%z").replace("+", "p").replace("-", "m")
    from uuid import uuid4
    return local.strftime("training_%Y%m%d_%H%M%S_") + offset + "_" + uuid4().hex[:8]


@dataclass(frozen=True)
class RunContext:
    model_group: str
    run_id: str
    root: Path
    figures: Path
    tables: Path
    exports: Path
    manifests: Path
    config_snapshot: Path
    checkpoints: Path
    tracker: ExperimentTracker
    resumed: bool = False

    @classmethod
    def create(
        cls,
        model_group: str,
        *,
        training_signature: str | None = None,
        resume: bool = True,
    ) -> "RunContext":
        from lithiumscope.core.logging.training import (
            active_training_dir,
            register_training_run,
        )
        parent_log = active_training_dir()
        existing = (
            find_compatible_run(model_group, training_signature)
            if resume and training_signature
            else None
        )
        if existing is not None:
            tracker = ExperimentTracker.load(existing)
            if parent_log:
                tracker.attach_summary(training_session_log=project_relative_path(parent_log))
                register_training_run(model_group, existing)
            return cls(
                model_group=model_group,
                run_id=existing.name,
                root=existing,
                figures=existing / "figures",
                tables=existing / "tables",
                exports=existing / "exports",
                manifests=existing / "manifests",
                config_snapshot=existing / "config",
                checkpoints=existing / "checkpoints",
                tracker=tracker,
                resumed=True,
            )

        run_id = _new_run_id()
        root = model_result_root(RESULTS_DIR, model_group, "runs") / run_id
        figures = root / "figures"
        tables = root / "tables"
        exports = root / "exports"
        manifests = root / "manifests"
        config_snapshot = root / "config"
        checkpoints = root / "checkpoints"
        root.mkdir(parents=True,exist_ok=False)
        for directory in (
            figures,
            tables,
            exports,
            manifests,
            config_snapshot,
            checkpoints,
        ):
            directory.mkdir(parents=True, exist_ok=True)

        config_hashes: dict[str, str] = {}
        for relative in DEFAULT_CONFIG_FILES:
            config_path = CONFIG_DIR / relative
            if not config_path.is_file():
                continue
            destination = config_snapshot / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(config_path, destination)
            config_hashes[relative] = file_sha256(destination)
        # These effective snapshots belong to the run, not the live config tree.
        # Existing artifact finalizers consume the complete model mapping.
        import yaml
        for group in ("model_1", "model_2"):
            if all((config_snapshot / part).is_file() for part in CONFIG_GROUPS[group]):
                destination = config_snapshot / f"{group}.yaml"
                destination.write_text(yaml.safe_dump(read_group(group, config_snapshot),
                    sort_keys=False, allow_unicode=True), encoding="utf-8")
                config_hashes[destination.name] = file_sha256(destination)

        (config_snapshot / "config_manifest.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "files": config_hashes,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        tracker = ExperimentTracker(root, run_id, model_group)
        tracker.attach_summary(
            config_hashes=config_hashes,
            training_signature=training_signature,
            display_name=run_id,
            training_session_log=project_relative_path(parent_log) if parent_log else None,
        )
        if parent_log:
            register_training_run(model_group, root)
        return cls(
            model_group=model_group,
            run_id=run_id,
            root=root,
            figures=figures,
            tables=tables,
            exports=exports,
            manifests=manifests,
            config_snapshot=config_snapshot,
            checkpoints=checkpoints,
            tracker=tracker,
            resumed=False,
        )
