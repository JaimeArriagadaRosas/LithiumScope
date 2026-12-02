"""Transactional installation of verified, distributed model bundles."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import tempfile

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import MODELS_DIR
from lithiumscope.distribution.github_releases import ModelRelease
from lithiumscope.persistence.active_models import set_active_models
from lithiumscope.distribution.bundle_validation import (
    _discover_artifacts, _release_manifest, _safe_extract,
    _validate_deserialization, _validate_manifest_against_artifacts,
)


@dataclass(frozen=True)
class InstalledModel:
    model_group: str
    run_id: str
    algorithm: str
    model_path: Path
    model_sha256: str


@dataclass(frozen=True)
class InstallationResult:
    release_tag: str
    asset_name: str
    asset_sha256: str
    models: tuple[InstalledModel, ...]
    receipt_path: Path


def _prepare_installation(
    model_group: str,
    artifact_dir: Path,
    metadata: dict,
) -> tuple[InstalledModel, Path | None, Path]:
    run_id = str(
        metadata.get("run_id")
        or artifact_dir.name
    )
    if not run_id or Path(run_id).name != run_id or any(x in run_id for x in ("..","/","\\",":")):
        raise RuntimeError(
            f"El artefacto {model_group} no contiene run_id."
        )

    target_root = (
        MODELS_DIR
        / model_group
        / "trained"
    )
    target_root.mkdir(
        parents=True,
        exist_ok=True,
    )
    destination = target_root / run_id
    source_model = artifact_dir / "model.joblib"
    source_hash = file_sha256(source_model)

    if destination.exists():
        existing_model = destination / "model.joblib"
        if (
            existing_model.is_file()
            and file_sha256(existing_model) == source_hash
        ):
            installed = InstalledModel(
                model_group=model_group,
                run_id=run_id,
                algorithm=str(
                    metadata.get(
                        "algorithm",
                        "unknown",
                    )
                ),
                model_path=existing_model,
                model_sha256=source_hash,
            )
            return installed, None, destination
        raise RuntimeError(
            "Ya existe un artefacto distinto con el mismo run_id: "
            f"{destination}"
        )

    staging = (
        target_root
        / f".{run_id}.installing"
    )
    if staging.exists():
        shutil.rmtree(staging)
    shutil.copytree(
        artifact_dir,
        staging,
    )
    staged_model = staging / "model.joblib"
    if (
        not staged_model.is_file()
        or file_sha256(staged_model)
        != source_hash
    ):
        shutil.rmtree(
            staging,
            ignore_errors=True,
        )
        raise RuntimeError(
            f"El modelo {model_group} cambió durante la instalación."
        )

    installed = InstalledModel(
        model_group=model_group,
        run_id=run_id,
        algorithm=str(
            metadata.get(
                "algorithm",
                "unknown",
            )
        ),
        model_path=destination / "model.joblib",
        model_sha256=source_hash,
    )
    return installed, staging, destination


def install_release_bundle(
    archive: Path,
    release: ModelRelease,
    *,
    asset_sha256: str,
) -> InstallationResult:
    if file_sha256(archive) != asset_sha256:
        raise ValueError("El ZIP cambió antes de la instalación")
    if release.asset_digest and release.asset_digest != "sha256:"+asset_sha256:
        raise ValueError("El SHA-256 del ZIP no coincide con el release")
    MODELS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    with tempfile.TemporaryDirectory(
        prefix=".release_extract_",
        dir=MODELS_DIR,
    ) as temporary:
        extracted = Path(temporary)
        _safe_extract(
            archive,
            extracted,
        )
        manifest = _release_manifest(
            extracted,
            release,
        )
        artifacts = _discover_artifacts(
            extracted
        )
        _validate_manifest_against_artifacts(
            manifest,
            artifacts,
        )
        _validate_deserialization(
            artifacts
        )

        prepared = [
            _prepare_installation(
                model_group,
                artifact_dir,
                metadata,
            )
            for model_group, (
                artifact_dir,
                metadata,
            ) in sorted(
                artifacts.items()
            )
        ]

        committed: list[Path] = []
        try:
            for _, staging, destination in prepared:
                if staging is None:
                    continue
                os.replace(
                    staging,
                    destination,
                )
                committed.append(
                    destination
                )
        except Exception:
            for destination in reversed(
                committed
            ):
                shutil.rmtree(
                    destination,
                    ignore_errors=True,
                )
            for _, staging, _ in prepared:
                if (
                    staging is not None
                    and staging.exists()
                ):
                    shutil.rmtree(
                        staging,
                        ignore_errors=True,
                    )
            raise

    installed = tuple(
        item
        for item, _, _ in prepared
    )
    active_paths = {
        item.model_group: item.model_path
        for item in installed
    }
    set_active_models(
        active_paths,
        source={
            "type": "github_release",
            "tag": release.tag_name,
            "asset": release.asset_name,
            "release_url": release.html_url,
            "asset_sha256": asset_sha256,
        },
    )

    receipt = {
        "schema_version": 1,
        "release_tag": release.tag_name,
        "release_name": release.release_name,
        "release_url": release.html_url,
        "asset_name": release.asset_name,
        "asset_sha256": asset_sha256,
        "installed_at_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "models": {
            item.model_group: {
                "run_id": item.run_id,
                "algorithm": item.algorithm,
                "model_path": str(
                    item.model_path
                ),
                "model_sha256": (
                    item.model_sha256
                ),
            }
            for item in installed
        },
    }
    receipt_path = (
        MODELS_DIR
        / "installed_release.json"
    )
    temporary_receipt = (
        receipt_path.with_suffix(
            ".json.tmp"
        )
    )
    temporary_receipt.write_text(
        json.dumps(
            receipt,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    temporary_receipt.replace(
        receipt_path
    )

    return InstallationResult(
        release_tag=release.tag_name,
        asset_name=release.asset_name,
        asset_sha256=asset_sha256,
        models=installed,
        receipt_path=receipt_path,
    )
