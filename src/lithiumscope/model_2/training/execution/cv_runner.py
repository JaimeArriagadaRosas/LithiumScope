from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import time

import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold

from lithiumscope.core.execution.checkpoints import FoldCheckpointStore
from lithiumscope.core.reproducibility.checkpoint_identity import evaluation_identity
from lithiumscope.resources.detection.device import DeviceInfo
from lithiumscope.core.logging.session import get_logger
from lithiumscope.core.scientific.evaluation.scientific_checks import assert_partition_coverage, assert_oof_complete
from lithiumscope.core.scientific.evaluation.classification_metrics import classification_metrics
from lithiumscope.model_2.validation.spatial import ScientificFold
from lithiumscope.model_2.training.factory import (
    create_model,
    get_algorithm,
    get_label,
)
from lithiumscope.model_2.training.optimization.optimizer import (
    optimize_classifier_with_optuna,
)
from lithiumscope.model_2.training.optimization.search_policy import parameter_space_for
from lithiumscope.runtime.console_status import Spinner

logger = get_logger("model_2.cv_runner")


@dataclass
class ClassificationCVResult:
    algorithm: str
    label: str
    probabilities: np.ndarray
    fold_table: pd.DataFrame
    overall_metrics: dict[str, float]
    elapsed_seconds: float
    final_params: dict
    inner_operating_predictions: pd.DataFrame | None = None


