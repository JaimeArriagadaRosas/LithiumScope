"""Fixed-parameter spatial repeatability and synthetic physical sensitivity."""
from __future__ import annotations

from dataclasses import asdict, replace
from pathlib import Path

import numpy as np
import pandas as pd

from lithiumscope.core.execution.checkpoints import FoldCheckpointStore
from lithiumscope.core.reproducibility.checkpoint_identity import evaluation_identity
from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics
from lithiumscope.model_1.diagnostics.robustness import SCENARIOS, SEED_OFFSETS, evaluate_stress
from lithiumscope.model_1.fine_tuning.configuration.contracts import FAMILIES, POLICY, EFFECTIVE_CONFIG
from lithiumscope.model_1.fine_tuning.extrapolation.protocol import VARIANT
from lithiumscope.model_1.fine_tuning.execution.optimization import exclusive_study
from lithiumscope.model_1.fine_tuning.execution.spatial_protocol import outer_train_views
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.model_1.fine_tuning.execution.execution_support import refinement_stage, progress

SEEDS = tuple(EFFECTIVE_CONFIG["robustness"]["seeds"])
REPRO_TOL = EFFECTIVE_CONFIG["robustness"]["reproduction_tolerance"]


def robustness_contract():
    return {"version": "fixed_parameter_spatial_robustness_v1", "seeds": list(SEEDS),
            "ridge_repeat_seed": 42, "ridge_deterministic": True,
            "additional_fits_max": (len(FAMILIES) * len(SEEDS) + 1) * POLICY.outer_folds,
            "stress_scenarios": {k: list(v) for k, v in SCENARIOS.items()},
            "stress_seed_offsets": list(SEED_OFFSETS), "reproduction_atol": REPRO_TOL,
            "reproduction_rtol": REPRO_TOL, "reoptimize": False,
            "stress_calibrated": False, "physical_tolerance_certified": False,
            "independent_holdout": False, "promotion": False}


def _parameters(name, result, reports):
    if name == VARIANT:
        return {str(int(row.fold)): {"target": row.target, "alpha": float(row.alpha)}
                for row in result.fold_table.itertuples()}
    return {str(row["outer_fold"]): dict(row["best_params"]) for row in reports[name]}


def _fit(name, view, schema, device, params, seed):
    if name == VARIANT:
        from lithiumscope.model_1.fine_tuning.extrapolation.estimator import fit_chemical_ridge
        return fit_chemical_ridge(view.x, view.y, params["target"], params["alpha"])
    from lithiumscope.model_1.training.factory import build_pipeline
    from lithiumscope.model_1.training.preprocessing.spatial_tabnet import fit_regression_estimator
    family = name.removesuffix("__refinement_v1")
    estimator = build_pipeline(family, device, seed, schema, params, target_transform="identity")
    fit_regression_estimator(estimator, view.x, view.y, view.groups)
    return estimator


class PhysicalPredictor:
    """Convert invalid predictions to the existing stress evaluator's failure state."""
    def __init__(self, model):
        self.model = model

    def predict(self, x):
        try:
            pred = np.asarray(self.model.predict(x), float)
        except FloatingPointError as exc:
            raise ValueError("Nonfinite stress prediction") from exc
        if pred.shape != (len(x),) or not np.isfinite(pred).all() or (pred < 0).any():
            raise ValueError("Invalid physical prediction")
        return pred


def _stress_keys(rows, fold):
    expected = {(name, magnitude, POLICY.seed + 10000 + fold * 100 + offset)
                for name, magnitudes in SCENARIOS.items() for magnitude in magnitudes
                for offset in SEED_OFFSETS}
    keys = {(r["scenario"], r["magnitude"], r["seed"]) for r in rows}
    if len(rows) != len(expected) or keys != expected or any(r["fold"] != fold for r in rows):
        raise ValueError("Incomplete physical sensitivity evidence")


