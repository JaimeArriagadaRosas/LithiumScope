"""Report the pre-fit domain diagnostic and paired restricted development metrics."""
from __future__ import annotations

import numpy as np
import pandas as pd

from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics
from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.model_1.fine_tuning.reference_inputs.reference import Reader
from lithiumscope.model_1.fine_tuning.academic.domain_refinement import aligned_oof, fold_ids, VARIANT, verify_domain_population
from lithiumscope.results.atomic_exports import write_table, write_json


def _matched_predictions(prepared, ref):
    reader = Reader(PROJECT_ROOT)
    ids = prepared.y.index.astype(str)
    expected_folds = fold_ids(prepared.outer_splits, len(ids))
    predictions = {}
    for label in ref["domain_sources"]:
        table = aligned_oof(reader, ref, label)
        part = table.assign(row_index=table.row_index.astype(str)).set_index("row_index").loc[ids]
        if (not np.array_equal(part.outer_fold, expected_folds)
                or not np.allclose(part.Li_icpms_real, prepared.y, rtol=0, atol=1e-8)):
            raise ValueError("Restricted historical OOF alignment differs")
        predictions[label] = part.Li_icpms_predicted.to_numpy(float)
    reader.verify()
    return predictions


def evaluate_predictions(y, splits, predictions, targets):
    """Same TEST observations; original ppm; fold means separate from global metrics."""
    records, summary = [], []
    truth = np.asarray(y, float)
    for variant, pred in predictions.items():
        pred = np.asarray(pred, float)
        overall = regression_metrics(truth, pred).to_dict()
        folds = []
        for fold, (train, test) in enumerate(splits, 1):
            metrics = regression_metrics(truth[test], pred[test]).to_dict()
            if not all(np.isfinite(metrics[k]) for k in ("rmse", "mae", "r2")):
                raise ValueError("Restricted evaluation fold metric is nonfinite")
            folds.append({"variant_id": variant, "fold": fold, "n_train_domain": len(train),
                          "n_test": len(test), **metrics})
        records.extend(folds)
        means = {k+"_mean": float(np.mean([f[k] for f in folds])) for k in ("rmse", "mae", "r2")}
        summary.append({"variant_id": variant, "n_test_total": len(truth), **means,
                        **{k+"_global": overall[k] for k in ("rmse", "mae", "r2")},
                        "academic_target_met": means["rmse_mean"] <= targets["academic_rmse_target"]
                            and means["r2_mean"] >= targets["academic_r2_target"]})
    return pd.DataFrame(records), pd.DataFrame(summary)


def _publish_tables(context, stem, folds, summary):
    write_table(context.tables / f"{stem}_folds.csv", folds)
    write_table(context.tables / f"{stem}.csv", summary)
    print(summary.to_string(index=False), flush=True)


def record_domain_diagnostic(prepared, config, context):
    """Zero fits; diagnostic subset of existing broad-domain OOF, not new validation."""
    ref = config["candidate_refinement"]
    verify_domain_population(prepared, ref)
    preds = _matched_predictions(prepared, ref)
    folds, table = evaluate_predictions(prepared.y, prepared.outer_splits, preds, config["reduced_training"])
    table["training_scope"] = "historical_broad_domain"
    print("\nDiagnóstico previo, sin entrenamiento; predicciones históricas evaluadas en 6–43 ppm:")
    _publish_tables(context, "academic_domain_diagnostic", folds, table)
    control = table.loc[table.variant_id.eq("control_refined")].iloc[0]
    justified = bool(control.rmse_mean < ref["control_metrics"]["rmse"] and control.r2_mean > 0
                     and len(prepared.y) >= ref["domain_refinement"]["reference_rows"])
    report = {"domain_ppm": list(prepared.target_domain), "source_rows": 3263,
              "retained_rows": len(prepared.y), "excluded_rows": 3263-len(prepared.y),
              "fold_membership": "inherited_random_outer_folds", "fits": 0,
              "posthoc_historical_oof_subset": True, "independent_holdout": False,
              "exact_reference_bounds_known": False, "training_justified": justified,
              "comparison": table.to_dict("records")}
    write_json(context.manifests / "academic_domain_diagnostic.json", report)
    context.tracker.attach_summary(academic_domain_diagnostic=report)
    if not justified:
        from lithiumscope.core.states import RunState
        context.tracker.set_state(RunState.PARTIAL, failure="Academic domain diagnostic gate not met")
        raise ValueError("El diagnóstico restringido no justifica el nuevo ajuste; sin entrenamiento.")
    print("[OK] Diagnóstico favorable; se autoriza el ajuste XGBoost dentro del dominio declarado.")


