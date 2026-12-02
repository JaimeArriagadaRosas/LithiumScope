"""Finite grid of chemical extrapolation hypotheses on the frozen spatial protocol."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from lithiumscope.core.scientific.optimization.optuna_contract import validate_splits
from lithiumscope.core.execution.checkpoints import FoldCheckpointStore
from lithiumscope.core.reproducibility.checkpoint_identity import evaluation_identity
from lithiumscope.model_1.fine_tuning.execution.optimization import exclusive_study
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.model_1.fine_tuning.execution.execution_support import progress
from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics
from lithiumscope.core.scientific.evaluation.candidate_evidence import verify_candidate
from lithiumscope.model_1.fine_tuning.configuration.contracts import POLICY
from lithiumscope.model_1.fine_tuning.execution.objective import inner_score
from lithiumscope.model_1.fine_tuning.execution.spatial_protocol import outer_train_views
from lithiumscope.model_1.fine_tuning.extrapolation.estimator import PROFILES, fit_chemical_ridge
from lithiumscope.model_1.validation.spatial import materialize_regression_splits

VARIANT = "chemical_ridge__extrapolation_v1"


def extrapolation_contract():
    return {"version": VARIANT, "profiles": [{"target": t, "alpha": a} for t, a in PROFILES],
            "outer_folds": POLICY.outer_folds, "inner_folds": POLICY.inner_folds,
            "max_inner_fits": len(PROFILES) * POLICY.outer_folds * POLICY.inner_folds,
            "max_outer_fits": POLICY.outer_folds, "objective": POLICY.contract(),
            "scope": "retrospective_spatial_development", "execution_authorized": False,
            "independent_holdout": False, "promotion": False}


def select_profile(view, policy=POLICY):
    """No outer TEST predictors or labels are accepted by this selector."""
    splits, strategy = materialize_regression_splits(view.x, view.y, view.groups,
                                                     policy.inner_folds, policy.seed + view.fold,
                                                     require_groups=True)
    splits = validate_splits(splits, view.x, view.y, view.groups)
    if strategy != "group_kfold_spatial" or len(splits) != policy.inner_folds:
        raise ValueError("Unexpected extrapolation inner protocol")
    records, summaries = [], []
    for index, (target, alpha) in enumerate(PROFILES, 1):
        progress(f"[RIDGE] fold {view.fold} | perfil {index}/{len(PROFILES)} | {target}, alpha={alpha}")
        scores = []
        for step, (tr, va) in enumerate(splits, 1):
            model = fit_chemical_ridge(view.x.iloc[tr], view.y.iloc[tr], target, alpha)
            try:
                prediction = model.predict(view.x.iloc[va])
                score = inner_score(view.y.iloc[tr], view.y.iloc[va], prediction, policy)
                if not np.isfinite(score["score"]):
                    raise ValueError("Nonfinite extrapolation objective")
            except (FloatingPointError, OverflowError, ValueError) as exc:
                records.append({"outer_fold": view.fold, "inner_fold": step, "target": target,
                                "alpha": alpha, "state": "invalid_prediction",
                                "error_type": type(exc).__name__})
                break
            scores.append(score["score"])
            records.append({"outer_fold": view.fold, "inner_fold": step, "target": target,
                            "alpha": alpha, "state": "complete", **score})
        if len(scores) == len(splits):
            summaries.append((float(np.mean(scores)), target, alpha))
    if not summaries:
        raise ValueError("No valid chemical extrapolation profile")
    score, target, alpha = min(summaries, key=lambda row: (row[0], PROFILES.index(row[1:])))
    return {"target": target, "alpha": alpha, "best_inner_score": score,
            "attempted_profiles": len(PROFILES), "valid_profiles": len(summaries)}, records


def evaluate_extrapolation(prepared, reference, directory, *, policy=POLICY):
    """Research primitive only. The public pipeline remains execution-gated."""
    from lithiumscope.model_1.training.execution.cv_runner import CVRunResult
    from time import perf_counter

    started = perf_counter()
    views = outer_train_views(prepared.x, prepared.y, prepared.groups, reference, policy)
    assignment = reference.outer_fold.to_numpy()
    splits = [(np.flatnonzero(assignment != fold), np.flatnonzero(assignment == fold))
              for fold in range(1, policy.outer_folds + 1)]
    if (prepared.validation_strategy != "group_kfold_spatial"
            or len(prepared.outer_splits) != len(splits)
            or any(not (np.array_equal(a, c) and np.array_equal(b, d))
                   for (a, b), (c, d) in zip(splits, prepared.outer_splits, strict=True))):
        raise ValueError("Extrapolation requires the exact frozen outer folds")
    directory = Path(directory)
    if directory.name != "checkpoints":
        raise ValueError("Expected dedicated refinement checkpoint root")
    identity = evaluation_identity(
        directory, x=prepared.x, y=prepared.y, groups=prepared.groups, splits=splits,
        model_group="model_1", policy={"extrapolation": extrapolation_contract(),
                                      "effective_policy": policy.contract()})
    oof = np.full(len(prepared.y), np.nan)
    folds, support, trials = [], [], []
    with exclusive_study(directory / VARIANT):
        store = FoldCheckpointStore(directory, VARIANT, identity=identity)
        for view, (_, test) in zip(views, splits, strict=True):
            fold = view.fold
            cached = store.load_fold(fold, test)
            intent = store.artifact_path(f"fold_{fold:02d}.intent.json")
            if cached is None:
                if intent.exists() or store.fold_path(fold).exists():
                    raise ValueError("Unresolved extrapolation fold; manual reconciliation required")
                # No silent repeat of a partially evaluated grid after interruption.
                write_json(intent, {"fold": fold, "identity": identity, "state": "started",
                                    "inner_fit_upper_bound": len(PROFILES) * policy.inner_folds})
                selected, records = select_profile(view, policy)
                model = fit_chemical_ridge(view.x, view.y, selected["target"], selected["alpha"])
                pred, evidence = model.predict_with_evidence(prepared.x.iloc[test])
                evidence = evidence.assign(row_position=test, outer_fold=fold,
                                           row_index=prepared.x.index[test].astype(str))
                metrics = regression_metrics(prepared.y.iloc[test], pred).to_dict()
                store.save_fold(fold, test, pred, metrics, selected=selected,
                                trials=records, support=evidence.to_dict("records"))
            else:
                selected, records = cached["selected"], cached["trials"]
                pred = np.asarray(cached["predictions"], dtype=float)
                evidence = pd.DataFrame(cached["support"])
            if ((selected["target"], selected["alpha"]) not in PROFILES
                    or len(records) > len(PROFILES) * policy.inner_folds
                    or not np.array_equal(evidence.row_position, test)
                    or not np.array_equal(evidence.row_index, prepared.x.index[test].astype(str))
                    or not evidence.outer_fold.eq(fold).all()
                    or not np.isfinite(pred).all() or (pred < 0).any()):
                raise ValueError("Invalid extrapolation checkpoint evidence")
            # Every valid selected profile must contain all inner-fold scores.
            chosen = [r for r in records if r["target"] == selected["target"]
                      and r["alpha"] == selected["alpha"] and r["state"] == "complete"]
            if ({r["inner_fold"] for r in chosen} != set(range(1, policy.inner_folds + 1))
                    or len(chosen) != policy.inner_folds
                    or not np.isclose(np.mean([r["score"] for r in chosen]), selected["best_inner_score"])):
                raise ValueError("Incomplete selected extrapolation profile")
            oof[test] = pred
            trials.extend(records)
            support.append(evidence)
            progress(f"[{'RECUPERADO' if cached is not None else 'OK'}] {VARIANT} | fold {fold}")
            folds.append({"fold": fold, **regression_metrics(prepared.y.iloc[test], pred).to_dict(),
                          **selected, "n_train": len(view.y), "n_test": len(test),
                          "above_train_target_max": int(evidence.above_train_target_max.sum()),
                          "inner_fits": len(records), "resumed": cached is not None})
    result = CVRunResult("chemical_ridge", "Ridge químico · extrapolación", oof,
                         pd.DataFrame(folds), regression_metrics(prepared.y, oof).to_dict(),
                         perf_counter() - started, {}, variant_id=VARIANT, outer_splits=splits)
    verify_candidate(result, oof, len(prepared.y), ("rmse", "mae", "r2"),
                     expected_folds=policy.outer_folds)
    return result, pd.DataFrame(trials), pd.concat(support, ignore_index=True)
