"""Integrity-checked EDA artifacts; descriptive evidence is not a training holdout."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
from uuid import uuid4
from zipfile import BadZipFile

import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256


def verify_eda(directory: Path, expected_signature: str) -> bool:
    try:
        manifest_path = directory / "manifest.json"
        if directory.is_symlink() or manifest_path.is_symlink():
            return False
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        artifacts = manifest["artifacts"]
        if manifest["signature"] != expected_signature or manifest["state"] != "completed" or not artifacts:
            return False
        actual = {p.relative_to(directory).as_posix() for p in directory.rglob("*")
                  if p.is_file() and p != directory / "manifest.json"}
        from lithiumscope.results.organization.eda_tables import verify_catalog, CATALOG
        logical, books = verify_catalog(directory)
        # Old manifests stay byte-identical. New manifests seal physical files.
        legacy = set(logical) & set(artifacts)
        if legacy and (legacy != set(logical) or any(artifacts[name] != logical[name]["sha256"] for name in legacy)):
            return False
        physical = {name: digest for name, digest in artifacts.items() if name not in legacy}
        expected = set(physical)
        if logical:
            expected |= set(books) | {CATALOG}
        if actual != expected:
            return False
        return all(not (directory / relative).is_symlink()
                   and (directory / relative).resolve().is_relative_to(directory.resolve())
                   and file_sha256(directory / relative) == digest
                   for relative, digest in physical.items())
    except (OSError, ValueError, KeyError, TypeError, BadZipFile):
        return False


def find_compatible(root: Path, expected_signature: str) -> Path | None:
    for path in sorted(root.glob("eda_*"), reverse=True):
        if verify_eda(path, expected_signature):
            return path
    return None


def new_run(root: Path) -> Path:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S_%fZ")
    directory = root / f"eda_{stamp}_{uuid4().hex[:8]}"
    (directory / "tables").mkdir(parents=True, exist_ok=False)
    (directory / "figures").mkdir()
    return directory


def complete_run(directory: Path, *, signature_value: str, details: dict) -> Path:
    from lithiumscope.results.organization.thematic_exports import export_thematic
    from lithiumscope.results.organization.eda_tables import compact_eda_tables
    compact_eda_tables(directory)
    sources = sorted((directory / "tables").glob("*.csv"))
    if sources:
        export_thematic(directory / "exports", sources, scope="eda", strict=False)
    artifacts = {path.relative_to(directory).as_posix(): file_sha256(path)
                 for path in sorted(directory.rglob("*")) if path.is_file()}
    manifest = {
        "schema_version": 1, "run_id": directory.name,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "state": "completed", "scope": "descriptive_full_dataset",
        "signature": signature_value,
        **details, "artifacts": artifacts,
        # Descriptive evidence may be reused for reporting, never as fitted transforms.
        "training_reusable": False,
    }
    temporary = directory / "manifest.json.tmp"
    temporary.write_text(json.dumps(manifest, indent=2, ensure_ascii=False, allow_nan=False),
                         encoding="utf-8")
    temporary.replace(directory / "manifest.json")
    return directory


def fail_run(directory: Path, error: Exception) -> None:
    (directory / "failure.json").write_text(json.dumps({
        "state": "failed", "error_type": type(error).__name__, "error": str(error),
    }, indent=2, ensure_ascii=False), encoding="utf-8")


def attach_training_eda(directory: Path, context, protocol: dict) -> Path:
    """Reference exactly the inspected evidence, without consuming its statistics for fit."""
    manifest_path = directory / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not verify_eda(directory, manifest["signature"]):
        raise ValueError("EDA evidence failed integrity verification")
    if manifest.get("development_protocol") != protocol:
        raise ValueError("EDA evidence belongs to different development folds")
    required = {"tables/outer_train_summary.csv", "tables/outer_train_features.csv"}
    if not required <= set(manifest["artifacts"]):
        raise ValueError("EDA TRAIN-only evidence is incomplete")
    summary = pd.read_csv(directory / "tables/outer_train_summary.csv")
    if list(summary["fold"]) != list(range(1, protocol["fold_count"] + 1)):
        raise ValueError("EDA fold coverage differs")
    target = context.manifests / "eda_evidence.json"
    payload = {"eda_run_id": directory.name, "manifest_sha256": file_sha256(manifest_path),
               "signature": manifest["signature"], "development_protocol": protocol,
               "scope": "reporting_and_preflight_only", "fitted_transform_reuse": False}
    target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return target


def write_descriptive_csvs(tables, directory):
    """Export shared descriptive tables, preserving the correlation index."""
    for name, frame in tables.items():
        frame.to_csv(directory / f"{name}.csv", index=name == "spearman_correlations")