def record_academic_comparison(prepared, config, context, results, ranking_rows):
    ref = config["candidate_refinement"]
    preds = _matched_predictions(prepared, ref)
    eligible = any(row.get("algorithm") == VARIANT and row.get("eligible_for_selection") is True
                   for row in ranking_rows)
    if VARIANT in results and eligible:
        result, _ = results[VARIANT]
        preds[VARIANT] = result.predictions
    folds, table = evaluate_predictions(prepared.y, prepared.outer_splits, preds, config["reduced_training"])
    table["training_scope"] = np.where(table.variant_id.eq(VARIANT), "restricted_6_43_ppm", "historical_broad_domain")
    table["eligible_for_comparison"] = True
    if VARIANT not in preds:
        table = pd.concat([table, pd.DataFrame([{"variant_id": VARIANT, "training_scope": "restricted_6_43_ppm",
                                                 "eligible_for_comparison": False}])], ignore_index=True)
    print("\nComparación académica sobre las mismas observaciones TEST retenidas:")
    _publish_tables(context, "academic_domain_comparison", folds, table)
    rows = table.astype(object).where(pd.notna(table), None).to_dict("records")
    report = {"comparison": rows, "complete": VARIANT in preds,
              "domain_ppm": list(prepared.target_domain), "independent_holdout": False, "promotion": False,
              "historical_oof_scope": "posthoc_subset_of_broad_domain_training"}
    write_json(context.manifests / "academic_domain_comparison.json", report)
    context.tracker.attach_summary(academic_domain_comparison=report)
    if VARIANT in preds:
        candidate = table.loc[table.variant_id.eq(VARIANT)].iloc[0]
        print(f"Objetivo académico del candidato restringido: {'CUMPLIDO' if candidate.academic_target_met else 'PENDIENTE'}")


def record_domain_spatial(prepared, config, context, spatial):
    ref = config["candidate_refinement"]
    reader = Reader(PROJECT_ROOT)
    ids = prepared.y.index.astype(str)
    truth = prepared.y.to_numpy(float)
    current = pd.read_csv(context.tables / "reduced_spatial_oof.csv", float_precision="round_trip")
    if not np.array_equal(current.row_index.astype(str), ids) or not np.allclose(current.truth, truth, rtol=0, atol=1e-8):
        raise ValueError("Restricted spatial comparison identity differs")
    rows = [{"variant_id": VARIANT, **spatial["candidate"], "training_scope": "restricted_6_43_ppm"}]
    paired = spatial["paired_release_available"]
    if paired:
        rows.append({"variant_id": "release", **spatial["release"], "training_scope": "historical_release"})
    for label, item in ref["domain_sources"].items():
        old = reader.csv(reader.root / item["spatial_path"], item["spatial_sha256"])
        part = old.assign(row_index=old.row_index.astype(str)).set_index("row_index").loc[ids]
        if not np.allclose(part.truth, truth, rtol=0, atol=1e-8):
            raise ValueError("Prior restricted spatial truth differs")
        if paired and not np.allclose(part.release_prediction, current.release_prediction, rtol=0, atol=1e-8):
            raise ValueError("Prior restricted spatial reference differs")
        rows.append({"variant_id": label, **regression_metrics(truth, part.prediction).to_dict(),
                     "training_scope": "historical_broad_domain"})
    reader.verify()
    write_table(context.tables / "academic_domain_spatial_comparison.csv", pd.DataFrame(rows))
    report = {"comparison": rows, "paired_release_available": paired, "independent_holdout": False,
              "domain_ppm": list(prepared.target_domain), "promotion": False,
              "interpretation": "restricted spatial development; historical predictions evaluated on same rows"}
    write_json(context.manifests / "academic_domain_spatial_comparison.json", report)
    context.tracker.attach_summary(academic_domain_spatial_comparison=report)
    return report
