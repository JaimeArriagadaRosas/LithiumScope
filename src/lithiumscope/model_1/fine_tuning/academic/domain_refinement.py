"""Fixed reference-domain population and inherited folds; no optimization of cutoffs."""
from __future__ import annotations

from dataclasses import replace
from copy import deepcopy

import numpy as np

from lithiumscope.core.scientific.evaluation.scientific_checks import assert_partition_coverage
from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics

DOMAIN = (6.0, 43.0)
VARIANT = "xgboost__academic_domain"
PRIOR_VARIANT = "xgboost__rmse_identity"


def validate_domain_policy(value):
    keys = {"domain_ppm", "reference_rows", "trials_per_fold", "previous_run",
            "previous_signature", "run_sha256", "spatial_sha256"}
    if not isinstance(value, dict) or set(value) != keys:
        raise ValueError("Invalid academic domain policy")
    if value["domain_ppm"] != list(DOMAIN) or value["reference_rows"] != 681 or value["trials_per_fold"] != 16:
        raise ValueError("Unreviewed academic domain or training budget")
    if type(value["reference_rows"]) is not int or type(value["trials_per_fold"]) is not int:
        raise ValueError("Invalid academic domain budget types")
    name = value["previous_run"]
    if not isinstance(name, str) or not name.startswith("training_") or not name.replace("_", "").isalnum():
        raise ValueError("Invalid prior RMSE run")
    for key in ("previous_signature", "run_sha256", "spatial_sha256"):
        digest = value[key]
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("Invalid prior domain evidence hash")
    return value


def fold_ids(splits, n):
    assert_partition_coverage(splits, n)
    ids = np.zeros(n, dtype=int)
    for fold, (_, test) in enumerate(splits, 1):
        ids[test] = fold
    return ids


def restricted_splits(splits, keep):
    """Intersect each original TRAIN and TEST with the domain, then remap positions."""
    keep = np.asarray(keep, dtype=bool)
    assert_partition_coverage(splits, len(keep))
    mapping = np.full(len(keep), -1, dtype=int)
    mapping[keep] = np.arange(keep.sum())
    restricted = [(mapping[train[keep[train]]], mapping[test[keep[test]]]) for train, test in splits]
    assert_partition_coverage(restricted, int(keep.sum()))
    return restricted


def restrict_population(prepared, policy):
    from lithiumscope.model_1.validation.spatial import spatial_coordinate_diagnostics
    from lithiumscope.datasets.validation.spatial.coordinates import coordinate_summary

    validate_domain_policy(policy)
    low, high = policy["domain_ppm"]
    keep = prepared.y.between(low, high, inclusive="both").to_numpy()
    if int(keep.sum()) < policy["reference_rows"] or int(keep.sum()) == len(keep):
        raise ValueError("Restricted population insufficient or unchanged")
    if prepared.groups is None or prepared.outer_splits is None or len(prepared.outer_splits) != 5:
        raise ValueError("Academic domain requires reviewed outer folds and spatial metadata")
    splits = restricted_splits(prepared.outer_splits, keep)
    index = prepared.y.index[keep]
    frame = prepared.frame.loc[index].copy()
    y = prepared.y.loc[index].copy()
    if any(len(y.iloc[test]) < 2 or y.iloc[test].nunique() < 2 or len(train) < 5
           for train, test in splits):
        raise ValueError("Restricted folds cannot support regression")
    audit = deepcopy(prepared.audit)
    excluded = [{"row_index": str(i), "column": prepared.target, "original": str(prepared.y.loc[i]),
                 "reason": "outside_fixed_academic_reference_domain"} for i in prepared.y.index[~keep]]
    audit.capture("10_academic_reference_domain", frame, "Fixed inclusive 6–43 ppm; inherited outer folds",
                  exclusion_reasons=excluded)
    coordinate = spatial_coordinate_diagnostics(frame)
    evidence = prepared.coordinate_evidence
    if evidence is not None:
        evidence = evidence.copy()
        evidence["retained_after_qc"] = evidence.index.isin(index)
        coordinate.update(coordinate_summary(evidence.loc[index]))
    print(f"[OK] Dominio académico fijo {low:g}–{high:g} ppm: {len(y)} de {len(keep)} muestras; "
          f"{len(keep)-len(y)} fuera del dominio. Particiones externas heredadas.")
    return replace(prepared, frame=frame, x=prepared.x.loc[index].copy(), y=y,
                   groups=prepared.groups.loc[index].copy(), outer_splits=splits,
                   audit=audit, coordinate_report=coordinate, coordinate_evidence=evidence,
                   target_domain=(float(low), float(high)))


def aligned_oof(reader, ref, label):
    item = ref["domain_sources"][label]
    table = reader.csv(reader.root / item["oof_path"], item["oof_sha256"]).sort_values("row_position")
    if (not table.row_index.astype(str).is_unique or not np.array_equal(table.row_position, np.arange(len(table)))
            or not np.isfinite(table.Li_icpms_predicted).all()):
        raise ValueError("Domain OOF identity differs")
    return table


def verify_domain_population(prepared, ref):
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader

    reader = Reader(PROJECT_ROOT)
    for name, digest in ref["inputs"].items():
        reader.checked(reader.root / name, digest)
    table = aligned_oof(reader, ref, "control_refined")
    low, high = ref["domain_refinement"]["domain_ppm"]
    expected = table.loc[table.Li_icpms_real.between(low, high, inclusive="both")]
    if (tuple(prepared.target_domain) != (low, high) or len(prepared.x.columns) != 33
            or not np.array_equal(expected.row_index.astype(str), prepared.y.index.astype(str))
            or not np.array_equal(expected.spatial_group.astype(str), prepared.groups.astype(str))
            or not np.allclose(expected.Li_icpms_real, prepared.y, rtol=0, atol=1e-8)
            or not np.array_equal(expected.outer_fold, fold_ids(prepared.outer_splits, len(prepared.y)))):
        raise ValueError("Restricted cohort or inherited fold membership differs")
    reader.verify()


