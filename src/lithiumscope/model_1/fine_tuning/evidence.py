"""Publish complete, inspectable refinement reports without saving an estimator."""
from __future__ import annotations

from pathlib import Path

import numpy as np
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


def require_partition_table(frame, group, groups, keys, count):
    """Reject absent, duplicate or incomplete declared evidence groups."""
    if (not {group, *keys} <= set(frame) or frame[[group, *keys]].isna().any().any()
            or set(frame[group]) != set(groups) or frame.duplicated([group, *keys]).any()
            or not frame.groupby(group).size().eq(count).all()):
        raise ValueError(f"Incomplete or duplicate evidence: {group}/{keys}")


def verify_search_reports(reports, families, folds, trials, inner_folds):
    if set(reports) != set(families):
        raise ValueError("Incomplete optimization report families")
    for name, entries in reports.items():
        if len(entries) != folds or {r["outer_fold"] for r in entries} != set(range(1, folds + 1)):
            raise ValueError("Incomplete optimization report folds")
        for row in entries:
            if (row["attempted"] != trials or row["terminal"] != trials
                    or row["completed"] + row["pruned"] + row["failed"] != trials
                    or not 0 < row["complete_valid"] == row["completed"]
                    or not row["complete_valid"] * inner_folds <= row["evaluated_inner_folds"] <= trials * inner_folds
                    or not np.isfinite(row["best_value"]) or not row["best_params"]
                    or row["promotion"] is not False):
                raise ValueError(f"Invalid optimization evidence: {name}")


def _verify_spatial_tables(sheets, reports, contract, decision):
    from lithiumscope.model_1.fine_tuning.contracts import FAMILIES
    from lithiumscope.model_1.fine_tuning.extrapolation.protocol import VARIANT
    from lithiumscope.model_1.fine_tuning.robustness import SEEDS, SCENARIOS, SEED_OFFSETS
    from lithiumscope.model_1.validation.reference_checkpoint import REFERENCES

    policy = contract["preflight"]["policy"]
    n, folds = contract["preflight"]["rows"], policy["outer_folds"]
    trees = {name + "__refinement_v1" for name in FAMILIES}
    variants = trees | {VARIANT}
    verify_search_reports(reports, trees, folds, policy["trials_per_outer_fold"], policy["inner_folds"])
    require_partition_table(sheets["ranking"], "algorithm", variants | {"baseline_mean", "baseline_median"}, [], 1)
    require_partition_table(sheets["predictions"], "variant_id", variants, ["row_index"], n)
    require_partition_table(sheets["folds"], "variant_id", variants, ["fold"], folds)
    require_partition_table(sheets["baseline_oof"], "algorithm", {"baseline_mean", "baseline_median"}, ["row_index"], n)
    require_partition_table(sheets["baseline_folds"], "algorithm", {"baseline_mean", "baseline_median"}, ["fold"], folds)
    require_partition_table(sheets["paired_phase5"], "variant_id", variants, ["fold"], folds)
    require_partition_table(sheets["reference_checks"], "variant_id", variants, ["reference"], len(REFERENCES))
    if set(sheets["reference_checks"].reference) != set(REFERENCES):
        raise ValueError("Unexpected reference identity")
    seed_keys = {(name, seed) for name in trees for seed in SEEDS} | {(VARIANT, SEEDS[0])}
    for table, key, count in (("seed_predictions", "model_seed", n), ("seed_shifts", "seed", folds)):
        frame = sheets[table]
        groups = frame.groupby(["variant_id", key]).size()
        if set(groups.index) != seed_keys or not groups.eq(count).all():
            raise ValueError(f"Incomplete {table}")
        row_key = "row_index" if table == "seed_predictions" else "fold"
        if frame.duplicated(["variant_id", key, row_key]).any():
            raise ValueError(f"Duplicate {table}")
    stress_count = folds * sum(len(values) for values in SCENARIOS.values()) * len(SEED_OFFSETS)
    require_partition_table(sheets["physical_sensitivity"], "variant_id", variants,
                            ["fold", "scenario", "magnitude", "seed"], stress_count)
    support = sheets["ridge_support"]
    if len(support) != n or support.row_position.duplicated().any() or set(support.row_position) != set(range(n)):
        raise ValueError("Incomplete Ridge support evidence")
    table = sheets["development_decision"]
    require_partition_table(table, "variant_id", variants, [], 1)
    eligible = table.loc[table.development_nomination_eligible.eq(True), "variant_id"].tolist()
    if VARIANT in eligible:
        raise ValueError("Experimental Ridge cannot be nominated")
    if (decision["nominee"] != (eligible[0] if eligible else None)
            or decision["academic_used_for_selection"] is not False):
        raise ValueError("Development nomination disagrees with decision table")
    return eligible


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
    eligible = _verify_spatial_tables(sheets, reports, contract, decision)
    paths = [write_table(directory / f"{name}.csv", table) for name, table in sheets.items()]
    paths.append(export_workbook(directory / "fine_tuning_report.xlsx", sheets, include_index=True))
    paths.append(write_json(directory / "reference_gate.json", gate))
    paths.append(write_json(directory / "optimization_reports.json", reports))
    paths.append(write_json(directory / "development_decision.json", decision))
    manifest = {"schema_version": 1, "state": "complete", "contract": contract,
                "scope": "retrospective_spatial_development", "independent_holdout": False,
                "eligible_development_candidates": eligible, "nominee": decision["nominee"], "promotion": False,
                "full_cohort_fit": False, "models_saved": False, "release_eligible": False,
                "outputs": {path.name: file_sha256(path) for path in paths}}
    return write_json(directory / "manifest.json", manifest)