def run_classification_cv(
    x: pd.DataFrame,
    y: pd.Series,
    algorithm: str,
    device: DeviceInfo,
    seed: int,
    folds: int,
    groups: pd.Series | None = None,
    checkpoint_root: Path | None = None,
    optimization: dict | None = None,
    inner_folds: int = 3,
    scientific_folds: list[ScientificFold] | None = None,
    lithium_values=None,
    label_quantile: float = 0.75,
    fixed_threshold_ppm: float | None = None,
    quality_training_mask: np.ndarray | None = None,
    row_context: tuple | None = None,
) -> ClassificationCVResult:
    from lithiumscope.model_2.training.preprocessing.contracts import eligible_positions
    eligible_positions(quality_training_mask,len(x))
    if quality_training_mask is not None:
        quality_training_mask = np.asarray(quality_training_mask)
    if scientific_folds is not None:
        if lithium_values is None or groups is None:
            raise ValueError("Scientific CV requires Li values and spatial groups.")
        split_groups = groups
        splitter = None
    else:
        splitter, split_groups = _splitter(
            y, groups, folds, seed, announce=False,
        )
    probabilities = np.full(len(y), np.nan, dtype=float)
    records: list[dict] = []
    operating_records: list[dict] = []
    started = time.perf_counter()
    label = get_label(algorithm)
    spec = get_algorithm(algorithm)

    optimization = optimization or {}
    from lithiumscope.model_2.training.preprocessing.population_treatment import PROFILE,restrict_context
    targeted=optimization.get("treatment_search_profile")==PROFILE
    if targeted and (row_context is None or scientific_folds is None):
        raise ValueError("Targeted M2 requires aligned prepared row identities and scientific folds")
    row_context=restrict_context(row_context,x) if targeted else None
    from lithiumscope.model_2.training.calibration.policy import calibration_policy
    calibration_mode = calibration_policy(optimization)
    operating_objective = optimization.get('operating_threshold_objective')
    if operating_objective and scientific_folds is None:
        raise ValueError('Train-only operating policy requires scientific spatial folds')
    parameter_space = parameter_space_for(algorithm, spec, optimization)
    optimize = bool(optimization.get("enabled", False))
    if optimization.get("treatment_search_profile","legacy")!="legacy" and (
            not optimize or scientific_folds is None or x.shape[1]!=170):
        raise ValueError("Spectral treatment search requires Optuna and verified spatial V4 data")
    trials = int(
        optimization.get("per_algorithm_trials", {}).get(
            algorithm,
            optimization.get("n_trials", 8),
        )
    )
    pruning = optimization.get("pruning", {})
    logger.info("M2 classification CV started: %s", algorithm)
    if not targeted:
        print(f"\n  ▶ {label}")

    split_iter = (
        [(f.train_idx, f.test_idx) for f in scientific_folds]
        if scientific_folds is not None else (
            splitter.split(x, y, split_groups)
            if split_groups is not None else splitter.split(x, y)
        )
    )
    split_iter = list(split_iter)
    assert_partition_coverage(split_iter, len(y))
    if scientific_folds is not None:
        from lithiumscope.model_2.validation.spatial import scientific_labels
        if not np.array_equal(scientific_labels(scientific_folds, len(y)), np.asarray(y)):
            raise ValueError('OOF labels differ from fold protocol')
    checkpoint = None
    if checkpoint_root is not None:
        identity=evaluation_identity(checkpoint_root,model_group="model_2",x=x,y=y,groups=groups,splits=split_iter,
            policy={"algorithm":algorithm,"device":device,"seed":seed,"folds":folds,
                    "inner_folds":inner_folds,"optimization":optimization,"label_quantile":label_quantile,
                    "fixed_threshold_ppm":fixed_threshold_ppm},
            extra={"lithium":None if lithium_values is None else np.asarray(lithium_values).tolist(),
                   "quality_mask":None if quality_training_mask is None else quality_training_mask.tolist(),
                   "scientific_thresholds":None if scientific_folds is None else [f.label_threshold_ppm for f in scientific_folds],
                   **({"row_context":row_context,"final_search":"winner_only"} if targeted else {})})
        checkpoint=FoldCheckpointStore(checkpoint_root,algorithm,identity=identity)
    evaluate_outer_folds(
        OuterFoldData(x, y, groups, lithium_values, quality_training_mask, row_context),
        OuterFoldPartition(folds, scientific_folds, split_groups, split_iter),
        OuterFoldOptions(algorithm, device, fixed_threshold_ppm, inner_folds, label, label_quantile,
                         optimize, pruning, seed, spec, trials, parameter_space, calibration_mode, operating_objective,
                         optimization.get("refinement_policy")),
        OuterFoldEvidence(probabilities, records, operating_records), checkpoint,
    )

    assert_oof_complete(probabilities, len(y))
    final_indices = eligible_positions(quality_training_mask,len(y))
    final_x = x.iloc[final_indices]
    final_y = y.iloc[final_indices]
    final_groups = (
        groups.iloc[final_indices] if groups is not None else None
    )
    overall = classification_metrics(
        y.to_numpy(),
        probabilities,
    )
    fold_table = pd.DataFrame(records)

    algorithm_cache = (
        checkpoint.load_algorithm()
        if checkpoint
        else None
    )
    if algorithm_cache is not None:
        final_params = dict(
            algorithm_cache.get("final_params", {})
        )
        previous_elapsed = float(
            algorithm_cache.get("elapsed_seconds", 0.0)
        )
    else:
        final_params: dict = {}
        if optimize and not targeted:
            spinner = Spinner(
                f"{label} · optimización final"
            ).start()
            try:
                if scientific_folds is not None:
                    if final_groups is None or final_groups.nunique() < inner_folds:
                        raise ValueError("Insufficient groups for final parameter search.")
                    final_splits = list(GroupKFold(n_splits=inner_folds).split(
                        final_x, groups=final_groups,
                    ))
                else:
                    final_splits = _materialize_splits(
                        final_x, final_y, final_groups, inner_folds, seed + 5000,
                    )

                def final_factory(candidate: dict):
                    return create_model(
                        algorithm,
                        device,
                        seed,
                        candidate,
                        calibrated=False,
                    )

                def final_progress(done: int, total: int) -> None:
                    spinner.update(
                        f"{label} · optimización final "
                        f"{done}/{total}"
                    )

                final_params = optimize_classifier_with_optuna(
                    final_factory,
                    parameter_space,
                    final_x,
                    final_y,
                    final_splits,
                    n_trials=trials,
                    device=device,
                    groups=final_groups if split_groups is not None else None,
                    random_seed=seed + 5000,
                    progress_callback=final_progress,
                    storage_path=(
                        checkpoint.artifact_path("optuna_final.db")
                        if checkpoint
                        else None
                    ),
                    study_name=checkpoint.study_name(f"{algorithm}_final") if checkpoint else f"{algorithm}_final",
                    pruning_enabled=bool(
                        pruning.get("enabled", True)
                    ),
                    startup_trials=int(
                        pruning.get("startup_trials", 3)
                    ),
                    warmup_folds=int(pruning.get("warmup_folds", 2)),
                    lithium_values=(
                        np.asarray(lithium_values, dtype=float)[final_indices]
                        if scientific_folds is not None else None
                    ),
                    label_quantile=label_quantile,
                    fixed_threshold_ppm=fixed_threshold_ppm,
                )
                spinner.succeed(
                    f"{label} · hiperparámetros finales listos"
                )
            except BaseException:
                spinner.fail(
                    f"{label} · optimización final interrumpida"
                )
                raise
        previous_elapsed = 0.0

    if not targeted and optimization.get("treatment_search_profile","legacy")!="legacy" and "spectral_treatment" not in final_params:
        raise ValueError("Missing selected spectral treatment in final Optuna parameters")
    elapsed = (
        previous_elapsed
        + (time.perf_counter() - started)
    )
    if checkpoint and algorithm_cache is None:
        checkpoint.save_algorithm(
            {
                "algorithm": algorithm,
                "label": label,
                "final_params": final_params,
                "final_search_deferred":targeted,
                "overall_metrics": overall,
                "elapsed_seconds": elapsed,
            }
        )

    if targeted:
        print(f"  {label} | AUC={fold_table.roc_auc.mean():.4f} | AP={fold_table.average_precision.mean():.4f} | gap={fold_table.gap_roc_auc.mean():+.4f}",flush=True)
    logger.info("M2 classification CV completed: %s (%d folds)", algorithm, len(records))
    return ClassificationCVResult(
        algorithm=algorithm,
        label=label,
        probabilities=probabilities,
        fold_table=fold_table,
        overall_metrics=overall,
        elapsed_seconds=elapsed,
        final_params=final_params,
        inner_operating_predictions=pd.DataFrame(operating_records) if operating_records else None,
    )

from lithiumscope.model_2.training.execution.fold_utilities import _splitter, _materialize_splits

from lithiumscope.model_2.training.execution.outer_folds import evaluate_outer_folds
from lithiumscope.model_2.training.execution.cv_contracts import OuterFoldData, OuterFoldPartition, OuterFoldOptions, OuterFoldEvidence
