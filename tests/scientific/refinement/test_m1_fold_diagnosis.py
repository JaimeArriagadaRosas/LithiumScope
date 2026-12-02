import numpy as np
import pandas as pd
import pytest

from lithiumscope.model_1.fine_tuning.diagnostics.fold_diagnostics import fold_support, error_tables, feature_shift
from lithiumscope.model_1.fine_tuning.reference_inputs.reference import align_oof


def reference():
    return pd.DataFrame({"row_position": [0, 1, 2, 3], "outer_fold": [1, 1, 2, 2],
                         "spatial_group": ["a", "a", "b", "b"],
                         "Li_icpms_real": [1., 2., 3., 1000.]},
                        index=pd.Index(["a1", "a2", "b1", "b2"], name="row_index"))


def test_fold_error_concentration_not_sample_concentration():
    ref = reference()
    table = ref.reset_index().assign(Li_icpms_predicted=[1., 1., 3., 10.])
    sheets = error_tables({"rf": table})
    folds = sheets["fold_metrics"].set_index("fold")
    assert folds.loc[2, "share_total_sse"] > .999
    assert folds.loc[2, "top_1_sse_share"] == 1.
    assert np.isclose(folds.share_total_sse.sum(), 1.)
    support = fold_support(ref)
    assert support.loc[support.scope.eq("test"), "n"].tolist() == [2, 2]


def test_identity_alignment_rejects_changed_fold_and_duplicate():
    ref = reference()
    oof = ref.reset_index().assign(Li_icpms_predicted=[1., 2., 3., 4.])
    assert align_oof(oof.iloc[::-1], ref).row_index.tolist() == list(ref.index)
    bad = oof.copy()
    bad.loc[0, "outer_fold"] = 2
    with pytest.raises(ValueError, match="partition"):
        align_oof(bad, ref)
    with pytest.raises(ValueError, match="identities"):
        align_oof(oof.iloc[[0, 0, 2, 3]], ref)


def test_feature_shift_reports_train_range_and_unseen_categories():
    snapshot = {"columns": ["numeric", "category"], "numeric": ["numeric"],
                "values": [[1., "a"], [2., "a"], [3., "b"], [10., "b"]]}
    report = feature_shift(reference(), snapshot)
    fold2 = report.loc[report.fold.eq(2)].set_index("feature")
    assert fold2.loc["numeric", "test_outside_train_range"] == 2
    assert fold2.loc["category", "test_unseen"] == 2
