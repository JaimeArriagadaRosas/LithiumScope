"""Resource planning and durable progress for the bounded refinement campaign."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import replace
import json
import logging
from time import monotonic

from lithiumscope.core.logging.context import scientific_log_context
from lithiumscope.resources.allocation.estimates import FitDemand, estimate_fit_demand
from lithiumscope.resources.manager import fit_workload_scope

logger = logging.getLogger("lithiumscope.model_1.fine_tuning")


def progress(message):
    logger.info("%s", message)
    print(message, flush=True)


def trial_progress(family, fold, done, total, *, protocol):
    if not 0 <= done <= total:
        raise ValueError("Invalid terminal-trial count")
    progress(f"[{protocol}] {family} | fold {fold} | trials terminados {done}/{total}")


def refinement_demand(x, schema, family, *, inner_fits, outer_fits):
    if inner_fits < 0 or outer_fits < 1:
        raise ValueError("Invalid refinement fit budget")
    if family == "chemical_ridge":
        from lithiumscope.model_1.fine_tuning.extrapolation.estimator import CHEMICAL_COLUMNS
        cols = list(CHEMICAL_COLUMNS)
        if not set(cols) <= set(x.columns):
            raise ValueError("Chemical resource schema differs")
        # Numeric predictors plus missingness indicators; planning estimate, not a hard cap.
        matrix = max(len(x) * len(cols) * 2 * 8, int(x[cols].memory_usage(index=True, deep=True).sum()))
        return FitDemand(family, len(x), len(cols), 2 * len(cols), matrix,
                         max(32 * 1024**2, matrix * 8), inner_fits, outer_fits)
    demand = estimate_fit_demand(x, family, folds=outer_fits, inner_folds=1,
                                 trials=1, optimize=False, categorical=schema.categorical)
    # Existing treatments can copy at most 25% of real TRAIN rows.
    return replace(demand, working_memory_estimate_bytes=(demand.working_memory_estimate_bytes * 5 + 3) // 4,
                   planned_inner_fits_upper_bound=inner_fits, planned_outer_fits=outer_fits)


@contextmanager
def refinement_stage(x, schema, family, *, stage, inner_fits, outer_fits):
    demand = refinement_demand(x, schema, family, inner_fits=inner_fits, outer_fits=outer_fits)
    started = monotonic()
    with scientific_log_context(algorithm=family, stage=stage):
        progress(f"[INICIO] {stage} | {family} | máximo {inner_fits} internos + {outer_fits} exteriores")
        try:
            with fit_workload_scope(demand) as plan:
                from dataclasses import asdict
                logger.info("REFINEMENT_RESOURCE_PLAN %s", json.dumps({
                    "demand": demand.to_dict(), "plan": asdict(plan), "estimate_is_hard_cap": False}))
                yield
        except BaseException as exc:
            progress(f"[INTERRUMPIDO] {stage} | {family} | {type(exc).__name__}")
            raise
        else:
            progress(f"[OK] {stage} | {family} | {monotonic() - started:.2f} s")
