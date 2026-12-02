from __future__ import annotations

from pathlib import Path
import json

import numpy as np
import pandas as pd
from lithiumscope.core.scientific.evaluation.candidate_evidence import eligible_rows

from lithiumscope.model_1.evaluation.plots import (
    save_correlation_heatmap,
    save_missingness,
    save_pipeline_rows,
    save_real_vs_predicted,
    save_residuals,
    save_target_distribution,
)


def save_dataset_artifacts(prepared, run_context) -> dict[str, Path | None]:
    audit = prepared.audit.to_frame()
    audit_path = run_context.tables / "pipeline_steps.csv"
    audit.to_csv(audit_path, index=False)
    pd.DataFrame(prepared.audit.source_records).to_csv(run_context.tables/"stage_sources.csv",index=False)
    pd.DataFrame(prepared.audit.column_records).to_csv(run_context.tables/"stage_column_missingness.csv",index=False)
    prepared.audit.exclusions_frame().to_csv(run_context.tables/"stage_exclusions.csv",index=False)
    if prepared.coordinate_evidence is not None:
        prepared.coordinate_evidence.to_csv(run_context.tables/"coordinate_alias_audit.csv",index=False)

    describe_path = run_context.tables / "dataset_describe.csv"
    prepared.frame.describe(include="all").transpose().reset_index(names="variable").to_csv(describe_path, index=False)

    target_path = save_target_distribution(prepared.y, run_context.figures / "target_distribution.png")
    missing_path = save_missingness(prepared.raw_frame, run_context.figures / "missing_values.png")
    pipeline_path = save_pipeline_rows(audit, run_context.figures / "pipeline_sample_counts.png")
    heatmap_path = save_correlation_heatmap(
        prepared.frame,
        prepared.target,
        run_context.figures / "correlation_heatmap.png",
    )

    correlations = prepared.frame.select_dtypes(include=[np.number]).corr(numeric_only=True)
    correlation_path = run_context.tables / "numeric_correlations.csv"
    correlations.to_csv(correlation_path, index_label="variable")

    return {
        "audit": audit_path,
        "describe": describe_path,
        "target_distribution": target_path,
        "missing_values": missing_path,
        "pipeline_rows": pipeline_path,
        "correlation_heatmap": heatmap_path,
        "correlations": correlation_path,
    }


def save_algorithm_tables(prepared, cv_result, run_context) -> dict[str, Path]:
    artifact_key = (
        cv_result.variant_id
        or cv_result.algorithm
    )
    fold_path = run_context.tables / f"fold_metrics_{artifact_key}.csv"
    cv_result.fold_table.to_csv(fold_path, index=False)

    from lithiumscope.model_1.evaluation.oof_evidence import regression_oof_table
    splits = cv_result.outer_splits if cv_result.outer_splits is not None else prepared.outer_splits
    predictions = regression_oof_table(prepared, cv_result.predictions, splits)
    prediction_path = run_context.tables / f"oof_predictions_{artifact_key}.csv"
    predictions.to_csv(prediction_path, index=False)

    artifacts={"folds": fold_path, "predictions": prediction_path}
    from lithiumscope.model_1.diagnostics.high_lithium import save_high_lithium_diagnostics, high_lithium_diagnostics
    if getattr(run_context, "tracker", None) is not None and run_context.tracker.payload.get("summary", {}).get("compact_tables"):
        confusion, strata = high_lithium_diagnostics(predictions)
        for name, frame in (("high_lithium_confusion", confusion), ("high_lithium_residuals", strata),
                            ("robustness", cv_result.robustness_table)):
            if frame is not None and not frame.empty:
                artifacts[name] = _upsert_table(run_context.tables / f"{name}.csv", _identified(frame, artifact_key, cv_result), artifact_key)
        if cv_result.preprocessing_records:
            from lithiumscope.results.atomic_exports import write_json
            path = run_context.tables / "preprocessing.json"
            records = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
            records[artifact_key] = cv_result.preprocessing_records
            artifacts["preprocessing"] = write_json(path, records)
        return artifacts
    confusion_path=run_context.tables/f"high_lithium_confusion_{artifact_key}.csv"
    strata_path=run_context.tables/f"high_lithium_residuals_{artifact_key}.csv"
    save_high_lithium_diagnostics(predictions,confusion_path,strata_path)
    artifacts.update(high_lithium_confusion=confusion_path,high_lithium_residuals=strata_path)
    if cv_result.robustness_table is not None and not cv_result.robustness_table.empty:
        stress_path=run_context.tables / f"robustness_{artifact_key}.csv"
        cv_result.robustness_table.to_csv(stress_path,index=False)
        artifacts["robustness"]=stress_path
    if cv_result.preprocessing_records:
        preprocess_path=run_context.tables / f"preprocessing_{artifact_key}.json"
        preprocess_path.write_text(json.dumps(cv_result.preprocessing_records,indent=2,allow_nan=False),encoding='utf-8')
        artifacts['preprocessing']=preprocess_path
    return artifacts


