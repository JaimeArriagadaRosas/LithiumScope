"""Evaluate isolated outer classification folds and persist fold evidence."""
from __future__ import annotations
from lithiumscope.model_2.training.execution.cv_contracts import OuterFoldData, OuterFoldPartition, OuterFoldOptions, OuterFoldEvidence


from sklearn.model_selection import GroupKFold
from lithiumscope.runtime.console_status import Spinner
from lithiumscope.model_2.training.execution.fold_utilities import _fit_estimator
from lithiumscope.model_2.training.execution.fold_utilities import _materialize_splits
from lithiumscope.core.scientific_checks import assert_group_isolation
from lithiumscope.core.scientific.classification_metrics import classification_metrics
from lithiumscope.model_2.training.factory import create_model
import numpy as np
from lithiumscope.model_2.training.optimization.optimizer import optimize_classifier_with_optuna
import pandas as pd
from lithiumscope.model_2.training.calibration.operating import learn_operating_policy, operating_evidence, fit_policy
from lithiumscope.model_2.methodology.evaluation.decision import freeze_inner_oof_threshold
from lithiumscope.core.logging.context import scientific_log_context


def evaluate_outer_folds(data: OuterFoldData, partition: OuterFoldPartition, options: OuterFoldOptions,
                         evidence: OuterFoldEvidence, checkpoint):
    from lithiumscope.model_2.training.preprocessing.population_treatment import restrict_context,fitted_population_evidence
    x = data.x
    y = data.y
    groups = data.groups
    lithium_values = data.lithium_values
    quality_training_mask = data.quality_training_mask
    folds = partition.folds
    scientific_folds = partition.scientific_folds
    split_groups = partition.split_groups
    split_iter = partition.split_iter
    algorithm = options.algorithm
    device = options.device
    fixed_threshold_ppm = options.fixed_threshold_ppm
    inner_folds = options.inner_folds
    label = options.label
    label_quantile = options.label_quantile
    optimize = options.optimize
    pruning = options.pruning
    seed = options.seed
    spec = options.spec
    trials = options.trials
    parameter_space = options.parameter_space
    calibration_mode = options.calibration_mode
    operating_objective = options.operating_objective
    probabilities = evidence.probabilities
    records = evidence.records
    operating_records = evidence.operating_records
    for fold, (train_idx, test_idx) in enumerate(split_iter, start=1):
        with scientific_log_context(algorithm=algorithm,fold=fold,stage="outer_cv"):
            train_idx = np.asarray(train_idx, dtype=int)
            test_idx = np.asarray(test_idx, dtype=int)
            original_train_count = len(train_idx)
            scientific_fold = (
                scientific_folds[fold - 1] if scientific_folds is not None else None
            )
            if split_groups is not None:
                assert_group_isolation(
                    train_idx,
                    test_idx,
                    split_groups,
                )
            if quality_training_mask is not None:
                # Never remove any test observation. This affects all algorithms,
                # including Optuna inner folds and calibration.
                train_idx = train_idx[quality_training_mask[train_idx]]
                if len(train_idx) < inner_folds or not len(np.unique(
                    np.asarray(lithium_values, dtype=float)[train_idx]
                    if scientific_fold is not None else y.iloc[train_idx]
                )) > 1:
                    raise ValueError("Insufficient two-class QA eligible TRAIN examples")
            cached = (
                checkpoint.load_fold(fold, test_idx)
                if checkpoint
                else None
            )
            if cached is not None and operating_objective:
                if not cached.get("operating_inner_predictions"):
                    cached = None
            if cached is not None:
                fold_probabilities = np.asarray(
                    cached["predictions"],
                    dtype=float,
                )
                probabilities[test_idx] = fold_probabilities
                metrics = classification_metrics(scientific_fold.y_test if scientific_fold is not None else y.iloc[test_idx], fold_probabilities)
                if operating_objective:
                    inner_table = pd.DataFrame(cached["operating_inner_predictions"])
                    frozen = freeze_inner_oof_threshold(inner_table, permitted_outer_train_indices=train_idx,
                                                         reserved_outer_test_indices=test_idx, objective=operating_objective)
                    evidence = operating_evidence(frozen, inner_table, scientific_fold.y_test, fold_probabilities)
                    metrics.update(_operating_metrics(evidence))
                    operating_records.extend(dict(row, outer_fold=fold) for row in evidence["operating_inner_predictions"])
                records.append(
                    {
                        "fold": fold,
                        **metrics,
                        **{k:v for k,v in cached["metrics"].items() if k.startswith(("train_","weight_","gap_","population_"))},
                        "spectral_treatment":cached.get("params",{}).get("spectral_treatment","legacy"),
                        "population_treatment":cached.get("params",{}).get("population_treatment","legacy"),
                        "selected_params":cached.get("params",{}),
                        "n_train_before_qa": original_train_count,
                        "n_train": len(train_idx),
                        "n_test": len(test_idx),
                        "resumed": True,
                        **({"label_threshold_ppm": scientific_fold.label_threshold_ppm,
                            "group_overlap": 0,
                            "n_groups_train": scientific_fold.n_groups_train,
                            "n_groups_test": scientific_fold.n_groups_test}
                           if scientific_fold is not None else {}),
                    }
                )
                print(
                    f"      Fold {fold}/{folds} ↻ reutilizado | "
                    f"ROC-AUC={metrics.get('roc_auc', float('nan')):.4f} | "
                    f"AP={metrics['average_precision']:.4f}"
                )
                continue
            spinner = Spinner(
                f"{label} · fold {fold}/{folds} · preparando"
            ).start()
            try:
                x_train = x.iloc[train_idx]
                y_train = (
                    pd.Series(
                        (np.asarray(lithium_values, dtype=float)[train_idx]
                         >= scientific_fold.label_threshold_ppm).astype(int), index=x_train.index
                    )
                    if scientific_fold is not None else y.iloc[train_idx]
                )
                if np.unique(y_train).size != 2:
                    raise ValueError("QA eligible TRAIN has one binary class")
                x_test = x.iloc[test_idx]
                y_test = (
                    pd.Series(scientific_fold.y_test)
                    if scientific_fold is not None else y.iloc[test_idx]
                )
                groups_train = (
                    groups.iloc[train_idx]
                    if groups is not None
                    else None
                )
                local_context=restrict_context(data.row_context,x_train)
                treatment_kwargs={"row_context":local_context} if local_context is not None else {}
                params: dict = {}
                if optimize:
                    if scientific_fold is not None:
                        if groups_train is None or groups_train.nunique() < inner_folds:
                            raise ValueError("Insufficient spatial groups for inner CV.")
                        inner_splits = list(GroupKFold(n_splits=inner_folds).split(
                            x_train, groups=groups_train,
                        ))
                    else:
                        inner_splits = _materialize_splits(
                            x_train, y_train, groups_train, inner_folds, seed + fold,
                        )
                    def factory(candidate: dict):
                        return create_model(
                            algorithm,
                            device,
                            seed,
                            candidate,
                            calibrated=False,
                            **treatment_kwargs,
                        )
                    def progress(done: int, total: int) -> None:
                        spinner.update(
                            f"{label} · fold {fold}/{folds} · "
                            f"Optuna {done}/{total}"
                        )
                    params = optimize_classifier_with_optuna(
                        factory,
                        parameter_space,
                        x_train,
                        y_train,
                        inner_splits,
                        n_trials=trials,
                        device=device,
                        groups=groups_train if split_groups is not None else None,
                        random_seed=seed + fold,
                        progress_callback=progress,
                        storage_path=(
                            checkpoint.root
                            / f"optuna_fold_{fold:02d}.db"
                            if checkpoint
                            else None
                        ),
                        study_name=checkpoint.study_name(f"{algorithm}_fold_{fold:02d}") if checkpoint else f"{algorithm}_fold_{fold:02d}",
                        pruning_enabled=bool(
                            pruning.get("enabled", True)
                        ),
                        startup_trials=int(
                            pruning.get("startup_trials", 3)
                        ),
                        warmup_folds=int(pruning.get("warmup_folds", 2)),
                        lithium_values=(
                            np.asarray(lithium_values, dtype=float)[train_idx]
                            if scientific_fold is not None else None
                        ),
                        label_quantile=label_quantile,
                        fixed_threshold_ppm=fixed_threshold_ppm,
                        **({"targeted_startup":True,"row_context":local_context} if local_context is not None else {}),
                    )
                operating = None
                if operating_objective:
                    spinner.update(f"{label} - fold {fold}/{folds} - umbral interno")
                    frozen, inner_table = learn_operating_policy(
                        x_train, y_train, groups_train, row_indices=train_idx, reserved_indices=test_idx,
                        n_splits=inner_folds, objective=operating_objective,
                        fit=lambda a,b,c: fit_policy(algorithm, device, seed, params, a,b,c,inner_folds,calibration_mode,**treatment_kwargs))
                spinner.update(
                    f"{label} · fold {fold}/{folds} · ajustando"
                )
                if calibration_mode == 'spatial_sigmoid':
                    from lithiumscope.model_2.training.calibration.policy import (
                        fit_spatially_calibrated,
                    )
                    estimator = fit_spatially_calibrated(
                        algorithm, device, seed, params, x_train, y_train,
                        groups_train, inner_folds, **treatment_kwargs,
                    )
                else:
                    estimator = _fit_estimator(
                        algorithm, device, seed, params, x_train, y_train,
                        groups_train, inner_folds,
                        strict_spatial=scientific_fold is not None, **treatment_kwargs,
                    )
                fold_probabilities = estimator.predict_proba(
                    x_test
                )[:, 1]
                probabilities[test_idx] = fold_probabilities
                metrics = classification_metrics(
                    y_test.to_numpy(),
                    fold_probabilities,
                )
                train_scores = estimator.predict_proba(x_train)[:, 1]
                train_metrics = classification_metrics(y_train, train_scores)
                metrics.update({f"train_{key}": value for key,value in train_metrics.items()})
                if local_context is not None:
                    fit_record=fitted_population_evidence(estimator)["fitted_estimators"][0]
                    metrics.update(population_treatment=params["population_treatment"],
                        weight_effective_rows=fit_record["effective_sample_size"],weight_dominant_group=fit_record["dominant_group_weight_share"],
                        weight_min=fit_record["weight_min"],weight_max=fit_record["weight_max"],
                        gap_roc_auc=train_metrics["roc_auc"]-metrics["roc_auc"],
                        gap_average_precision=train_metrics["average_precision"]-metrics["average_precision"])
                if operating_objective:
                    operating = operating_evidence(frozen, inner_table, y_test, fold_probabilities)
                    metrics.update(_operating_metrics(operating))
                    operating_records.extend(dict(row, outer_fold=fold) for row in operating["operating_inner_predictions"])
                records.append(
                    {
                        "fold": fold,
                        **metrics,
                        "n_train": len(train_idx),
                        "n_test": len(test_idx),
                        "n_train_before_qa": original_train_count,
                        "spectral_treatment":params.get("spectral_treatment","legacy"),
                        "population_treatment":params.get("population_treatment","legacy"),
                        "selected_params":params,
                        "resumed": False,
                        **({"label_threshold_ppm": scientific_fold.label_threshold_ppm,
                            "group_overlap": 0,
                            "n_groups_train": scientific_fold.n_groups_train,
                            "n_groups_test": scientific_fold.n_groups_test}
                           if scientific_fold is not None else {}),
                    }
                )
                if checkpoint:
                    checkpoint.save_fold(
                        fold,
                        test_idx,
                        fold_probabilities,
                        metrics,
                        params=params,
                        **({'operating_inner_predictions': operating['operating_inner_predictions']} if operating else {}),
                    )
                spinner.succeed(
                    f"{label} · fold {fold}/{folds} | "
                    f"ROC-AUC={metrics.get('roc_auc', float('nan')):.4f} | "
                    f"AP={metrics['average_precision']:.4f} | "
                    f"F1={metrics['f1']:.4f}" +
                    (f" | {params['population_treatment']}/{params['spectral_treatment']} | gap={metrics['gap_roc_auc']:+.4f}" if local_context is not None else "")
                )
            except BaseException:
                spinner.fail(
                    f"{label} · fold {fold}/{folds} interrumpido"
                )
                raise

def _operating_metrics(evidence):
    return {
        "operating_threshold": evidence["operating_threshold"],
        "operating_inner_objective": evidence["operating_inner_objective"],
        "operating_inner_count": evidence["operating_inner_count"],
        "operating_inner_rows_sha256": evidence["operating_inner_rows_sha256"],
        **{f"operating_test_{key}": value for key,value in evidence["operating_outer_metrics"].items()},
    }
