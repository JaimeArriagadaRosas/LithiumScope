"""Publish complete, inspectable refinement reports without saving an estimator."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from lithiumscope.core.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_json, write_table
from lithiumscope.results.excel_exporter import export_workbook


TABLES = {"ranking", "folds", "predictions", "baseline_folds", "baseline_oof",
          "paired_phase5", "optimization", "fold_parameters", "reference_checks",
          "ridge_trials", "ridge_support", "robustness_fold_metrics", "robustness_group_errors",
          "robustness_source_errors", "robustness_tail_errors", "robustness_worst_rows",
          "robustness_summary", "seed_rankings", "seed_predictions", "physical_sensitivity",
          "seed_shifts", "development_decision"}
OUTPUTS = {f"{name}.csv" for name in TABLES} | {
    "fine_tuning_report.xlsx", "reference_gate.json", "optimization_reports.json", "development_decision.json"}


def publish_comparison(directory, sheets, gate, reports, contract, *, decision=None):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    ranking = sheets["ranking"]
    if ranking.release_eligible.any() or gate["release_eligible"] or gate["independent_holdout"]:
        raise ValueError("Development evidence cannot authorize release")
    trial_rows, parameter_rows = [], []
    for variant, family_reports in reports.items():
        for report in family_reports:
            identity = {"variant_id": variant, "fold": report["outer_fold"]}
            trial_rows.append({**identity, **{name: report[name] for name in
                               ("attempted", "completed", "complete_valid", "pruned", "failed",
                                "evaluated_inner_folds", "best_trial", "best_value")}})
            parameter_rows.extend({**identity, "parameter": name, "value": str(value)}
                                  for name, value in report["best_params"].items())
    sheets = {**sheets, "optimization": pd.DataFrame(trial_rows),
              "fold_parameters": pd.DataFrame(parameter_rows)}
    if set(sheets) != TABLES:
        raise ValueError("Incomplete or unexpected comparison tables")
    if decision is None or any(decision[k] is not False for k in
                               ("release_eligible", "promotion", "full_cohort_fit", "independent_holdout")):
        raise ValueError("Missing or invalid development decision")
    paths = [write_table(directory / f"{name}.csv", table) for name, table in sheets.items()]
    paths.append(export_workbook(directory / "fine_tuning_report.xlsx", sheets, include_index=True))
    paths.append(write_json(directory / "reference_gate.json", gate))
    paths.append(write_json(directory / "optimization_reports.json", reports))
    paths.append(write_json(directory / "development_decision.json", decision))
    eligible = sheets["development_decision"].loc[lambda t: t.development_nomination_eligible.eq(True), "variant_id"].tolist()
    manifest = {"schema_version": 1, "state": "complete", "contract": contract,
                "scope": "retrospective_spatial_development", "independent_holdout": False,
                "eligible_development_candidates": eligible, "nominee": decision["nominee"], "promotion": False,
                "full_cohort_fit": False, "models_saved": False,
                "outputs": {path.name: file_sha256(path) for path in paths}}
    return write_json(directory / "manifest.json", manifest)