def save_algorithm_figures(prepared, cv_result, run_context) -> dict[str, Path]:
    directory = run_context.figures / (cv_result.variant_id or cv_result.algorithm)
    directory.mkdir(parents=True, exist_ok=True)
    real_vs_pred = save_real_vs_predicted(
        prepared.y,
        cv_result.predictions,
        directory / "real_vs_predicted.png",
        title=f"{cv_result.label} — Real vs. predicho",
    )
    residuals = save_residuals(
        prepared.y,
        cv_result.predictions,
        directory / "residuals.png",
        title=f"{cv_result.label} — Residuos",
    )
    return {
        "real_vs_predicted": real_vs_pred,
        "residuals": residuals,
    }

def save_algorithm_artifacts(prepared, cv_result, run_context) -> dict[str, Path]:
    return {**save_algorithm_tables(prepared, cv_result, run_context),
            **save_algorithm_figures(prepared, cv_result, run_context)}


def _identified(frame, variant_id, result):
    """Keep original table columns; add unambiguous comparison identity."""
    data = frame.copy()
    for name, value in (("variant_id", variant_id), ("base_algorithm", result.algorithm)):
        if name in data:
            if not data[name].eq(value).all():
                raise ValueError(f"Inconsistent {name} in workbook table")
        else:
            data.insert(0, name, value)
    return data


def competition_workbook_sheets(prepared, ranking: pd.DataFrame, results: dict[str, tuple], baseline) -> dict[str, pd.DataFrame]:
    from lithiumscope.model_1.evaluation.oof_evidence import regression_oof_table

    sheets = {
        "ranking": ranking,
        "pipeline": prepared.audit.to_frame(),
        "dataset_summary": prepared.frame.describe(include="all").transpose().reset_index(names="variable"),
        "correlations": prepared.frame.select_dtypes(include=[np.number]).corr(numeric_only=True).rename_axis("variable").reset_index(),
        "baseline_folds": baseline[1],
        "baseline_oof": baseline[2],
    }
    eligible = set(ranking.loc[eligible_rows(ranking), "algorithm"].astype(str))
    tables = {"folds": [], "predictions": [], "robustness": [], "final_parameters": []}
    for variant_id, (result, algorithm_prepared) in results.items():
        if variant_id not in eligible:
            continue
        tables["folds"].append(_identified(result.fold_table, variant_id, result))
        if result.robustness_table is not None and not result.robustness_table.empty:
            tables["robustness"].append(_identified(result.robustness_table, variant_id, result))
        predictions = regression_oof_table(algorithm_prepared, result.predictions, result.outer_splits)
        tables["predictions"].append(_identified(predictions, variant_id, result))
        # A report view only: keep exact parameter/checkpoint records in the original artifacts.
        params = pd.DataFrame([{"parameter": name, "value_json": json.dumps(value, default=str)}
                               for name, value in sorted(result.final_params.items())],
                              columns=["parameter", "value_json"])
        tables["final_parameters"].append(_identified(params, variant_id, result))
    for name, frames in tables.items():
        if frames:
            sheets[name] = pd.concat(frames, ignore_index=True, sort=False)
    return sheets


