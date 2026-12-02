"""Independent M2 scientific training component."""

from __future__ import annotations
from lithiumscope.model_2.training.execution.contracts import ScientificData
from lithiumscope.core.logging.session import get_logger


def prepare_scientific_data(
    cfg, context, fixed_threshold, lithium_column, manifest_path, q, requested_folds, seed, spatial_group_column, *, prepared=None
):
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.core.reproducibility.hashing import file_sha256
    import json
    from lithiumscope.model_2.preparation.training_data import load_model_2_training_frame
    from lithiumscope.model_2.validation.spatial import make_anchored_scientific_folds
    from lithiumscope.model_2.validation.spatial import make_scientific_folds
    import numpy as np
    import pandas as pd
    from lithiumscope.model_2.validation.spatial import scientific_labels
    from lithiumscope.model_2.validation.quality import training_quality_mask
    from lithiumscope.model_2.preparation.features.v4_inputs import (
        spectral_v4_enabled,
        load_spectral_v4_training_frame,
        combine_v4_quality_mask,
        verify_spectral_v4_source,
    )

    logger = get_logger("model_2.scientific_data")
    logger.info("Preparing scientific M2 data: %s", manifest_path)
    v4 = spectral_v4_enabled(cfg)
    if prepared is None:
        frame = load_spectral_v4_training_frame(manifest_path, cfg) if v4 else load_model_2_training_frame(manifest_path)
    else:
        from lithiumscope.model_2.preparation.targeted.evidence import verify_bundle
        frozen=PROJECT_ROOT/cfg["training"]["manifest_path"]
        prepared_record,frame,prepared_qa=verify_bundle(prepared,frozen,cfg)
    # Full-data target threshold is reserved for the final fitted model.
    # Evaluation labels are defined independently in each outer training fold.
    threshold = float(fixed_threshold) if fixed_threshold is not None else float(frame[lithium_column].quantile(q))
    groups = frame[spatial_group_column] if spatial_group_column in frame.columns else None
    x = frame.drop(columns=[column for column in (lithium_column, spatial_group_column) if column in frame.columns])
    quality_cfg = cfg.get("quality_training", {})
    quality_mask = None
    quality_audit = {
        "enabled": False,
        "manifest_rows": len(frame),
        "training_eligible": len(frame),
        "training_excluded": 0,
    }
    if prepared is not None:
        quality_mask=prepared_qa.train_eligible.to_numpy(bool)
        quality_audit={"enabled":True,"manifest_rows":len(frame),"training_eligible":int(quality_mask.sum()),
            "training_excluded":int((~quality_mask).sum()),"policy":"prepared_QA95_train_only",
            "all_outer_test_retained":True,"preparation_id":prepared.name}
        (context.manifests/"train_only_quality_policy.json").write_text(json.dumps(quality_audit,indent=2),encoding="utf-8")
    elif bool(quality_cfg.get("enabled", False)):
        inventory = PROJECT_ROOT / str(quality_cfg["inventory_path"])
        quality_mask, quality_audit = training_quality_mask(
            manifest_path,
            inventory_path=inventory,
            minimum_joint_valid=float(quality_cfg.get("minimum_joint_valid_fraction", 0.95)),
        )
        if len(quality_mask) != len(frame):
            raise ValueError("Model 2 QA mask must align with all feature rows")
        (context.manifests / "train_only_quality_policy.json").write_text(
            json.dumps(quality_audit, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        print(
            "Calidad científica SOLO TRAIN: "
            f"{quality_audit['training_eligible']} / {len(frame)} "
            "observaciones elegibles, sin eliminar ninguna observación TEST.",
            flush=True,
        )
    if v4 and prepared is None:
        if quality_mask is None:
            raise ValueError("M2 v4 requires TRAIN-only spectral QA95 enabled")
        quality_mask, quality_audit = combine_v4_quality_mask(
            quality_mask,
            manifest_path,
            cfg,
        )
        _, source_evidence = verify_spectral_v4_source(manifest_path, cfg)
        (context.manifests / "spectral_v4_source.json").write_text(
            json.dumps(source_evidence, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        (context.manifests / "train_only_quality_policy.json").write_text(
            json.dumps(quality_audit, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        print(
            "Modelo 2: control QA95 de bandas anteriores y red-edge "
            f"SOLO TRAIN: {quality_audit['training_eligible']} / {len(frame)}. "
            "Ninguna fila eliminada de TEST.",
            flush=True,
        )
    anchor = cfg["validation"].get("anchor_legacy", {})
    legacy_manifest = PROJECT_ROOT / str(cfg["training"]["manifest_path"])
    extended_manifest = manifest_path.resolve() != legacy_manifest.resolve()
    if extended_manifest and len(frame)>int(cfg["training"]["frozen_expected_rows"]) and bool(anchor.get("enabled", False)):
        old_sha = str(cfg["training"]["frozen_manifest_sha256"])
        if file_sha256(legacy_manifest) != old_sha:
            raise RuntimeError("M2 frozen historical reference dataset changed")
        base = pd.read_csv(legacy_manifest)
        expanded = pd.read_csv(manifest_path)
        baseline_count = int(cfg["training"]["frozen_expected_rows"])
        if (
            len(base) != baseline_count
            or len(expanded) < baseline_count
            or not np.array_equal(
                base.sample_id.to_numpy(),
                expanded.sample_id.iloc[:baseline_count].to_numpy(),
            )
            or not np.allclose(
                base.Li_icpms.to_numpy(dtype=float),
                expanded.Li_icpms.iloc[:baseline_count].to_numpy(dtype=float),
            )
            or not np.array_equal(
                base.spatial_group.to_numpy(),
                expanded.spatial_group.iloc[:baseline_count].to_numpy(),
            )
        ):
            raise RuntimeError("M2 expanded manifest altered historical sample rows")
        reference_file = PROJECT_ROOT / str(anchor["folds_file"])
        if file_sha256(reference_file) != str(anchor["folds_sha256"]):
            raise RuntimeError("M2 anchored baseline fold snapshot changed")
        historic_splits = json.loads(reference_file.read_text(encoding="utf-8"))
        scientific_folds = make_anchored_scientific_folds(
            frame[lithium_column],
            groups,
            historic_splits,
            baseline_count=baseline_count,
            allow_existing_groups=prepared is not None,
            quantile=q,
            fixed_threshold_ppm=fixed_threshold,
        )
        print(f"M2: evaluacion pareada con {baseline_count} muestras historicas en sus mismos folds espaciales.")
    else:
        scientific_folds = make_scientific_folds(
            frame[lithium_column],
            groups,
            n_splits=requested_folds,
            random_state=seed,
            quantile=q,
            fixed_threshold_ppm=fixed_threshold,
        )
    if prepared is not None:
        expected=json.loads((prepared/"folds.json").read_text(encoding="utf-8"))
        for f,r in zip(scientific_folds,expected,strict=True):
            if f.train_idx.tolist()!=r["train_indices"] or f.test_idx.tolist()!=r["test_indices"] or f.label_threshold_ppm!=r["label_threshold_ppm"]:
                raise ValueError("Prepared and training spatial partitions differ")
    from lithiumscope.core.scientific.evaluation.spatial_audit import audit_spatial_folds
    spatial_source = pd.read_csv(manifest_path)
    distance, nearest = audit_spatial_folds(spatial_source, groups,
        [(f.train_idx, f.test_idx) for f in scientific_folds], eligible=quality_mask,
        patch_side_m=float(cfg["imagery"].get("patch_size_m", 640)),
        minimum_distance_m=float(cfg["validation"].get("minimum_distance_m", 0)))
    distance.to_csv(context.manifests / "outer_spatial_summary.csv", index=False)
    nearest.to_csv(context.manifests / "outer_spatial_nearest.csv", index=False)
    if not distance["distance_policy_pass"].all():
        raise ValueError("Configured minimum TRAIN/TEST physical distance not met.")
    from lithiumscope.core.scientific.evaluation.nested_protocol import audit_nested_development, nested_summary
    optimization = cfg.get("optimization", {})
    # Legacy SVM still calibrates using spatial folds; all families do so with spatial_sigmoid.
    calibration = optimization.get("calibration_policy") == "spatial_sigmoid" or any(
        name in {"svm_rbf", "random_forest_spatial_calibrated"} for name in cfg["model"]["algorithms"])
    internal = audit_nested_development(spatial_source, groups, frame[lithium_column],
        [(f.train_idx, f.test_idx) for f in scientific_folds], inner_folds=int(cfg["validation"]["inner_folds"]),
        eligible=quality_mask, endpoints=[f.label_threshold_ppm for f in scientific_folds],
        final_endpoint=threshold, quantile=q, fixed_endpoint=fixed_threshold,
        minimum_distance_m=float(cfg["validation"].get("minimum_distance_m", 0)),
        patch_side_m=float(cfg["imagery"].get("patch_size_m", 640)),
        optimization=bool(optimization.get("enabled", False)), operating=True, calibration=calibration)
    internal.to_csv(context.manifests / "nested_spatial_summary.csv", index=False)
    nested = nested_summary(internal)
    (context.manifests / "nested_spatial_preflight.json").write_text(json.dumps(nested, indent=2), encoding="utf-8")
    if nested["state"] == "blocked":
        raise ValueError("Nested spatial preflight failed; see nested_spatial_summary.csv.")
    y = pd.Series(scientific_labels(scientific_folds, len(frame)), index=frame.index)
    y_full = (frame[lithium_column] >= threshold).astype(int)
    fold_ids = pd.Series(-1, index=frame.index, dtype=int)
    for fold_number, split in enumerate(scientific_folds, start=1):
        fold_ids.iloc[split.test_idx] = fold_number
    (context.manifests / "scientific_folds.json").write_text(
        __import__("json").dumps(
            [
                {
                    "fold": i,
                    "n_train": len(f.train_idx),
                    "n_test": len(f.test_idx),
                    "label_threshold_ppm": f.label_threshold_ppm,
                    "n_groups_train": f.n_groups_train,
                    "n_groups_test": f.n_groups_test,
                    "train_indices": f.train_idx.tolist(),
                    "test_indices": f.test_idx.tolist(),
                }
                for i, f in enumerate(scientific_folds, 1)
            ],
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    logger.info("M2 scientific data prepared: %d rows, %d folds", len(frame), len(scientific_folds))
    return ScientificData(fold_ids, frame, groups, quality_audit, quality_cfg, quality_mask, scientific_folds, threshold, x, y, y_full)
