"""Conservative development nomination, never final fit or release authorization."""
from __future__ import annotations

import numpy as np
import pandas as pd

from lithiumscope.model_1.evaluation.oof_evidence import regression_oof_table
from lithiumscope.model_1.fine_tuning.outcomes.comparison import compare_refinements
from lithiumscope.model_1.fine_tuning.configuration.contracts import POLICY
from lithiumscope.model_1.fine_tuning.extrapolation.protocol import VARIANT
from lithiumscope.model_1.fine_tuning.outcomes.robustness import SEEDS, REPRO_TOL, _stress_keys


def _verify_seed_shifts(prepared, results, repeated, shifts):
    """Bind every recorded movement to the original and repeated OOF predictions."""
    required = {"variant_id", "seed", "fold", "max_abs_shift_ppm",
                "mean_abs_shift_ppm", "reproduces_original"}
    if not required <= set(shifts):
        raise ValueError("Missing seed shift evidence")
    expected = {(name, seed, fold) for seed, variants in repeated.items()
                for name in variants for fold in range(1, len(prepared.outer_splits) + 1)}
    keys = ["variant_id", "seed", "fold"]
    if shifts.duplicated(keys).any() or set(shifts[keys].itertuples(index=False, name=None)) != expected:
        raise ValueError("Incomplete or duplicate seed shift evidence")
    table = shifts.set_index(keys)
    for seed, variants in repeated.items():
        for name, result in variants.items():
            original = np.asarray(results[name].predictions, float)
            repeat = np.asarray(result.predictions, float)
            if (original.ndim != 1 or original.shape != repeat.shape
                    or not np.isfinite(original).all() or not np.isfinite(repeat).all()):
                raise ValueError("Invalid seed prediction identity")
            for fold, (_, test) in enumerate(prepared.outer_splits, 1):
                base, pred = original[test], repeat[test]
                diff = np.abs(pred - base)
                row = table.loc[(name, seed, fold)]
                flag = row.reproduces_original
                reproduced = bool(np.allclose(pred, base, rtol=REPRO_TOL, atol=REPRO_TOL))
                if (not isinstance(flag, (bool, np.bool_)) or bool(flag) != reproduced
                        or not np.allclose([row.max_abs_shift_ppm, row.mean_abs_shift_ppm],
                                           [diff.max(), diff.mean()], rtol=1e-10, atol=1e-10)):
                    raise ValueError("Seed shift evidence disagrees with predictions")


def decide_development(prepared, reference, previous_tables, results, config,
                       ranking, repeated, stress, shifts):
    if set(repeated) != set(SEEDS) or set(repeated[POLICY.seed]) != set(results):
        raise ValueError("Incomplete repeatability evidence")
    for seed in SEEDS[1:]:
        if set(repeated[seed]) != set(results) - {VARIANT}:
            raise ValueError("Incomplete alternative seed evidence")
    _verify_seed_shifts(prepared, results, repeated, shifts)
    seed_rankings, predictions = [], []
    for seed in SEEDS:
        # Deterministic Ridge is not falsely described as tested on extra seeds.
        current = dict(repeated[seed])
        if seed != POLICY.seed:
            current[VARIANT] = repeated[POLICY.seed][VARIANT]
        sheets, _ = compare_refinements(prepared, reference, previous_tables, current, config)
        selected = sheets["ranking"].loc[lambda t: ~t.is_baseline.eq(True)].copy()
        if seed != POLICY.seed:
            selected = selected.loc[selected.algorithm.ne(VARIANT)]
        seed_rankings.append(selected.assign(model_seed=seed))
        for name, result in repeated[seed].items():
            predictions.append(regression_oof_table(prepared, result.predictions, result.outer_splits)
                               .assign(variant_id=name, model_seed=seed))
    seed_table = pd.concat(seed_rankings, ignore_index=True)
    rows = []
    for name in results:
        base = ranking.loc[ranking.algorithm.eq(name)]
        if len(base) != 1:
            raise ValueError("Invalid original candidate identity")
        checks = seed_table.loc[seed_table.algorithm.eq(name)]
        seeds = {POLICY.seed} if name == VARIANT else set(SEEDS)
        if set(checks.model_seed) != seeds or len(checks) != len(seeds):
            raise ValueError("Invalid seed comparison identity")
        move = shifts.loc[shifts.variant_id.eq(name) & shifts.seed.eq(POLICY.seed)]
        physical = stress.loc[stress.variant_id.eq(name)]
        fold_ids = set(range(1, len(prepared.outer_splits) + 1))
        if len(move) != len(fold_ids) or set(move.fold) != fold_ids or set(physical.fold) != fold_ids:
            raise ValueError("Incomplete candidate robustness evidence")
        for fold in fold_ids:
            _stress_keys(physical.loc[physical.fold.eq(fold)].to_dict("records"), fold)
        metric_columns = ["rmse_ppm", "mae_ppm", "rmse_delta_ppm", "mae_delta_ppm",
                          "mean_prediction_shift_ppm"]
        finite = physical.reindex(columns=metric_columns).apply(pd.to_numeric, errors="coerce")
        physical_complete = bool(physical.status.eq("ok").all()
                                 and np.isfinite(finite.to_numpy()).all())
        reproducible = bool(move.reproduces_original.eq(True).all())
        base_pass = bool(base.scientific_candidate_eligible.iloc[0])
        stable = bool(checks.scientific_candidate_eligible.eq(True).all())
        eligible = name != VARIANT and base_pass and stable and reproducible and physical_complete
        rows.append({"variant_id": name, "candidate_role": "experimental_only" if name == VARIANT else "principal",
                     "base_gate_pass": base_pass,
                     "all_repeat_gates_pass": stable, "seed_count": len(seeds),
                     "reproducible": reproducible, "physical_evidence_complete": physical_complete,
                     "physical_tolerance_certified": False, "development_nomination_eligible": eligible,
                     "original_rmse_mean": float(base.rmse_mean.iloc[0]),
                     "original_mae_mean": float(base.mae_mean.iloc[0]),
                     "original_r2_mean": float(base.r2_mean.iloc[0])})
    table = pd.DataFrame(rows).sort_values(
        ["original_rmse_mean", "original_mae_mean", "original_r2_mean", "variant_id"],
        ascending=[True, True, False, True]).reset_index(drop=True)
    eligible = table.loc[table.development_nomination_eligible]
    nominee = None if eligible.empty else str(eligible.iloc[0].variant_id)
    decision = {"state": "no_eligible_development_candidate" if nominee is None else "development_nominee_only",
                "nominee": nominee, "selection_rule": "original_phase5_order_after_all_repeat_gates",
                "physical_tolerance_certified": False, "academic_used_for_selection": False,
                "independent_holdout": False, "full_cohort_fit": False, "promotion": False,
                "release_eligible": False}
    return {"seed_rankings": seed_table, "seed_predictions": pd.concat(predictions, ignore_index=True),
            "physical_sensitivity": stress, "seed_shifts": shifts, "development_decision": table}, decision
