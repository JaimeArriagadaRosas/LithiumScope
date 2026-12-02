"""Read sealed phase-5 parameters; never resume or reuse the full-cohort study."""
from __future__ import annotations

import numpy as np

from lithiumscope.core.execution.checkpoints import read_checkpoint_evidence
from lithiumscope.model_1.fine_tuning.configuration.contracts import SOURCE_RUN, FAMILIES, POLICY, DIAGNOSIS
from lithiumscope.model_1.fine_tuning.reference_inputs.reference import load_competition
from lithiumscope.model_1.fine_tuning.storage_layout import BASE, artifact, require_migrated


def recover_fold_centers(reader, run_id, tables, families=FAMILIES):
    centers = {}
    run = reader.root / "results/model_1/runs" / run_id / "checkpoints"
    for family in families:
        variant = family + "__identity"
        folder = run / variant
        marker = read_checkpoint_evidence(reader.checked(folder / "checkpoint_identity.json"))
        identity = marker.get("identity")
        if (marker.get("algorithm") != variant or not isinstance(identity, str)
                or len(identity) != 64 or any(c not in "0123456789abcdef" for c in identity)):
            raise ValueError("Checkpoint identity differs")
        centers[family] = {}
        for fold in range(1, POLICY.outer_folds + 1):
            payload = read_checkpoint_evidence(reader.checked(folder / f"fold_{fold:02d}.json"))
            part = tables[variant].loc[lambda x: x.outer_fold.eq(fold)].set_index("row_position")
            indices = payload["test_indices"]
            if (payload.get("_evaluation_identity") != identity or payload.get("fold") != fold
                    or len(indices) != len(part) or len(set(indices)) != len(indices)
                    or set(indices) != set(part.index)
                    or not np.allclose(payload["predictions"], part.loc[indices, "Li_icpms_predicted"],
                                       rtol=0, atol=1e-8)):
                raise ValueError("Checkpoint does not match verified OOF")
            params = payload.get("params")
            if not isinstance(params, dict) or not params.get("treatment_policy"):
                raise ValueError("Missing TRAIN-only phase-5 parameters")
            centers[family][str(fold)] = params
    reader.verify()
    return centers


def inspect_parameters(root):
    reader, record, _, _, _, tables = load_competition(root, SOURCE_RUN)
    folder = artifact(reader.root / BASE, "diagnosis", DIAGNOSIS)
    diagnosis = reader.json(folder / "manifest.json")
    if (diagnosis.get("state") != "complete" or diagnosis.get("source_run") != SOURCE_RUN
            or diagnosis.get("source_commit") != record["runtime"]["git_commit"]
            or diagnosis.get("fits") != 0 or diagnosis.get("partition_changed") is not False
            or diagnosis.get("promotion") is not False
            or diagnosis.get("inputs") != {k: v for k, v in reader.hashes.items()
                                            if k != (folder / "manifest.json").relative_to(reader.root).as_posix()}):
        raise ValueError("Reviewed diagnosis does not match the source evidence")
    expected = {"diagnosis_report.xlsx", "feature_shift.csv", "fold_metrics.csv", "fold_support.csv",
                "group_errors.csv", "paired_predictions.csv", "ranking.csv", "source_errors.csv",
                "summary.csv", "tail_errors.csv", "worst_rows.csv"}
    if set(diagnosis["outputs"]) != expected:
        raise ValueError("Incomplete or unexpected diagnostic outputs")
    for name, digest in diagnosis["outputs"].items():
        reader.checked(folder / name, digest)
    centers = recover_fold_centers(reader, SOURCE_RUN, tables)
    return {"state": "complete", "scope": "same_outer_fold_train_only",
            "source_run": SOURCE_RUN, "policy": POLICY.contract(),
            "centers": centers, "inputs": reader.hashes,
            "fits": 0, "full_cohort_params_reused": False}


