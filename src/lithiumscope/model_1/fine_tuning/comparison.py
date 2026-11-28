"""Apply the unchanged phase-5 gates and retain paired development evidence."""
from __future__ import annotations

import numpy as np
import pandas as pd

from lithiumscope.core.scientific.candidate_evidence import verify_candidate
from lithiumscope.model_1.evaluation.baseline import evaluate_baselines
from lithiumscope.model_1.evaluation.development_gate import apply_development_gate
from lithiumscope.model_1.evaluation.oof_evidence import regression_oof_table
from lithiumscope.model_1.evaluation.reference_gate import apply_reference_gate
from lithiumscope.model_1.evaluation.selection import baseline_eligibility, rank_candidates, ranking_row
from lithiumscope.model_1.validation.reference_checkpoint import REFERENCES
from lithiumscope.model_1.fine_tuning.contracts import FAMILIES
from lithiumscope.model_1.fine_tuning.reference import align_oof


def compare_refinements(prepared, reference, previous_tables, results, config):
    """Require all planned families, both baselines and the four reviewed references."""
    expected = {family + "__refinement_v1" for family in FAMILIES}
    if set(results) != expected:
        raise ValueError("All three planned families must have complete outer evidence")
    references = {}
    for name in REFERENCES:
        part = align_oof(previous_tables[name], reference)
        references[name] = part.Li_icpms_predicted.to_numpy(float)

    base_rows, base_folds, base_oof = evaluate_baselines(prepared, config)
    for name in ("baseline_mean", "baseline_median"):
        old = align_oof(previous_tables[name], reference)
        new = align_oof(base_oof.loc[base_oof.algorithm.eq(name)], reference)
        if not np.allclose(old.Li_icpms_predicted, new.Li_icpms_predicted, rtol=0, atol=1e-8):
            raise ValueError("Recomputed statistical reference differs from phase 5")

    rows, predictions, folds, paired = list(base_rows), [], [], []
    bound = {}
    for name, result in results.items():
        if (result.variant_id != name or name != result.algorithm + "__refinement_v1"
                or result.final_params or result.outer_splits is None
                or len(result.outer_splits) != len(prepared.outer_splits)
                or any(not (np.array_equal(a, c) and np.array_equal(b, d))
                       for (a, b), (c, d) in zip(result.outer_splits, prepared.outer_splits, strict=True))):
            raise ValueError("Candidate identity, full-cohort parameters or folds differ")
        verify_candidate(result, result.predictions, len(prepared.y), ("rmse", "mae", "r2"),
                         expected_folds=len(prepared.outer_splits))
        row = ranking_row(result)
        row["final_treatment_policy"] = "not_selected_fold_specific"
        rows.append(row)
        current = regression_oof_table(prepared, result.predictions, result.outer_splits)
        aligned = align_oof(current, reference)
        old = align_oof(previous_tables[result.algorithm + "__identity"], reference)
        delta = (aligned.Li_icpms_predicted - aligned.Li_icpms_real)**2 - (
            old.Li_icpms_predicted - old.Li_icpms_real)**2
        for fold in sorted(aligned.outer_fold.unique()):
            mask = aligned.outer_fold.eq(fold)
            paired.append({"variant_id": name, "reference": result.algorithm + "__identity",
                           "fold": fold, "n": int(mask.sum()),
                           "delta_sse": float(delta[mask].sum())})
        predictions.append(current.assign(variant_id=name))
        folds.append(result.fold_table.assign(variant_id=name))
        bound[name] = (result, prepared)
    ranking = baseline_eligibility(rank_candidates(rows), preflight_ok=True,
                                   minimum_gain=float(config["baseline"]["minimum_rmse_gain_ppm"]))
    ranking = apply_development_gate(ranking, prepared, bound, base_oof,
                                     config["competition"]["development_gate"])
    ranking, gate = apply_reference_gate(ranking, prepared, bound, references)
    if ranking.release_eligible.any() or gate["release_eligible"] or gate["independent_holdout"]:
        raise ValueError("Unexpected release claim")
    return {"ranking": ranking, "folds": pd.concat(folds, ignore_index=True),
            "predictions": pd.concat(predictions, ignore_index=True),
            "baseline_folds": base_folds, "baseline_oof": base_oof,
            "paired_phase5": pd.DataFrame(paired)}, gate
