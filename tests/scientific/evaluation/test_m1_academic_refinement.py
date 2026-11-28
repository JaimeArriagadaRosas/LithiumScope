import numpy as np
import pandas as pd
import pytest

from lithiumscope.model_1.fine_tuning.academic.protocol import (
    academic_contract, align_academic, random_splits,
)


def test_academic_contract_is_not_spatial_or_direct_comparison():
    contract = academic_contract()
    assert contract["rows"] == 3263
    assert contract["benchmark"]["rows"] == 681
    assert contract["benchmark"]["rmse_mean"] == 5.361
    assert contract["benchmark"]["r2_mean"] == .499
    assert contract["max_inner_fits"] == 1200
    assert contract["max_outer_fits"] == 15
    assert not contract["spatial_centers_reused"]
    assert not contract["direct_comparability"]
    assert not contract["release_eligible"]
    assert not contract["execution_authorized"]


def test_random_folds_are_row_disjoint_but_not_group_disjoint():
    x = pd.DataFrame({"x": np.arange(20.)})
    y = pd.Series(np.arange(20.))
    groups = pd.Series(["same"] * 20)
    splits = random_splits(x, y)
    assert len(splits) == 5
    assert all(not set(tr) & set(te) for tr, te in splits)
    assert all(set(groups.iloc[tr]) & set(groups.iloc[te]) for tr, te in splits)
    np.testing.assert_array_equal(np.sort(np.concatenate([te for _, te in splits])), np.arange(20))
    assert all(np.array_equal(te, other[1]) for (_, te), other in zip(splits, random_splits(x, y)))


def test_academic_oof_alignment_rejects_spatial_or_altered_fold_ids():
    x = pd.DataFrame({"x": np.arange(20.)})
    y = pd.Series(np.arange(20.))
    groups = pd.Series(["same"] * 20)
    splits = random_splits(x, y)
    fold = np.zeros(len(x), int)
    for i, (_, te) in enumerate(splits, 1):
        fold[te] = i
    table = pd.DataFrame({"row_id": x.index.astype(str), "fold": fold,
                          "group": groups, "truth": y, "prediction": y + 1.})
    assert align_academic(table.iloc[::-1], x, y, groups, splits).row_id.tolist() == list(x.index.astype(str))
    bad = table.copy()
    bad.loc[0, "fold"] = 99
    with pytest.raises(ValueError, match="partition"):
        align_academic(bad, x, y, groups, splits)
    with pytest.raises(ValueError, match="population"):
        align_academic(table.iloc[:-1], x, y, groups, splits)