def _check_metrics(table, expected):
    folds = [regression_metrics(part.Li_icpms_real, part.Li_icpms_predicted).to_dict()
             for _, part in table.groupby("outer_fold")]
    if len(folds) != 5 or any(not np.isclose(np.mean([f[k] for f in folds]), expected[k], rtol=0, atol=1e-8)
                              for k in ("rmse", "mae", "r2")):
        raise ValueError("Prior OOF metrics differ from reviewed manifest")


def load_domain_refinement(control):
    """Seal completed negative RMSE study and its best spatial candidate; reuse control centers."""
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.core.reproducibility.hashing import file_sha256
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader

    policy = validate_domain_policy(control["domain_refinement"])
    reader = Reader(PROJECT_ROOT)
    folder = reader.root / "results/model_1/runs" / policy["previous_run"]
    record = reader.json(folder / "run.json", policy["run_sha256"])
    summary = record["summary"]
    if (record["run_id"] != policy["previous_run"] or record["state"] != "completed"
            or record["model_group"] != "model_1" or record.get("active_process") is not None
            or summary["training_signature"] != policy["previous_signature"]
            or summary["dataset_sha256"] != control["source_sha256"]
            or summary["refinement_source"] != control["source_run"]
            or summary["rmse_control_run"] != control["source_run"]
            or summary["rmse_preferred_variant"] != "control_refined"
            or summary["rmse_comparison_complete"] is not True or summary["failed_algorithms"]
            or summary["release_gate_pass"] is not False or summary["winner"] != PRIOR_VARIANT):
        raise ValueError("Reviewed RMSE experiment identity differs")
    rows = {row["variant_id"]: row for row in summary["rmse_comparison"]}
    if (set(rows) != {"control_refined", *control["rmse_refinement"]["strategies"]}
            or not all(row["eligible_for_comparison"] is True for row in rows.values())
            or any(row["academic_target_met"] for row in rows.values())
            or any(rows[v]["rmse_mean"] < control["control_metrics"]["rmse"] for v in rows if v != "control_refined")):
        raise ValueError("Reviewed RMSE comparison differs")
    spatial = reader.json(folder / "manifests/reduced_spatial_comparison.json", policy["spatial_sha256"])
    if spatial["independent_holdout"] is not False or spatial["paired_release_available"] is not True:
        raise ValueError("Reviewed spatial comparison unavailable")
    old_folder = reader.root / "results/model_1/runs" / control["source_run"] / "tables"
    old_name = "oof_predictions_xgboost__identity.csv"
    old = reader.csv(old_folder / old_name, control["evidence"][old_name]).sort_values("row_position")
    new_path = folder / "tables" / f"oof_predictions_{PRIOR_VARIANT}.csv"
    new = reader.csv(new_path).sort_values("row_position")
    if (len(old) != 3263 or len(new) != len(old) or
            any(not np.array_equal(old[c].astype(str), new[c].astype(str))
                for c in ("row_index", "row_position", "outer_fold", "spatial_group"))
            or not np.allclose(old.Li_icpms_real, new.Li_icpms_real, rtol=0, atol=1e-8)):
        raise ValueError("Prior RMSE run OOF differs from reviewed cohort")
    _check_metrics(old, control["control_metrics"])
    _check_metrics(new, {k: rows[PRIOR_VARIANT][k+"_mean"] for k in ("rmse", "mae", "r2")})
    sources = {}
    for label, oof, spatial_path, expected_spatial in (
        ("control_refined", old_folder / old_name, old_folder / "reduced_spatial_oof.csv", None),
        ("prior_rmse_identity", new_path, folder / "tables/reduced_spatial_oof.csv", spatial)):
        digest = control["evidence"]["reduced_spatial_oof.csv"] if label == "control_refined" else None
        sp = reader.csv(spatial_path, digest)
        if (not np.array_equal(sp.row_index.astype(str), old.row_index.astype(str))
                or not np.allclose(sp.truth, old.Li_icpms_real, rtol=0, atol=1e-8)
                or not np.isfinite(sp.prediction).all() or not np.isfinite(sp.release_prediction).all()):
            raise ValueError("Prior spatial rows differ")
        if expected_spatial:
            for col, key in (("prediction", "candidate"), ("release_prediction", "release")):
                actual = regression_metrics(sp.truth, sp[col]).to_dict()
                if any(not np.isclose(actual[k], expected_spatial[key][k], rtol=0, atol=1e-8)
                       for k in ("rmse", "mae", "r2")):
                    raise ValueError("Prior spatial metrics differ")
        sources[label] = {"oof_path": oof.relative_to(reader.root).as_posix(),
                          "oof_sha256": file_sha256(reader.checked(oof)),
                          "spatial_path": spatial_path.relative_to(reader.root).as_posix(),
                          "spatial_sha256": file_sha256(reader.checked(spatial_path))}
    for name in ("fine_tuning/academic/domain_refinement.py", "fine_tuning/academic/domain_comparison.py",
                 "validation/training_preflight.py", "training/execution/reduced_protocol.py"):
        reader.checked(reader.root / "src/lithiumscope/model_1" / name)
    reader.verify()
    return {**control, "families": {"xgboost": policy["trials_per_fold"]},
            "inputs": {**control["inputs"], **reader.hashes}, "domain_sources": sources}
