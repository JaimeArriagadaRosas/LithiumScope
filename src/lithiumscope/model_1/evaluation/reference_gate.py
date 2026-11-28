"""Additional paired spatial guard against the reviewed M1 reference archive."""
from __future__ import annotations

import numpy as np
import pandas as pd

from lithiumscope.model_1.validation.reference_checkpoint import REFERENCES

POLICY = "phase5_paired_spatial_reference_v1"


def spatial_metrics(y, prediction, splits):
    y, p = np.asarray(y, float), np.asarray(prediction, float)
    if y.ndim != 1 or p.shape != y.shape or not len(y) or not np.isfinite(np.c_[y, p]).all():
        raise ValueError("Invalid paired spatial prediction")
    high, extreme = y > 40, y > 696
    if not high.any() or not extreme.any() or not splits:
        raise ValueError("Missing required spatial tail or extreme support")
    error = p - y
    rmse = lambda a: float(np.sqrt(np.mean(a ** 2)))
    folds = [rmse(error[test]) for _, test in splits]
    return {"rmse_mean": float(np.mean(folds)), "rmse_global": rmse(error),
            "mae_global": float(np.mean(abs(error))), "tail_rmse": rmse(error[high]),
            "extreme_rmse": rmse(error[extreme]), "extreme_n": int(extreme.sum()),
            "tail_bias": float(np.mean(error[high])), "worst_fold_rmse": max(folds),
            "negative_predictions": int((p < 0).sum())}


def reference_checks(candidate, reference):
    """Preserve the predeclared 4B spatial guards; bias/stability remain baseline gates."""
    return {"rmse_mean": candidate["rmse_mean"] < reference["rmse_mean"],
            "rmse_global": candidate["rmse_global"] < reference["rmse_global"],
            "tail_rmse": candidate["tail_rmse"] <= reference["tail_rmse"] + 1e-10,
            "mae_global": candidate["mae_global"] <= reference["mae_global"] + .1,
            "extreme": candidate["extreme_n"] == reference["extreme_n"]
            and candidate["extreme_rmse"] <= reference["extreme_rmse"] + 1e-10,
            "physical": candidate["negative_predictions"] == 0}


def apply_reference_gate(ranking, prepared, results, references):
    """Filter eligible candidates without changing the existing ranking or baseline gates."""
    if set(references) != set(REFERENCES):
        raise ValueError("All four reviewed spatial references are mandatory")
    splits = prepared.outer_splits
    controls = {name: spatial_metrics(prepared.y, p, splits) for name, p in references.items()}
    result = ranking.copy()
    result["reference_gate_policy"] = POLICY
    result["reference_gate_pass"] = False
    result["reference_gate_reason"] = "previous_gate_not_passed"
    evidence = []
    for idx in result.index[result.scientific_candidate_eligible.eq(True)]:
        name = result.at[idx, "algorithm"]
        if name not in results:
            raise ValueError(f"Missing eligible candidate evidence: {name}")
        candidate, data = results[name]
        if (not data.y.equals(prepared.y) or not data.groups.equals(prepared.groups)
                or candidate.outer_splits is None or len(candidate.outer_splits) != len(splits)
                or any(not (np.array_equal(a, c) and np.array_equal(b, d))
                       for (a, b), (c, d) in zip(candidate.outer_splits, splits, strict=True))):
            raise ValueError("Candidate spatial identities differ")
        metrics = spatial_metrics(prepared.y, candidate.predictions, splits)
        checks = {ref: reference_checks(metrics, value) for ref, value in controls.items()}
        failures = [f"{ref}:{key}" for ref, flags in checks.items() for key, ok in flags.items() if not ok]
        passed = not failures
        result.at[idx, "reference_gate_pass"] = passed
        result.at[idx, "scientific_candidate_eligible"] = passed
        reason = "development_reference_only" if passed else ";".join(failures)
        result.at[idx, "reference_gate_reason"] = reason
        result.at[idx, "scientific_candidate_reason"] = reason
        evidence.append({"algorithm": name, "metrics": metrics, "checks": checks, "passed": passed})
    return result, {"policy": POLICY, "references": controls, "candidates": evidence,
                    "release_eligible": False, "independent_holdout": False}
