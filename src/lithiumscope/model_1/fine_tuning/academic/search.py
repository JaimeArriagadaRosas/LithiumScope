"""New academic studies: random inner CV, no spatial-fold hyperparameter centers."""
from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

import numpy as np

from lithiumscope.core.scientific.optimization.optuna_contract import study_contract, record_fold, run_bounded_study
from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics
from lithiumscope.model_1.fine_tuning.configuration.contracts import FAMILIES
from lithiumscope.model_1.fine_tuning.execution.optimization import exclusive_study, completed_study_report, reconcile_abandoned_trials
from lithiumscope.model_1.fine_tuning.execution.execution_support import trial_progress
from lithiumscope.core.logging.context import scientific_log_context
from lithiumscope.model_1.fine_tuning.academic.protocol import (
    SEED, FOLDS, TRIALS, STARTUP_TRIALS, WARMUP_FOLDS, academic_contract, random_splits,
)


def optimize_academic_train(family, x, y, groups, schema, device, *, fold, storage_path, completed_only=False):
    """Only the same outer academic TRAIN may reach this function."""
    if family not in FAMILIES or fold not in range(1, FOLDS + 1):
        raise ValueError("Unsupported academic family or fold")
    if (not x.index.equals(y.index) or not x.index.equals(groups.index)
            or not x.index.is_unique or groups.isna().any()
            or not np.isfinite(y).all() or y.lt(0).any()):
        raise ValueError("Invalid academic TRAIN")
    from optuna import create_study, load_study, TrialPruned
    from optuna.samplers import TPESampler
    from optuna.pruners import MedianPruner
    from lithiumscope.model_1.training.factory import build_pipeline, get_algorithm
    from lithiumscope.model_1.fine_tuning.execution.search_space import configured_space
    from lithiumscope.model_1.training.preprocessing.spatial_tabnet import fit_regression_estimator

    storage = Path(storage_path).resolve()
    if storage.name != f"academic_{family}_fold_{fold:02d}.db":
        raise ValueError("Academic study must use independent storage")
    seed = SEED + fold
    splits = random_splits(x, y, seed=seed)
    space = configured_space(family, get_algorithm(family).module.optuna_space)

    def factory(params):
        return build_pipeline(family, device, SEED, schema, params, target_transform="identity")

    # Bind actual group identities even though random CV does not require group isolation.
    contract = study_contract(
        storage, x=x, y=y, groups=groups, splits=splits, seed=seed, budget=TRIALS,
        pruning=[True, STARTUP_TRIALS, WARMUP_FOLDS], direction="minimize", parameter_space=space,
        estimator_factory=factory, model_group="model_1",
        extra={"academic": academic_contract(), "family": family, "fold": fold,
               "schema": asdict(schema), "device": asdict(device), "scope": "academic_outer_train_only"})

    def objective(trial):
        params = space(trial)
        scores = []
        with scientific_log_context(algorithm=family, fold=fold, trial=trial.number,
                                    stage="academic_inner_cv"):
            for step, (tr, va) in enumerate(splits):
                estimator = factory(params)
                fit_regression_estimator(estimator, x.iloc[tr], y.iloc[tr], groups.iloc[tr])
                prediction = np.asarray(estimator.predict(x.iloc[va]), float)
                if (prediction.shape != (len(va),) or not np.isfinite(prediction).all()
                        or (prediction < 0).any()):
                    raise ValueError("Invalid academic prediction")
                rmse = regression_metrics(y.iloc[va], prediction).rmse
                record_fold(trial, rmse, step)
                scores.append(rmse)
                trial.report(float(np.mean(scores)), step)
                if step + 1 < len(splits) and trial.should_prune():
                    raise TrialPruned()
        return float(np.mean(scores))

    with exclusive_study(storage) as abandoned:
        if completed_only:
            if not storage.is_file():
                raise ValueError("Missing completed academic optimization database")
            study = load_study(study_name=f"academic_{family}_fold_{fold:02d}",
                               storage="sqlite:///" + storage.as_posix())
            report = completed_study_report(study, contract)
        else:
            study = create_study(direction="minimize", storage="sqlite:///" + storage.as_posix(),
                             study_name=f"academic_{family}_fold_{fold:02d}",
                             load_if_exists=True, sampler=TPESampler(seed=seed, n_startup_trials=STARTUP_TRIALS),
                             pruner=MedianPruner(n_startup_trials=STARTUP_TRIALS, n_warmup_steps=WARMUP_FOLDS - 1))
            reconcile_abandoned_trials(study, contract, abandoned=abandoned)
            report = run_bounded_study(study, objective, contract, storage_path=storage,
                                       progress_callback=lambda done, total: trial_progress(
                                           family, fold, done, total, protocol="ACADEMICO"))
    return {**report, "family": family, "outer_fold": fold, "scope": "academic_outer_train_only",
            "spatial_centers_reused": False, "promotion": False}