def _upsert_table(path, frame, variant):
    """Consolidate homogeneous diagnostics; replace only this variant on resume."""
    from lithiumscope.results.atomic_exports import write_table
    if path.exists():
        old = pd.read_csv(path, float_precision="round_trip")
        if "variant_id" not in old:
            raise ValueError("Consolidated table lacks variant identity")
        frame = pd.concat([old.loc[old.variant_id.ne(variant)], frame], ignore_index=True, sort=False)
    return write_table(path, frame)


def competition_workbook_sources(context):
    """Do not repeat tables already represented in the consolidated workbook."""
    covered = {"competition_ranking.csv", "pipeline_steps.csv", "dataset_describe.csv",
               "numeric_correlations.csv", "baseline_fold_metrics.csv", "baseline_oof_predictions.csv",
               "robustness.csv"}
    return [p for p in sorted(context.tables.glob("*.csv"))
            if p.name not in covered and not p.name.startswith(("fold_metrics_", "oof_predictions_", "robustness_"))] + list(
                sorted((context.root / "scientific_diagnostics").glob("*.csv")))


def record_weight_comparison(prepared, config, context, results, ranking_rows):
    """Report the verified control and both experimental arms without repeating A."""
    import numpy as np
    import pandas as pd
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader
    from lithiumscope.results.atomic_exports import write_table

    ref = config["candidate_refinement"]
    folder = PROJECT_ROOT / "results/model_1/runs" / ref["source_run"] / "tables"
    reader = Reader(PROJECT_ROOT)
    old = reader.csv(folder / "oof_predictions_xgboost__identity.csv",
                     ref["evidence"]["oof_predictions_xgboost__identity.csv"]).sort_values("row_position")
    truth = prepared.y.to_numpy(float)
    tail = truth > 40
    rows = []
    evidence = {item["algorithm"]: item for item in ranking_rows}

    def row(variant, metrics, prediction, state):
        residual = np.asarray(prediction, float) - truth
        return {"variant_id": variant, "state": state,
                "eligible_for_comparison": state in {"reused", "completed"},
                **{f"{k}_mean": float(metrics[k]) for k in ("rmse", "mae", "r2")},
                "tail_rmse": float(np.sqrt(np.mean(residual[tail]**2))),
                "tail_bias": float(np.mean(residual[tail])),
                "body_rmse": float(np.sqrt(np.mean(residual[~tail]**2))),
                "improves_control_rmse": bool(metrics["rmse"] < ref["control_metrics"]["rmse"]),
                "academic_target_met": bool(metrics["rmse"] <= config["reduced_training"]["academic_rmse_target"]
                    and metrics["r2"] >= config["reduced_training"]["academic_r2_target"])}

    rows.append(row("control_refined", ref["control_metrics"], old.Li_icpms_predicted, "reused"))
    for variant in ref["tail_refinement"]["strategies"]:
        if variant in results:
            result, _ = results[variant]
            state = "completed" if evidence.get(variant, {}).get("eligible_for_selection") is True else "evidence_failed"
            rows.append(row(variant, result.fold_table[["rmse", "mae", "r2"]].mean(), result.predictions, state))
        else:
            rows.append({"variant_id": variant, "state": "failed", "eligible_for_comparison": False})
    table = pd.DataFrame(rows)
    write_table(context.tables / "weighting_comparison.csv", table)
    print("\nComparación contra el XGBoost refinado (control reutilizado):")
    print(table.to_string(index=False))
    context.tracker.attach_summary(weighting_comparison=table.replace({np.nan: None}).to_dict("records"),
                                   weighting_control_run=ref["source_run"])
