"""Model 2 EDA uses the configured training feature loader, not M1 preparation."""
from __future__ import annotations

from pathlib import Path
import numpy as np
import pandas as pd

from lithiumscope.results.organization.run_paths import eda_runs
from lithiumscope.core.configuration.loading import load_config
from lithiumscope.core.reproducibility.eda_identity import signature
from lithiumscope.core.logging.session import get_logger
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import RESULTS_DIR
from lithiumscope.results.organization.layout import model_result_root, source_reference
from lithiumscope.model_2.preparation.training_data import load_model_2_training_frame
from lithiumscope.model_2.eda.quality import patch_quality
from lithiumscope.core.scientific.evaluation.fold_profiles import fold_profiles
from lithiumscope.core.scientific.evaluation.spatial_audit import audit_spatial_folds
from lithiumscope.model_2.validation.spatial import make_scientific_folds
from lithiumscope.model_2.preparation.features.v4_inputs import spectral_v4_enabled, load_spectral_v4_training_frame
from lithiumscope.results.eda_artifacts import complete_run, fail_run, find_compatible, new_run
from lithiumscope.model_2.eda.statistics import descriptive_tables
from lithiumscope.model_2.eda.population import target_profiles, identity_profiles, fold_label_support
from lithiumscope.model_2.eda.spectral_review import feature_review, quality_review, separation_sensitivity
from lithiumscope.model_2.eda.artifacts import write_descriptive_tables
from lithiumscope.model_2.eda.visualization import render_profiles
from lithiumscope.core.scientific.evaluation.fold_profiles import fold_protocol
from lithiumscope.results.eda_artifacts import attach_training_eda


