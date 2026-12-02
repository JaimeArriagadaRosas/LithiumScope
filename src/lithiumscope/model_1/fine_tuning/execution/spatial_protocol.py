"""Construct the only data view allowed to reach a phase-6 optimizer."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from lithiumscope.core.scientific.evaluation.scientific_checks import assert_group_isolation, assert_partition_coverage
from lithiumscope.model_1.fine_tuning.configuration.contracts import POLICY


@dataclass(frozen=True)
class OuterTrain:
    fold: int
    x: object
    y: object
    groups: object


def outer_train_views(x, y, groups, reference, policy=POLICY):
    """Match the verified phase-5 row identities and frozen spatial allocation."""
    if (groups is None or not x.index.is_unique or not x.index.equals(y.index)
            or not x.index.equals(groups.index) or groups.isna().any()
            or groups.astype(str).str.strip().eq("").any()):
        raise ValueError("Unaligned spatial cohort")
    if (not np.array_equal(x.index.astype(str), reference.index.astype(str))
            or not np.array_equal(np.arange(len(x)), reference.row_position)
            or not np.array_equal(groups.astype(str), reference.spatial_group.astype(str))
            or not np.allclose(y.to_numpy(float), reference.Li_icpms_real, atol=1e-8, rtol=0)):
        raise ValueError("Outer cohort does not match phase-5 evidence")
    if set(reference.outer_fold) != set(range(1, policy.outer_folds + 1)):
        raise ValueError("Unexpected frozen fold identities")
    assignment = reference.outer_fold.to_numpy()
    splits = [(np.flatnonzero(assignment != fold), np.flatnonzero(assignment == fold))
              for fold in range(1, policy.outer_folds + 1)]
    assert_partition_coverage(splits, len(x))
    for train, test in splits:
        assert_group_isolation(train, test, groups)
    return tuple(OuterTrain(i, x.iloc[tr].copy(), y.iloc[tr].copy(), groups.iloc[tr].copy())
                 for i, (tr, _) in enumerate(splits, 1))
