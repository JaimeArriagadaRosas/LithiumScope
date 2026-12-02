"""Descriptive control OOF diagnostics and comparison; never used to fit weights or select features."""
from __future__ import annotations

import numpy as np
import pandas as pd

from lithiumscope.results.atomic_exports import write_table


def control_oof(prepared, ref):
    from lithiumscope.core.paths import PROJECT_ROOT
    from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader

    reader = Reader(PROJECT_ROOT)
    folder = reader.root / "results/model_1/runs" / ref["source_run"] / "tables"
    name = "oof_predictions_xgboost__identity.csv"
    table = reader.csv(folder / name, ref["evidence"][name]).sort_values("row_position")
    if (not np.array_equal(table.row_index.astype(str), prepared.y.index.astype(str))
            or not np.allclose(table.Li_icpms_real, prepared.y, rtol=0, atol=1e-8)
            or not np.isfinite(table.Li_icpms_predicted).all()):
        raise ValueError("RMSE control OOF population differs")
    return table


def residual_tables(x, truth, prediction, groups, sources, folds):
    """Summarize existing OOF errors; these descriptive statistics are not independent."""
    truth, prediction = np.asarray(truth, float), np.asarray(prediction, float)
    residual = prediction - truth
    if len(x) != len(truth) or truth.shape != prediction.shape or not np.isfinite(residual).all():
        raise ValueError("Invalid residual inputs")
    data = pd.DataFrame({"truth": truth, "prediction": prediction, "residual": residual,
                         "squared_error": residual**2}, index=x.index)
    total = float(data.squared_error.sum())
    records = []

    def summarize(dimension, values, feature=None):
        labels = pd.Series(np.asarray(values), index=x.index).astype("string").fillna("missing")
        for label, part in data.groupby(labels, sort=True):
            records.append({"dimension": dimension, "feature": feature, "level": str(label),
                            "n": len(part), "rmse": float(np.sqrt(part.squared_error.mean())),
                            "mae": float(part.residual.abs().mean()), "bias": float(part.residual.mean()),
                            "sse": float(part.squared_error.sum()),
                            "sse_share": float(part.squared_error.sum() / total) if total else 0.0})

    summarize("source", sources)
    summarize("spatial_group", groups)
    summarize("outer_fold", folds)
    summarize("concentration_ppm", pd.cut(truth, [-np.inf, 10, 20, 40, 60, 80, 100, np.inf]))
    feature_records = []
    for name in x.columns:
        column = x[name]
        summarize("feature_presence", np.where(column.notna(), "present", "missing"), name)
        if pd.api.types.is_numeric_dtype(column):
            numeric = column.replace([np.inf, -np.inf], np.nan)
            mask = numeric.notna()
            correlation = None
            if mask.sum() >= 3 and numeric[mask].nunique() > 1 and data.loc[mask, "residual"].abs().nunique() > 1:
                correlation = float(numeric[mask].rank().corr(data.loc[mask, "residual"].abs().rank()))
                summarize("feature_quartile", pd.qcut(numeric, 4, duplicates="drop"), name)
            feature_records.append({"feature": name, "present": int(mask.sum()),
                                    "missing": int((~mask).sum()), "abs_error_spearman": correlation})
        else:
            categorical = column.astype("string").fillna("missing")
            frequent = categorical.value_counts().head(10).index
            summarize("feature_category", categorical.where(categorical.isin(frequent), "other"), name)
            feature_records.append({"feature": name, "present": int(column.notna().sum()),
                                    "missing": int(column.isna().sum()), "abs_error_spearman": None})
    worst = data.assign(row_index=x.index.astype(str), source=np.asarray(sources),
                        spatial_group=np.asarray(groups), outer_fold=np.asarray(folds))
    worst = worst.sort_values("squared_error", ascending=False).head(50).reset_index(drop=True)
    return pd.DataFrame(records), pd.DataFrame(feature_records), worst


def record_control_diagnostics(prepared, config, context):
    ref = config["candidate_refinement"]
    old = control_oof(prepared, ref)
    from lithiumscope.model_1.training.preprocessing.row_selection import selection_for

    source = selection_for(prepared, config).sources.loc[prepared.y.index]
    bands, features, worst = residual_tables(prepared.x, prepared.y, old.Li_icpms_predicted,
                                             prepared.groups, source, old.outer_fold)
    for name, table in (("rmse_control_residual_groups.csv", bands),
                        ("rmse_control_feature_errors.csv", features),
                        ("rmse_control_worst_rows.csv", worst)):
        write_table(context.tables / name, table)
    context.tracker.attach_summary(rmse_control_diagnostics={
        "source_run": ref["source_run"], "rows": len(prepared.y), "features": len(prepared.x.columns),
        "scope": "descriptive_development_oof", "changes_training": False})
    print("[OK] Diagnóstico de residuos del control: fuentes, grupos, bandas, características y 50 mayores errores.")


def record_rmse_comparison(prepared, config, context, results, ranking_rows):
    ref = config["candidate_refinement"]
    old = control_oof(prepared, ref)
    truth = prepared.y.to_numpy(float)
    tail = truth > 40
    evidence = {row["algorithm"]: row for row in ranking_rows}
    targets = config["reduced_training"]
    rows = []

    def record(variant, metrics, predictions, state):
        residual = np.asarray(predictions, float) - truth
        return {"variant_id": variant, "state": state,
                "eligible_for_comparison": state in {"reused", "completed"},
                **{f"{k}_mean": float(metrics[k]) for k in ("rmse", "mae", "r2")},
                "tail_rmse": float(np.sqrt(np.mean(residual[tail]**2))),
                "tail_bias": float(np.mean(residual[tail])),
                "body_rmse": float(np.sqrt(np.mean(residual[~tail]**2))),
                "improves_control_rmse": bool(metrics["rmse"] < ref["control_metrics"]["rmse"]),
                "academic_target_met": bool(metrics["rmse"] <= targets["academic_rmse_target"]
                                            and metrics["r2"] >= targets["academic_r2_target"])}

    rows.append(record("control_refined", ref["control_metrics"], old.Li_icpms_predicted, "reused"))
    for variant in ref["rmse_refinement"]["strategies"]:
        if variant not in results:
            rows.append({"variant_id": variant, "state": "failed", "eligible_for_comparison": False})
            continue
        result, _ = results[variant]
        state = "completed" if evidence.get(variant, {}).get("eligible_for_selection") is True else "evidence_failed"
        rows.append(record(variant, result.fold_table[["rmse", "mae", "r2"]].mean(), result.predictions, state))
    complete = all(row["eligible_for_comparison"] for row in rows)
    eligible = [row for row in rows[1:] if row["eligible_for_comparison"] and row["improves_control_rmse"]
                and row["r2_mean"] >= targets["academic_r2_target"]]
    preferred = (min(eligible, key=lambda row: (row["rmse_mean"], row["mae_mean"], -row["r2_mean"]))["variant_id"]
                 if complete and eligible else "control_refined")
    table = pd.DataFrame(rows)
    write_table(context.tables / "rmse_comparison.csv", table)
    context.tracker.attach_summary(rmse_comparison=rows, rmse_control_run=ref["source_run"],
                                   rmse_comparison_complete=complete, rmse_preferred_variant=preferred,
                                   rmse_preference_is_development_only=True)
    print("\nComparación académica en ppm contra el control reutilizado:")
    print(table.to_string(index=False))
    print(f"Preferencia académica de desarrollo: {preferred}; sin promoción.")