if __name__ == "__main__":
    from datetime import datetime, timezone
    from uuid import uuid4
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.results.atomic_exports import write_json

    report = inspect_parameters(PROJECT_ROOT)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    from lithiumscope.model_1.fine_tuning.storage_layout import _safe_directory
    require_migrated(PROJECT_ROOT / BASE)
    destination = artifact(PROJECT_ROOT / BASE, "parameters", f"parameters_{stamp}_{uuid4().hex[:8]}")
    _safe_directory(destination.parent, PROJECT_ROOT.resolve())
    destination.mkdir(parents=True, exist_ok=False)
    print(f"Parámetros verificados: {write_json(destination / 'parameter_recovery.json', report)}")


def load_candidate_refinement(dataset_path):
    """Bind the exact reviewed closing-cycle run and TRAIN-only parameter centers."""
    from lithiumscope.core.configuration.loading import load_config
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.core.reproducibility.hashing import file_sha256
    from lithiumscope.model_1.fine_tuning.configuration.policy import validate_candidate_policy
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader
    policy = validate_candidate_policy(load_config("model_1_fine_tuning")["candidate"])
    if "tail_refinement" in policy:
        control = load_tail_refinement(dataset_path, policy)
        if "rmse_refinement" in policy:
            from lithiumscope.model_1.fine_tuning.academic.rmse_refinement import load_rmse_refinement
            control = load_rmse_refinement(control)
            if "domain_refinement" in policy:
                from lithiumscope.model_1.fine_tuning.academic.domain_refinement import load_domain_refinement
                return load_domain_refinement(control)
            return control
        return control
    reader = Reader(PROJECT_ROOT)
    run_id = policy["source_run"]
    folder = reader.root / "results/model_1/runs" / run_id
    record = reader.json(folder / "run.json")
    summary = record["summary"]
    if (record["run_id"] != run_id or record["state"] != "completed"
            or record["model_group"] != "model_1" or summary["training_signature"] != policy["source_signature"]
            or summary["dataset_sha256"] != policy["source_sha256"]
            or file_sha256(dataset_path) != policy["source_sha256"]
            or summary["winner"] != "xgboost__identity"):
        raise ValueError("Candidate source run or dataset differs")
    report = reader.json(folder / "manifests/reduced_training.json")
    if (report != summary["reduced_training"] or report["selected_treatment"] != "trim_only"
            or report["selected_target"] is not None or report["identity"]["rows"] != 3263
            or report["identity"]["training_signature"] != policy["source_signature"]):
        raise ValueError("Reviewed trim-only treatment differs")
    if report["table_sha256"] != policy["evidence"]["reduced_treatment_screen.csv"]:
        raise ValueError("Reviewed treatment table hash differs")
    for name, digest in policy["evidence"].items():
        reader.checked(folder / "tables" / name, digest)
    tables = {family + "__identity": reader.csv(folder / "tables" / f"oof_predictions_{family}__identity.csv")
              for family in policy["families"]}
    artifact = reader.root / "models/model_1/trained" / run_id
    integrity = reader.json(artifact / "artifact_integrity.json")["files"]
    if not {"model.joblib", "metadata.json", "final_fit_contract.json"} <= set(integrity):
        raise ValueError("Source candidate artifact incomplete")
    for name, digest in integrity.items():
        if "/" in name or chr(92) in name or name in {".", ".."}:
            raise ValueError("Invalid source candidate artifact name")
        reader.checked(artifact / name, digest)
    centers = recover_fold_centers(reader, run_id, tables, families=tuple(policy["families"]))
    for family in policy["families"]:
        directory = folder / "checkpoints" / (family + "__identity")
        marker = read_checkpoint_evidence(reader.checked(directory / "checkpoint_identity.json"))
        final = read_checkpoint_evidence(reader.checked(directory / "algorithm.json"))
        if final["_evaluation_identity"] != marker["identity"] or final["algorithm"] != family:
            raise ValueError("Final candidate parameters not bound to source")
        centers[family]["final"] = final["final_params"]
        if any(params.get("treatment_policy") != "nonnegative" for params in centers[family].values()):
            raise ValueError("Source treatment differs")
    for path in ("search_space.py", "parameter_recovery.py"):
        reader.checked(reader.root / "src/lithiumscope/model_1/fine_tuning" / path)
    reader.verify()
    return {**policy, "centers": centers, "inputs": reader.hashes, "source_treatment": report,
            "independent_holdout": False}