def run_eda(path: Path, *, output_root: Path | None = None, frame=None, config=None,
            scientific_folds=None, quality_mask=None) -> Path:
    logger = get_logger("model_2.eda")
    logger.info("M2 EDA requested: %s", path)
    cfg = load_config("model_2") if config is None else config
    training = cfg["training"]
    target = str(training["lithium_column"])
    group = str(training.get("spatial_group_column", "spatial_group"))
    manifest = pd.read_csv(path)
    if frame is None:
        frame = (load_spectral_v4_training_frame(path, cfg) if spectral_v4_enabled(cfg)
                 else load_model_2_training_frame(path))
    frame = frame.reset_index(drop=True)
    if (len(frame) != len(manifest) or not np.array_equal(frame[target].to_numpy(), manifest[target].to_numpy())
            or group not in frame or group not in manifest
            or not np.array_equal(frame[group].astype(str).to_numpy(), manifest[group].astype(str).to_numpy())):
        raise ValueError("M2 EDA feature rows do not match manifest labels/groups")
    features = [name for name in frame if name not in {target, group, "sample_id"}]
    metadata = [name for name in ("sample_id", "source_dataset", "longitude", "latitude",
                "sentinel_scene_id", "sentinel_cloud_cover", "sentinel_datetime", "rock_type",
                "material", "publication", "source_sample", "source_file") if name in manifest]
    combined = frame.reset_index(drop=True).copy()
    for name in metadata:
        if name not in combined:
            combined[name] = manifest[name].to_numpy()
    qa, qa_audit = patch_quality(path, cfg, manifest)
    for name in qa:
        if name not in combined:
            combined[name] = qa[name].to_numpy()
    if "source_cohort" in combined and "source_cohort" not in metadata:
        metadata.append("source_cohort")
    root = output_root if output_root is not None else eda_runs(RESULTS_DIR, "model_2")
    validation = cfg.get("validation", {})
    folds, protocol, fold_state = scientific_folds, None, "not_available"
    eligibility = qa["train_eligible"].to_numpy(bool) if "train_eligible" in qa else None
    if quality_mask is not None and (eligibility is None or not np.array_equal(eligibility, quality_mask)):
        raise ValueError("EDA and training QA disagree")
    if folds is None and "folds" in validation and combined[group].nunique() >= int(validation["folds"]):
        model = cfg["model"]
        try:
            folds = make_scientific_folds(combined[target], combined[group],
                n_splits=int(validation["folds"]), random_state=int(model.get("random_seed", 42)),
                quantile=float(model["high_lithium_quantile"]),
                fixed_threshold_ppm=model.get("fixed_threshold_ppm"))
        except ValueError:
            fold_state = "blocked_spatial_partition"
    if folds is not None:
        protocol = fold_protocol(frame[features], combined[target], combined[group],
            [(f.train_idx, f.test_idx) for f in folds], eligible=eligibility,
            endpoints=[f.label_threshold_ppm for f in folds])
    key = signature("model_2", path, cfg, combined, protocol=protocol)
    cached = find_compatible(root, key)
    if cached:
        logger.info("Reusing verified EDA: %s", cached)
        print(f"[OK] EDA descriptivo compatible reutilizado: {cached}")
        return cached
    directory = new_run(root)
    try:
        tables = directory / "tables"
        print("[1/4] Población, Li, etiquetas e identidades", flush=True)
        calculated=descriptive_tables(combined,features,target)
        calculated.update(target_profiles(combined,target,group))
        calculated.update(identity_profiles(combined,features,target,group,folds))
        print("[2/4] Calidad local y separación espectral SOLO TRAIN", flush=True)
        calculated.update(quality_review(combined,target))
        calculated.update(feature_review(combined,features,target,folds,eligibility))
        calculated["outer_class_support"] = fold_label_support(combined,folds,target,group,eligibility)
        write_descriptive_tables(calculated,combined,target,group,metadata,qa,tables)
        print("[3/4] Representatividad y separación espacial", flush=True)
        if folds is not None:
            fold_summary, fold_features = fold_profiles(frame[features], combined[target], combined[group],
                [(f.train_idx, f.test_idx) for f in folds], eligibility)
            fold_summary["label_threshold_ppm"] = [f.label_threshold_ppm for f in folds]
            fold_summary["train_positive_count"] = [
                int(f.y_train[eligibility[f.train_idx]].sum()) if eligibility is not None else int(f.y_train.sum())
                for f in folds]
            fold_summary.to_csv(tables / "outer_train_summary.csv", index=False)
            fold_features.to_csv(tables / "outer_train_features.csv", index=False)
            spatial_summary, spatial_rows = audit_spatial_folds(combined, combined[group],
                [(f.train_idx, f.test_idx) for f in folds], eligible=eligibility,
                patch_side_m=float(cfg["imagery"].get("patch_size_m", 640)),
                minimum_distance_m=float(validation.get("minimum_distance_m", 0)))
            spatial_summary.to_csv(tables / "outer_spatial_summary.csv", index=False)
            spatial_rows.to_csv(tables / "outer_spatial_nearest.csv", index=False)
            separation_sensitivity(spatial_rows).to_csv(tables / "spatial_buffer_sensitivity.csv", index=False)
            fold_state = "group_kfold_train_profiles"
        print("[4/4] Figuras, hipótesis y evidencia verificable", flush=True)
        render_profiles(directory/"figures",combined,target,calculated)
        from lithiumscope.results.atomic_exports import write_json
        conflicts = calculated["identity_conflicts"]
        hypotheses = {"scope": "descriptive_only", "model_fits": 0, "rows_removed": 0,
            "identity_conflicting_clusters": int(conflicts.fixed_conflicting.sum()),
            "qa_review_rows": int((~eligibility).sum()) if eligibility is not None else None,
            "high_correlation_pairs": len(calculated["spectral_high_correlation"]),
            "class_support_available": folds is not None,
            "treatment_hypotheses": [
                "review_identical_patch_label_conflicts_before_aggregation",
                "compare_quality_recovery_without_removing_outer_test",
                "compare_v3_v4_and_redundancy_only_with_inner_train_selection",
                "review_class_support_by_region_and_scene_before_expansion",
                "preserve_historical_labels_and_folds_for_paired_reference"]}
        write_json(directory/"diagnosis.json", hypotheses)
        print(calculated["cohort_summary"].to_string(index=False))
        completed = complete_run(directory, signature_value=key, details={
            "model_group": "model_2", **source_reference(path), "source_sha256": file_sha256(path),
            "rows_raw": len(manifest), "rows_prepared": len(frame), "features": len(features),
            "feature_names": features, "effective_config": cfg,
            "quality_audit": qa_audit, "fold_profile_state": fold_state, "development_protocol": protocol,
            "integral_diagnosis": hypotheses, "eda_revision": "m2_integral_v1",
            "feature_extractor": "configured_v4" if spectral_v4_enabled(cfg) else "configured_legacy",
            "limitations": ["Full-cohort descriptive analysis, not holdout evidence.",
                            "V4 local re-extraction verifies all 44 red-edge descriptors; legacy block verified separately." if spectral_v4_enabled(cfg) else "Legacy cache bound to ordered sample and image identities.",
                            "Scene cloud cover is not patch-local valid-pixel quality."],
        })
        logger.info("M2 EDA completed: %s", completed)
        return completed
    except Exception as exc:
        logger.exception("M2 EDA failed: %s", directory)
        fail_run(directory, exc)
        raise


def record_training_eda(path, frame, config, folds, quality_mask, context):
    target = config["training"]["lithium_column"]
    group = config["training"]["spatial_group_column"]
    x = frame.drop(columns=[target, group])
    protocol = fold_protocol(x, frame[target], frame[group],
        [(f.train_idx, f.test_idx) for f in folds], eligible=quality_mask,
        endpoints=[f.label_threshold_ppm for f in folds])
    directory = run_eda(path, frame=frame, config=config,
                        scientific_folds=folds, quality_mask=quality_mask)
    attach_training_eda(directory, context, protocol)
    context.tracker.event("eda_evidence_verified", eda_run_id=directory.name)
