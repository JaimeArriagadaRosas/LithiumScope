"""Keep academic predictions, paired historical comparisons and published targets separate."""
from __future__ import annotations

import numpy as np
import pandas as pd

from lithiumscope.core.hashing import file_sha256
from lithiumscope.core.scientific.regression_metrics import regression_metrics
from lithiumscope.experiments.model_1.studies.expansion.academic_bridge import benchmark_status
from lithiumscope.model_1.fine_tuning.academic.protocol import align_academic, summarize, FOLDS, TRIALS
from lithiumscope.model_1.fine_tuning.evidence import require_partition_table, verify_search_reports
from lithiumscope.model_1.fine_tuning.contracts import FAMILIES
from lithiumscope.results.atomic_exports import write_json, write_table
from lithiumscope.results.excel_exporter import export_workbook
from lithiumscope.results.reference_benchmarks import OASIS_M1

TABLES = {"summary", "predictions", "fold_metrics", "paired_controls", "optimization", "parameters",
          "published_benchmark"}
OUTPUTS = {f"{name}.csv" for name in TABLES} | {"academic_report.xlsx", "optimization_reports.json"}


def compare_academic(data, results):
    if set(results) != set(FAMILIES):
        raise ValueError("Incomplete academic candidate set")
    controls = {name: align_academic(table, data.x, data.y, data.groups, data.splits)
                for name, table in data.controls.items()}
    if set(controls) != {"academic_pilot", "hgb_canonical", "ridge_high_support"}:
        raise ValueError("Incomplete academic controls")
    summary, predictions, folds, paired, trials, params = [], [], [], [], [], []
    reports = {}
    for name, table in controls.items():
        metrics = summarize(table)
        summary.append({"variant_id": name, "role": "historical_control", **metrics,
                        **benchmark_status(metrics["rmse_mean"], metrics["r2_mean"])})
        predictions.append(table.assign(variant_id=name, role="historical_control"))
        folds.append(pd.DataFrame([{"fold": fold, **regression_metrics(part.truth, part.prediction).to_dict()}
                                   for fold, part in table.groupby("fold")]).assign(variant_id=name))
    for name, (table, fold_table, report) in results.items():
        table = align_academic(table, data.x, data.y, data.groups, data.splits)
        if (table.prediction < 0).any():
            raise ValueError("Invalid academic candidate prediction")
        metrics = summarize(table)
        if len(fold_table) != len(data.splits) or set(fold_table.fold) != set(range(1, len(data.splits) + 1)):
            raise ValueError("Incomplete academic fold metrics")
        if len(report) != len(data.splits) or {r["outer_fold"] for r in report} != set(fold_table.fold):
            raise ValueError("Incomplete academic search reports")
        for fold, part in table.groupby("fold"):
            recorded = fold_table.loc[fold_table.fold.eq(fold)].iloc[0]
            computed = regression_metrics(part.truth, part.prediction)
            if not np.allclose([recorded.rmse, recorded.r2, recorded.mae],
                               [computed.rmse, computed.r2, computed.mae], rtol=1e-10, atol=1e-10):
                raise ValueError("Academic fold metrics disagree with OOF")
        summary.append({"variant_id": name, "role": "candidate", **metrics,
                        **benchmark_status(metrics["rmse_mean"], metrics["r2_mean"])})
        predictions.append(table.assign(variant_id=name, role="candidate"))
        folds.append(fold_table.assign(variant_id=name))
        reports[name] = report
        for control, old in controls.items():
            delta = (table.prediction - table.truth)**2 - (old.prediction - old.truth)**2
            for fold in sorted(table.fold.unique()):
                mask = table.fold.eq(fold)
                paired.append({"variant_id": name, "reference": control, "fold": fold,
                               "n": int(mask.sum()), "delta_sse": float(delta[mask].sum())})
        for item in report:
            key = {"variant_id": name, "fold": item["outer_fold"]}
            trials.append({**key, **{k: item[k] for k in ("attempted", "completed", "complete_valid",
                                                          "pruned", "failed", "evaluated_inner_folds",
                                                          "best_trial", "best_value")}})
            params.extend({**key, "parameter": k, "value": str(v)} for k, v in item["best_params"].items())
    return {"summary": pd.DataFrame(summary).assign(direct_comparability=False, release_eligible=False),
            "predictions": pd.concat(predictions, ignore_index=True),
            "fold_metrics": pd.concat(folds, ignore_index=True),
            "paired_controls": pd.DataFrame(paired), "optimization": pd.DataFrame(trials),
            "parameters": pd.DataFrame(params), "published_benchmark": pd.DataFrame([OASIS_M1])}, reports


def publish_academic(directory, sheets, reports, contract):
    if set(sheets) != TABLES:
        raise ValueError("Incomplete academic evidence")
    if sheets["summary"].release_eligible.any() or sheets["summary"].direct_comparability.any():
        raise ValueError("Invalid academic release or comparison claim")
    variants = set(FAMILIES) | {"academic_pilot", "hgb_canonical", "ridge_high_support"}
    # The actual row count is bound to the verified academic preparation in production.
    rows = contract["academic"]["policy"]["rows"]
    verify_search_reports(reports, FAMILIES, FOLDS, TRIALS, FOLDS)
    require_partition_table(sheets["summary"], "variant_id", variants, [], 1)
    require_partition_table(sheets["predictions"], "variant_id", variants, ["row_id"], rows)
    require_partition_table(sheets["fold_metrics"], "variant_id", variants, ["fold"], FOLDS)
    require_partition_table(sheets["paired_controls"], "variant_id", FAMILIES, ["reference", "fold"], 3 * FOLDS)
    require_partition_table(sheets["optimization"], "variant_id", FAMILIES, ["fold"], FOLDS)
    paths = [write_table(directory / f"{name}.csv", table) for name, table in sheets.items()]
    paths.append(export_workbook(directory / "academic_report.xlsx", sheets, include_index=True))
    paths.append(write_json(directory / "optimization_reports.json", reports))
    return write_json(directory / "manifest.json", {
        "schema_version": 1, "state": "complete", "contract": contract,
        "scope": "retrospective_academic_development", "direct_comparability": False,
        "independent_holdout": False, "release_eligible": False, "promotion": False,
        "full_cohort_fit": False, "models_saved": False,
        "outputs": {path.name: file_sha256(path) for path in paths}})
