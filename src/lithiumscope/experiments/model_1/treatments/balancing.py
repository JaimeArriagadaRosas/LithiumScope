"""TRAIN-only selection, preserving tails, geology, sources and spatial coverage."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

REFERENCE_ROWS = 3420
OASIS_ROWS = 681
MIN_COHORT_ROWS = 3 * OASIS_ROWS


@dataclass(frozen=True)
class BalanceArm:
    name: str
    cohort_target: int | None = None
    regime: str | None = None
    correction: bool = False


ARMS = (BalanceArm("control"), *(BalanceArm(f"balanced_{n}",cohort_target=n)
        for n in (3000,2700,2400,MIN_COHORT_ROWS)),
        BalanceArm("experts_quantiles",regime="quantiles"),
        BalanceArm("experts_fixed",regime="fixed"))


def balanced_positions(x,y,groups,sources,cohort_target,seed):
    if not MIN_COHORT_ROWS <= cohort_target <= REFERENCE_ROWS:
        raise ValueError("Cohort-equivalent minimum violated")
    from lithiumscope.model_1.training.preprocessing.row_selection import representative_positions
    target = max(1, int(np.ceil(len(x) * cohort_target / REFERENCE_ROWS)))
    return representative_positions(x, y, groups, sources, target, seed,
                                    bands=(5.,20.,50.,100.,696.,1000.), protect_above=100.)
