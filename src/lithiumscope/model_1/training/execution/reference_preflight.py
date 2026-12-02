"""Phase-5 training orchestration: verify frozen evidence before any candidate fit."""
from __future__ import annotations

import json

from lithiumscope.results.organization.run_paths import eda_run
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR, MODELS_DIR
from lithiumscope.model_1.preparation.training_data import prepare_training_data
from lithiumscope.model_1.validation.reference_checkpoint import (
    SOURCE_SHA, load_reference_checkpoint,
)
from lithiumscope.model_1.validation.spatial import materialize_regression_splits
from lithiumscope.results.eda_artifacts import attach_training_eda
from lithiumscope.core.scientific.evaluation.fold_profiles import fold_protocol
from lithiumscope.results.atomic_exports import write_json

EDA_RUN = "eda_20261128T113124_016337Z_5451af22"


def prepare_reference_phase(source, config, *, root=RESULTS_DIR):
    if file_sha256(source) != SOURCE_SHA:
        raise ValueError("Phase 5 requires the approved frozen M1 source")
    eda = eda_run(root, "model_1", EDA_RUN)
    manifest = json.loads((eda / "manifest.json").read_text(encoding="utf-8"))
    historical_config = {k: v for k, v in config.items() if k != "reduced_training"}
    if manifest["source_sha256"] != SOURCE_SHA or manifest["effective_config"] != historical_config:
        raise ValueError("Phase 5 configuration differs from the reviewed EDA")
    from lithiumscope.results.eda_artifacts import verify_eda
    if not verify_eda(eda, manifest["signature"]):
        raise ValueError("Reviewed EDA evidence is not intact")
    prepared = prepare_training_data(source, model_family="common")
    validation = config["validation"]
    prepared.outer_splits, prepared.validation_strategy = materialize_regression_splits(
        prepared.x, prepared.y, prepared.groups, int(validation["outer_folds"]),
        int(validation["random_seed"]), require_groups=True)
    references, evidence = load_reference_checkpoint(source, prepared, root=root)
    if evidence["development_protocol"] != manifest["development_protocol"]:
        raise ValueError("Reviewed EDA and reference folds differ")
    evidence["eda_run_id"] = EDA_RUN
    evidence["eda_manifest_sha256"] = file_sha256(eda / "manifest.json")
    print("[OK] Fase 5: fuente, snapshot, EDA, particiones y referencias verificadas; sin ajustes.")
    return prepared, references, evidence


def attach_reference_evidence(context, prepared, evidence, *, root=RESULTS_DIR):
    protocol = fold_protocol(prepared.x, prepared.y, prepared.groups, prepared.outer_splits,
                             strategy=prepared.validation_strategy)
    if protocol != evidence["development_protocol"]:
        raise ValueError("Training preflight changed the reviewed partition")
    eda = eda_run(root, "model_1", evidence["eda_run_id"])
    if file_sha256(eda / "manifest.json") != evidence["eda_manifest_sha256"]:
        raise ValueError("Reviewed EDA changed during training preflight")
    attach_training_eda(eda, context, protocol)
    write_json(context.manifests / "phase5_reference_preflight.json", evidence)
    context.tracker.event("phase5_reference_preflight_verified", reference_run=evidence["run_id"])


def verify_completed_reference(context, evidence):
    recorded = json.loads((context.manifests / "phase5_reference_preflight.json").read_text(encoding="utf-8"))
    report = json.loads((context.manifests / "phase5_reference_gate.json").read_text(encoding="utf-8"))
    winner = context.tracker.payload.get("summary", {}).get("winner")
    if (recorded != evidence or not winner or report["release_eligible"] is not False
            or not any(row["algorithm"] == winner and row["passed"] is True for row in report["candidates"])):
        raise ValueError("Completed phase-5 reference evidence is incompatible")
    artifact = MODELS_DIR / "model_1/trained" / context.run_id
    integrity = json.loads((artifact / "artifact_integrity.json").read_text(encoding="utf-8"))
    for name, digest in integrity["files"].items():
        if name not in {"model.joblib", "metadata.json", "feature_schema.json", "dataset_manifest.json",
                        "training_config.yaml", "final_fit_contract.json"} or file_sha256(artifact / name) != digest:
            raise ValueError("Completed phase-5 candidate integrity differs")
    if "model.joblib" not in integrity["files"] or "metadata.json" not in integrity["files"]:
        raise ValueError("Completed phase-5 candidate missing")


if __name__ == "__main__":
    from lithiumscope.core.configuration.loading import load_config
    from lithiumscope.datasets.management.sources.local import local_training_source
    prepare_reference_phase(local_training_source("model_1"), load_config("model_1"))
