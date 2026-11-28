"""Bounded, resumable spatial optimization on one outer TRAIN subset."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import asdict
import os
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from lithiumscope.core.scientific.optuna_contract import (
    record_fold, run_bounded_study, study_contract, validate_splits, summarize_study,
)
from lithiumscope.core.logging.context import scientific_log_context
from lithiumscope.model_1.fine_tuning.contracts import FAMILIES, POLICY
from lithiumscope.model_1.fine_tuning.objective import inner_score
from lithiumscope.model_1.fine_tuning.search_space import local_space
from lithiumscope.model_1.validation.spatial import materialize_regression_splits


@contextmanager
def exclusive_study(path):
    """Do not allow concurrent writers or automatically clear abandoned locks."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    lock = path.with_name(path.name + ".lock")
    try:
        fd = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError as exc:
        raise RuntimeError("Refinement study is locked; verify previous owner before recovery") from exc
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump({"pid": os.getpid(), "hostname": platform.node(),
                       "started_at_utc": datetime.now(timezone.utc).isoformat()}, handle)
            handle.flush()
            os.fsync(handle.fileno())
        yield
    finally:
        lock.unlink()


def completed_study_report(study, contract):
    """Verify a completed study without binding it or launching any trials."""
    if (study.direction.name.lower() != contract["direction"]
            or study.user_attrs.get("evaluation_contract") != contract):
        raise ValueError("Completed Optuna evaluation contract mismatch")
    report = summarize_study(study, contract)
    if (report["attempted"] != contract["planned_attempts"]
            or report["terminal"] != report["attempted"]
            or not 0 < report["complete_valid"] == report["completed"]
            or report["evaluated_inner_folds"] > report["planned_inner_fits_upper_bound"]):
        raise ValueError("Incomplete completed optimization evidence; no replacement trials authorized")
    return report


def optimize_outer_train(family, x, y, groups, schema, device, center, *,
                         fold, storage_path, policy=POLICY, progress_callback=None, completed_only=False):
    """No outer TEST argument; one new study, independent of the phase-5 database."""
    if family not in FAMILIES or fold not in range(1, policy.outer_folds + 1):
        raise ValueError("Unsupported refinement family or outer fold")
    if (groups is None or not x.index.is_unique or not x.index.equals(y.index)
            or not x.index.equals(groups.index)):
        raise ValueError("Refinement requires unique rows and spatial groups")
    if list(x.columns) != list(schema.numeric) + list(schema.categorical):
        # The canonical schema may interleave numeric and categorical columns.
        if set(x.columns) != set(schema.numeric) | set(schema.categorical) or not x.columns.is_unique:
            raise ValueError("Refinement predictor schema differs")
    if not np.isfinite(np.asarray(y, float)).all() or (np.asarray(y, float) < 0).any():
        raise ValueError("Invalid refinement TRAIN target")

    import optuna
    from lithiumscope.model_1.training.factory import build_pipeline, get_algorithm
    from lithiumscope.model_1.training.preprocessing.spatial_tabnet import fit_regression_estimator

    storage_path = Path(storage_path).resolve()
    if storage_path.name != f"refinement_{family}_fold_{fold:02d}.db":
        raise ValueError("Use a dedicated refinement database, never a phase-5 study")
    seed = policy.seed + fold
    splits, strategy = materialize_regression_splits(
        x, y, groups, policy.inner_folds, seed, require_groups=True)
    splits = validate_splits(splits, x, y, groups)
    if strategy != "group_kfold_spatial" or len(splits) != policy.inner_folds:
        raise ValueError("Unexpected internal spatial protocol")
    space = local_space(family, get_algorithm(family).module.optuna_space, dict(center), policy)
    if space(optuna.trial.FixedTrial(dict(center))) != center:
        raise ValueError("Historical center does not match the allowed search space")

    def factory(params):
        return build_pipeline(family, device, policy.seed, schema, params,
                              target_transform="identity")

    contract = study_contract(
        storage_path, x=x, y=y, groups=groups, splits=splits, seed=seed,
        budget=policy.trials_per_outer_fold,
        pruning=[True, policy.startup_trials, policy.warmup_folds],
        direction="minimize", parameter_space=space, estimator_factory=factory,
        model_group="model_1",
        extra={"refinement": policy.contract(), "family": family, "outer_fold": fold,
               "center": dict(center), "schema": asdict(schema),
               "device": asdict(device), "scope": "outer_train_only",
               "sampler": "TPE", "execution": "serial"})

    def objective(trial):
        params = space(trial)
        scores = []
        with scientific_log_context(algorithm=family, fold=fold, trial=trial.number,
                                    stage="refinement_inner_cv"):
            for step, (tr, va) in enumerate(splits):
                estimator = factory(params)
                fit_regression_estimator(estimator, x.iloc[tr], y.iloc[tr], groups.iloc[tr])
                score = inner_score(y.iloc[tr], y.iloc[va], estimator.predict(x.iloc[va]), policy)
                record_fold(trial, score["score"], step)
                trial.set_user_attr(f"fold_{step + 1}_components", score)
                scores.append(score["score"])
                trial.report(float(np.mean(scores)), step=step)
                if trial.should_prune() and step + 1 < len(splits):
                    raise optuna.TrialPruned()
        return float(np.mean(scores))

    with exclusive_study(storage_path):
        if completed_only:
            if not storage_path.is_file():
                raise ValueError("Missing completed optimization database")
            study = optuna.load_study(study_name=f"refinement_{family}_fold_{fold:02d}",
                                      storage="sqlite:///" + storage_path.as_posix())
            report = completed_study_report(study, contract)
        else:
            study = optuna.create_study(
                direction="minimize", storage="sqlite:///" + storage_path.as_posix(),
                study_name=f"refinement_{family}_fold_{fold:02d}", load_if_exists=True,
                sampler=optuna.samplers.TPESampler(seed=seed, n_startup_trials=policy.startup_trials),
                pruner=optuna.pruners.MedianPruner(n_startup_trials=policy.startup_trials,
                                               n_warmup_steps=policy.warmup_folds - 1))
            report = run_bounded_study(study, objective, contract, storage_path=storage_path,
                                       progress_callback=progress_callback)
        best = next(t for t in study.trials if t.number == report["best_trial"])
        components = [best.user_attrs[f"fold_{i}_components"] for i in range(1, len(splits) + 1)]
        return {**report, "family": family, "outer_fold": fold,
                "scope": "outer_train_only", "best_inner_components": components,
                "outer_fit_performed": False, "promotion": False}
