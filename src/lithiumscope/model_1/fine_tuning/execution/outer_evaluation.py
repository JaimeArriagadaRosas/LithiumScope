"""Evaluate one refined family on the unchanged outer development partition."""
from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd

from lithiumscope.core.execution.checkpoints import FoldCheckpointStore
from lithiumscope.core.logging.context import scientific_log_context
from lithiumscope.core.reproducibility.checkpoint_identity import evaluation_identity
from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics
from lithiumscope.core.scientific.evaluation.candidate_evidence import verify_candidate
from lithiumscope.model_1.fine_tuning.configuration.contracts import FAMILIES, POLICY
from lithiumscope.model_1.fine_tuning.execution.optimization import exclusive_study, optimize_outer_train
from lithiumscope.model_1.fine_tuning.execution.spatial_protocol import outer_train_views
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.model_1.fine_tuning.execution.execution_support import progress, trial_progress


def _evaluate_fold(prepared, view, test, family, device, report, policy):
    from lithiumscope.model_1.training.factory import build_pipeline
    from lithiumscope.model_1.training.preprocessing.spatial_tabnet import fit_regression_estimator

    model = build_pipeline(family, device, policy.seed, prepared.schema,
                           report["best_params"], target_transform="identity")
    fit_regression_estimator(model, view.x, view.y, view.groups)
    x_test = prepared.x.iloc[test]
    if hasattr(model, "prediction_evidence"):
        predictions, projection = model.prediction_evidence(x_test)
    else:
        predictions, projection = model.predict(x_test), {}
    predictions = np.asarray(predictions, dtype=float)
    if predictions.shape != (len(test),) or not np.isfinite(predictions).all() or (predictions < 0).any():
        raise ValueError("Invalid physical outer predictions")
    return predictions, projection


def _verify_report(report, family, fold, policy):
    if (report["family"] != family or report["outer_fold"] != fold
            or report["scope"] != "outer_train_only"
            or report["outer_fit_performed"] is not False or report["promotion"] is not False
            or report["attempted"] != policy.trials_per_outer_fold
            or report["terminal"] != report["attempted"] or not report["complete_valid"]
            or report["evaluated_inner_folds"] > policy.inner_folds * policy.trials_per_outer_fold
            or len(report["best_inner_components"]) != policy.inner_folds):
        raise ValueError("Incomplete or incompatible optimization evidence")


def evaluate_family(prepared, reference, family, centers, device, directory, *,
                    policy=POLICY, progress_callback=None):
    """Call only from a verified phase-6 run; never perform a full-cohort fit."""
    from lithiumscope.model_1.training.execution.cv_runner import CVRunResult

    if family not in FAMILIES or set(centers) != {str(i) for i in range(1, policy.outer_folds + 1)}:
        raise ValueError("Incomplete family centers")
    directory = Path(directory)
    if directory.name != "checkpoints":
        raise ValueError("Expected dedicated refinement checkpoint root")
    views = outer_train_views(prepared.x, prepared.y, prepared.groups, reference, policy)
    assignment = reference.outer_fold.to_numpy()
    splits = [(np.flatnonzero(assignment != i), np.flatnonzero(assignment == i))
              for i in range(1, policy.outer_folds + 1)]
    if (prepared.validation_strategy != "group_kfold_spatial"
            or len(prepared.outer_splits) != len(splits)
            or any(not (np.array_equal(a, c) and np.array_equal(b, d))
                   for (a, b), (c, d) in zip(splits, prepared.outer_splits, strict=True))):
        raise ValueError("Prepared outer partition differs from verified allocation")
    variant = family + "__refinement_v1"
    identity = evaluation_identity(
        directory, x=prepared.x, y=prepared.y, groups=prepared.groups, splits=splits,
        model_group="model_1",
        policy={"refinement": policy.contract(), "family": family, "centers": centers,
                "device": asdict(device), "schema": asdict(prepared.schema),
                "stage": "outer_development_only"})
    started = perf_counter()
    oof = np.full(len(prepared.y), np.nan)
    rows, reports = [], []
    # Protect the family across both inner optimization and the outer fit.
    with exclusive_study(directory / variant):
        store = FoldCheckpointStore(directory, variant, identity=identity)
        for view, (_, test) in zip(views, splits, strict=True):
            fold = view.fold
            with scientific_log_context(algorithm=family, fold=fold, stage="refinement_outer"):
                progress(f"[ESPACIAL] {family} | fold {fold}/{policy.outer_folds}")
                def notify(done, total):
                    trial_progress(family, fold, done, total, protocol="ESPACIAL")
                    if progress_callback:
                        progress_callback(done, total)
                database = store.artifact_path(f"refinement_{family}_fold_{fold:02d}.db")
                intent = store.artifact_path(f"outer_fit_{fold:02d}.intent.json")
                cached = store.load_fold(fold, test)
                if cached is None and (store.fold_path(fold).exists() or intent.exists()):
                    raise ValueError("Unresolved or invalid outer fit evidence; manual reconciliation required")
                if cached is not None and not database.is_file():
                    raise ValueError("Missing optimization database for completed outer fold")
                report = optimize_outer_train(
                    family, view.x, view.y, view.groups, prepared.schema, device, centers[str(fold)],
                    fold=fold, storage_path=database, policy=policy, progress_callback=notify,
                    completed_only=cached is not None)
                _verify_report(report, family, fold, policy)
                selection = {"study_identity": report["contract"]["identity"],
                             "best_trial": report["best_trial"], "best_params": report["best_params"]}
                if cached is None:
                    # If interrupted after recording intent, do not silently spend another fit.
                    write_json(intent, selection)
                    predictions, projection = _evaluate_fold(prepared, view, test, family, device, report, policy)
                    metrics = regression_metrics(prepared.y.iloc[test], predictions).to_dict()
                    store.save_fold(fold, test, predictions, metrics, selection=selection,
                                    projection=projection)
                else:
                    if cached.get("selection") != selection:
                        raise ValueError("Outer checkpoint does not match the selected inner trial")
                    predictions = np.asarray(cached["predictions"], float)
                    projection = cached.get("projection", {})
                if not np.isfinite(predictions).all() or (predictions < 0).any():
                    raise ValueError("Invalid cached outer prediction")
                oof[test] = predictions
                metrics = regression_metrics(prepared.y.iloc[test], predictions).to_dict()
                rows.append({"fold": fold, **metrics, **projection, "n_train": len(view.y),
                             "n_test": len(test), "treatment_policy": report["best_params"]["treatment_policy"],
                             "best_inner_score": report["best_value"], "resumed": cached is not None})
                reports.append(report)
                progress(f"[{'RECUPERADO' if cached is not None else 'OK'}] {variant} | fold {fold} | RMSE={metrics['rmse']:.4f}")
        result = CVRunResult(family, f"{family} · refinamiento espacial", oof, pd.DataFrame(rows),
                             regression_metrics(prepared.y, oof).to_dict(), perf_counter() - started,
                             {}, variant_id=variant, outer_splits=splits)
        verify_candidate(result, oof, len(prepared.y), ("rmse", "mae", "r2"),
                         expected_folds=policy.outer_folds)
        write_json(store.root / "optimization_reports.json", reports)
    return result, reports