def verify_candidate_population(prepared, config):
    """A rerun may fit only the exact same observation and fold assignment."""
    import pandas as pd
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader
    ref = config["candidate_refinement"]
    reader = Reader(PROJECT_ROOT)
    for name, digest in ref["inputs"].items():
        reader.checked(reader.root / name, digest)
    folder = reader.root / "results/model_1/runs" / ref["source_run"] / "tables"
    manifest = reader.csv(folder / "outer_fold_manifest.csv")
    actual = np.full(len(prepared.y), -1)
    for fold, (_, test) in enumerate(prepared.outer_splits, 1):
        actual[test] = fold
    if (len(prepared.y) != 3263 or prepared.x.shape[1] != 33
            or not np.array_equal(manifest.row_position, np.arange(len(actual)))
            or not np.array_equal(manifest.row_index.astype(str), prepared.y.index.astype(str))
            or not np.array_equal(manifest.outer_fold, actual)
            or not np.array_equal(manifest.spatial_group.astype(str), prepared.groups.astype(str))):
        raise ValueError("Candidate cohort or outer partition differs")
    for family in ref["families"]:
        table = reader.csv(folder / f"oof_predictions_{family}__identity.csv").sort_values("row_position")
        if (not np.array_equal(table.row_index.astype(str), prepared.y.index.astype(str))
                or not np.array_equal(table.outer_fold, actual)
                or not np.allclose(table.Li_icpms_real, prepared.y, atol=1e-8, rtol=0)):
            raise ValueError("Source OOF identity differs")
    reader.verify()


