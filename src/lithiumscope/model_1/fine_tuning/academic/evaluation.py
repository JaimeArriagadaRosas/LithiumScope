"""Independent academic outer evaluation with sealed, fold-level evidence."""
from __future__ import annotations

from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd

from lithiumscope.core.execution.checkpoints import FoldCheckpointStore
from lithiumscope.core.reproducibility.checkpoint_identity import evaluation_identity
from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics
from lithiumscope.core.logging.context import scientific_log_context
from lithiumscope.model_1.fine_tuning.academic.protocol import (
    SEED, FOLDS, TRIALS, academic_contract, random_splits, align_academic,
)
from lithiumscope.model_1.fine_tuning.academic.search import optimize_academic_train
from lithiumscope.model_1.fine_tuning.configuration.contracts import FAMILIES
from lithiumscope.model_1.fine_tuning.execution.optimization import exclusive_study
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.model_1.fine_tuning.execution.execution_support import progress


def _check_report(report, family, fold):
    if (report["family"] != family or report["outer_fold"] != fold
            or report["scope"] != "academic_outer_train_only"
            or report["spatial_centers_reused"] is not False or report["promotion"] is not False
            or report["attempted"] != TRIALS or report["terminal"] != TRIALS
            or not 0 < report["complete_valid"] == report["completed"] <= TRIALS
            or not FOLDS <= report["evaluated_inner_folds"] <= FOLDS * TRIALS
            or not np.isfinite(report["best_value"])
            or not isinstance(report["best_params"], dict)):
        raise ValueError("Incomplete academic optimization evidence")


def _fit_outer(data, family, device, train, test, params):
    from lithiumscope.model_1.training.factory import build_pipeline
    from lithiumscope.model_1.training.preprocessing.spatial_tabnet import fit_regression_estimator

    estimator = build_pipeline(family, device, SEED, data.schema, params, target_transform="identity")
    fit_regression_estimator(estimator, data.x.iloc[train], data.y.iloc[train], data.groups.iloc[train])
    return np.asarray(estimator.predict(data.x.iloc[test]), dtype=float)


def evaluate_academic_family(data, family, device, directory):
    if family not in FAMILIES:
        raise ValueError("Unsupported academic family")
    directory = Path(directory)
    if directory.name != "checkpoints":
        raise ValueError("Expected dedicated academic checkpoint root")
    splits = random_splits(data.x, data.y)
    if len(data.splits) != FOLDS or any(
            not (np.array_equal(tr, a) and np.array_equal(te, b))
            for (tr, te), (a, b) in zip(splits, data.splits, strict=True)):
        raise ValueError("Academic outer partition differs")
    variant = family + "__academic_v1"
    identity = evaluation_identity(directory, x=data.x, y=data.y, groups=data.groups, splits=splits,
                                   policy={"academic": academic_contract(), "family": family,
                                           "schema": asdict(data.schema), "device": asdict(device)},
                                   model_group="model_1")
    rows, metrics, reports = [], [], []
    with exclusive_study(directory / variant):
        store = FoldCheckpointStore(directory, variant, identity=identity)
        for fold, (tr, te) in enumerate(splits, 1):
            with scientific_log_context(algorithm=family, fold=fold, stage="academic_outer"):
                progress(f"[ACADEMICO] {family} | fold {fold}/{FOLDS}")
                database = store.artifact_path(f"academic_{family}_fold_{fold:02d}.db")
                intent = store.artifact_path(f"outer_fit_{fold:02d}.intent.json")
                cached = store.load_fold(fold, te)
                if cached is None and (intent.exists() or store.fold_path(fold).exists()):
                    raise ValueError("Unresolved academic outer fit; manual reconciliation required")
                if cached is not None and not database.is_file():
                    raise ValueError("Missing academic optimization database")
                report = optimize_academic_train(family, data.x.iloc[tr], data.y.iloc[tr],
                                                 data.groups.iloc[tr], data.schema, device,
                                                 fold=fold, storage_path=database,
                                                 completed_only=cached is not None)
                _check_report(report, family, fold)
                selection = {"study_identity": report["contract"]["identity"],
                             "best_trial": report["best_trial"], "best_params": report["best_params"]}
                if cached is None:
                    write_json(intent, selection)
                    prediction = _fit_outer(data, family, device, tr, te, report["best_params"])
                    if prediction.shape != (len(te),) or not np.isfinite(prediction).all() or (prediction < 0).any():
                        raise ValueError("Invalid academic outer predictions")
                    store.save_fold(fold, te, prediction,
                                    regression_metrics(data.y.iloc[te], prediction).to_dict(),
                                    selection=selection)
                else:
                    if cached.get("selection") != selection:
                        raise ValueError("Academic checkpoint selection differs")
                    prediction = np.asarray(cached["predictions"], float)
                if (prediction < 0).any():
                    raise ValueError("Negative academic predictions")
                scores = regression_metrics(data.y.iloc[te], prediction).to_dict()
                metrics.append({"family": family, "fold": fold, **scores,
                                "n_train": len(tr), "n_test": len(te),
                                "shared_spatial_groups": len(set(data.groups.iloc[tr]) & set(data.groups.iloc[te])),
                                "best_inner_rmse": report["best_value"],
                                "resumed": cached is not None})
                rows.append(pd.DataFrame({"row_id": data.x.index[te].astype(str), "fold": fold,
                                          "group": data.groups.iloc[te].to_numpy(),
                                          "truth": data.y.iloc[te].to_numpy(), "prediction": prediction}))
                reports.append(report)
                progress(f"[{'RECUPERADO' if cached is not None else 'OK'}] {variant} | fold {fold} | RMSE={scores['rmse']:.4f}")
        table = align_academic(pd.concat(rows, ignore_index=True), data.x, data.y, data.groups, splits)
        write_json(store.root / "optimization_reports.json", reports)
    return table, pd.DataFrame(metrics), reports