def _repeat(prepared, views, splits, name, result, params, device, root, seed):
    identity = evaluation_identity(
        root, x=prepared.x, y=prepared.y, groups=prepared.groups, splits=splits,
        model_group="model_1", policy={"robustness": robustness_contract(), "variant": name,
                                      "seed": seed, "parameters": params, "device": asdict(device),
                                      "schema": asdict(prepared.schema),
                                      "original_oof": result.predictions.tolist()})
    store_name = f"{name}__seed_{seed}"
    oof = np.full(len(prepared.y), np.nan)
    folds, stresses, repeat_rows = [], [], []
    with exclusive_study(root / store_name):
        store = FoldCheckpointStore(root, store_name, identity=identity)
        for view, (_, test) in zip(views, splits, strict=True):
            fold = view.fold
            cached = store.load_fold(fold, test)
            intent = store.artifact_path(f"fold_{fold:02d}.intent.json")
            if cached is None:
                if intent.exists() or store.fold_path(fold).exists():
                    raise ValueError("Unresolved robustness fit; manual reconciliation required")
                write_json(intent, {"fold": fold, "seed": seed, "params": params[str(fold)]})
                estimator = PhysicalPredictor(_fit(name, view, prepared.schema, device,
                                                    params[str(fold)], seed))
                pred = estimator.predict(prepared.x.iloc[test])
                rows = (evaluate_stress(estimator, prepared.x.iloc[test], prepared.y.iloc[test],
                                        pred, prepared.schema, fold=fold, seed=POLICY.seed)
                        if seed == POLICY.seed else [])
                store.save_fold(fold, test, pred, regression_metrics(prepared.y.iloc[test], pred).to_dict(),
                                stress=rows, params=params[str(fold)])
            else:
                pred, rows = np.asarray(cached["predictions"], float), cached["stress"]
                if cached["params"] != params[str(fold)]:
                    raise ValueError("Robustness parameters differ")
            if not np.isfinite(pred).all() or (pred < 0).any():
                raise ValueError("Invalid robustness prediction")
            if seed == POLICY.seed:
                _stress_keys(rows, fold)
            elif rows:
                raise ValueError("Unexpected repeated physical scenarios")
            base = result.predictions[test]
            diff = np.abs(pred - base)
            repeat_rows.append({"variant_id": name, "seed": seed, "fold": fold,
                                "max_abs_shift_ppm": float(diff.max()),
                                "mean_abs_shift_ppm": float(diff.mean()),
                                "reproduces_original": bool(np.allclose(pred, base, rtol=REPRO_TOL, atol=REPRO_TOL))})
            oof[test] = pred
            folds.append({"fold": fold, **regression_metrics(prepared.y.iloc[test], pred).to_dict()})
            stresses.extend({**r, "variant_id": name, "model_seed": seed} for r in rows)
            progress(f"[{'RECUPERADO' if cached is not None else 'OK'}] robustez | {name} | semilla {seed} | fold {fold}")
    repeated = replace(result, predictions=oof, fold_table=pd.DataFrame(folds),
                       overall_metrics=regression_metrics(prepared.y, oof).to_dict())
    return repeated, stresses, repeat_rows


def evaluate_robustness(prepared, reference, results, reports, device, root):
    """Only fixed fold-local parameters; no reoptimization or alternative partition."""
    expected = {family + "__refinement_v1" for family in FAMILIES} | {VARIANT}
    if set(results) != expected or set(reports) != expected - {VARIANT}:
        raise ValueError("Incomplete robustness candidate set")
    views = outer_train_views(prepared.x, prepared.y, prepared.groups, reference)
    splits = prepared.outer_splits
    assignment = reference.outer_fold.to_numpy()
    if len(splits) != len(views) or any(
            not (np.array_equal(tr, np.flatnonzero(assignment != i))
                 and np.array_equal(te, np.flatnonzero(assignment == i)))
            for i, (tr, te) in enumerate(splits, 1)):
        raise ValueError("Robustness partition differs")
    repeated = {seed: {} for seed in SEEDS}
    stresses, shifts = [], []
    for name, result in results.items():
        params = _parameters(name, result, reports)
        if set(params) != {str(v.fold) for v in views}:
            raise ValueError("Incomplete fixed fold parameters")
        for seed in ((POLICY.seed,) if name == VARIANT else SEEDS):
            family = "chemical_ridge" if name == VARIANT else name.removesuffix("__refinement_v1")
            with refinement_stage(prepared.x, prepared.schema, family, stage=f"robustness_seed_{seed}",
                                  inner_fits=0, outer_fits=len(splits)):
                item, rows, movement = _repeat(prepared, views, splits, name, result, params, device, root, seed)
            repeated[seed][name] = item
            stresses.extend(rows)
            shifts.extend(movement)
    return repeated, pd.DataFrame(stresses), pd.DataFrame(shifts)