def load_tail_refinement(dataset_path, policy):
    """Bind the exact completed refined control and its sealed per-fold parameters."""
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.core.reproducibility.hashing import file_sha256
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader
    from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics

    tail = policy["tail_refinement"]
    reader = Reader(PROJECT_ROOT)
    run_id = tail["source_run"]
    folder = reader.root / "results/model_1/runs" / run_id
    record = reader.json(folder / "run.json", tail["run_sha256"])
    summary = record["summary"]
    if (record["state"] != "completed" or record["run_id"] != run_id
            or record["model_group"] != "model_1" or record.get("active_process") is not None
            or summary["training_signature"] != tail["source_signature"]
            or summary["refinement_source"] != policy["source_run"]
            or summary["winner"] != "xgboost__identity"
            or summary["dataset_sha256"] != policy["source_sha256"]
            or file_sha256(dataset_path) != policy["source_sha256"]):
        raise ValueError("Reviewed refined control identity differs")
    report = reader.json(folder / "manifests/reduced_training.json")
    if (report != summary["reduced_training"] or report["selected_treatment"] != "trim_only"
            or report["selected_target"] is not None or report["identity"]["rows"] != 3263
            or report["identity"]["training_signature"] != tail["source_signature"]
            or report["reused_from"] != policy["source_run"] or report["fits_this_run"] != 0
            or report["table_sha256"] != policy["evidence"]["reduced_treatment_screen.csv"]):
        raise ValueError("Refined control treatment differs")
    screen = reader.root / "results/model_1/runs" / policy["source_run"] / "tables/reduced_treatment_screen.csv"
    reader.checked(screen, report["table_sha256"])
    tables = folder / "tables"
    comparison = reader.csv(tables / "refinement_comparison.csv", tail["comparison_sha256"])
    reader.checked(tables / "refinement_concentration_comparison.csv", tail["concentration_sha256"])
    spatial_report = reader.json(folder / "manifests/reduced_spatial_comparison.json", tail["spatial_sha256"])
    evidence = {}
    for name in ("competition_ranking.csv", "outer_fold_manifest.csv", "oof_predictions_xgboost__identity.csv",
                 "reduced_spatial_oof.csv"):
        path = reader.checked(tables / name)
        evidence[name] = file_sha256(path)
    ranking = reader.csv(tables / "competition_ranking.csv", evidence["competition_ranking.csv"])
    row = ranking.loc[ranking.algorithm.eq("xgboost__identity")].iloc[0]
    oof = reader.csv(tables / "oof_predictions_xgboost__identity.csv", evidence["oof_predictions_xgboost__identity.csv"])
    centers = recover_fold_centers(reader, run_id, {"xgboost__identity": oof}, families=("xgboost",))
    fold_metrics = [regression_metrics(part.Li_icpms_real, part.Li_icpms_predicted).to_dict()
                    for _, part in oof.groupby("outer_fold")]
    expected = comparison.set_index("metric").after_mean
    for metric in ("rmse", "mae", "r2"):
        if (not np.isclose(row[f"{metric}_mean"], expected[metric], rtol=0, atol=1e-8)
                or not np.isclose(np.mean([m[metric] for m in fold_metrics]), expected[metric], rtol=0, atol=1e-8)):
            raise ValueError("Refined control metrics differ from reviewed OOF")
    spatial = reader.csv(tables / "reduced_spatial_oof.csv", evidence["reduced_spatial_oof.csv"])
    ordered = oof.sort_values("row_position")
    if (not np.array_equal(spatial.row_index.astype(str), ordered.row_index.astype(str))
            or not np.allclose(spatial.truth, ordered.Li_icpms_real, rtol=0, atol=1e-8)):
        raise ValueError("Refined spatial cohort differs")
    for column, key in (("prediction", "candidate"), ("release_prediction", "release")):
        actual = regression_metrics(spatial.truth, spatial[column]).to_dict()
        if any(not np.isclose(actual[k], spatial_report[key][k], rtol=0, atol=1e-8) for k in ("rmse", "mae", "r2")):
            raise ValueError("Refined spatial metrics differ")
    directory = folder / "checkpoints/xgboost__identity"
    marker = read_checkpoint_evidence(reader.checked(directory / "checkpoint_identity.json"))
    final = read_checkpoint_evidence(reader.checked(directory / "algorithm.json"))
    if final["_evaluation_identity"] != marker["identity"] or final["algorithm"] != "xgboost":
        raise ValueError("Refined final parameters differ")
    centers["xgboost"]["final"] = final["final_params"]
    required = {"n_estimators", "learning_rate", "max_depth", "subsample", "colsample_bytree",
                "min_child_weight", "gamma", "reg_alpha", "reg_lambda", "treatment_policy"}
    if any(set(p) != required or p["treatment_policy"] != "nonnegative" for p in centers["xgboost"].values()):
        raise ValueError("Refined control hyperparameters differ")
    artifact = reader.root / "models/model_1/trained" / run_id
    integrity = reader.json(artifact / "artifact_integrity.json")["files"]
    if not {"model.joblib", "metadata.json", "final_fit_contract.json"} <= set(integrity):
        raise ValueError("Refined control bundle incomplete")
    for name, digest in integrity.items():
        if "/" in name or chr(92) in name or name in {".", ".."}:
            raise ValueError("Invalid artifact name")
        reader.checked(artifact / name, digest)
    for name in ("search_space.py", "parameter_recovery.py"):
        reader.checked(reader.root / "src/lithiumscope/model_1/fine_tuning" / name)
    reader.verify()
    return {**policy, "source_run": run_id, "source_signature": tail["source_signature"],
            "screen_source_run": policy["source_run"], "families": {"xgboost": 3},
            "evidence": evidence, "centers": centers, "inputs": reader.hashes, "source_treatment": report,
            "control_metrics": {k: float(expected[k]) for k in ("rmse", "mae", "r2")},
            "independent_holdout": False}
