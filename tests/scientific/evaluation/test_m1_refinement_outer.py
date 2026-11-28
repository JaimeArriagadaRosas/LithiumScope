from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from lithiumscope.model_1.fine_tuning.contracts import POLICY
from lithiumscope.model_1.fine_tuning import outer_evaluation
from lithiumscope.model_1.fine_tuning.comparison import compare_refinements
from lithiumscope.model_1.training.preprocessing.tabular import FeatureSchema
from lithiumscope.resources.detection.device import DeviceInfo


def test_outer_evaluation_fits_only_train_and_resumes(tmp_path, monkeypatch):
    x = pd.DataFrame({"x": np.arange(12.)})
    y = pd.Series(np.arange(12.) + 1.)
    groups = pd.Series(np.repeat(["a", "b", "c", "d"], 3))
    assignment = np.repeat([1, 2], 6)
    ref = pd.DataFrame({"row_position": np.arange(12), "spatial_group": groups,
                        "Li_icpms_real": y, "outer_fold": assignment})
    splits = [(np.flatnonzero(assignment != i), np.flatnonzero(assignment == i)) for i in (1, 2)]
    data = SimpleNamespace(x=x, y=y, groups=groups, schema=FeatureSchema(["x"], []),
                           outer_splits=splits, validation_strategy="group_kfold_spatial")
    policy = replace(POLICY, outer_folds=2, inner_folds=2, trials_per_outer_fold=2)
    calls = []

    def search(family, x, y, groups, schema, device, center, *, fold, **kwargs):
        assert set(x.index) == set(ref.index[ref.outer_fold.ne(fold)])
        kwargs["storage_path"].touch()
        return {"family": family, "outer_fold": fold, "scope": "outer_train_only",
                "outer_fit_performed": False, "promotion": False, "attempted": 2, "terminal": 2,
                "complete_valid": 2, "evaluated_inner_folds": 4, "best_inner_components": [{}, {}],
                "contract": {"identity": str(fold)}, "best_trial": 0, "best_value": 1.,
                "best_params": {"treatment_policy": "nonnegative"}}

    def fit(prepared, view, test, family, device, report, policy):
        assert not set(view.x.index) & set(prepared.x.iloc[test].index)
        calls.append(view.fold)
        return prepared.x.iloc[test]["x"].to_numpy() + 1., {}

    monkeypatch.setattr(outer_evaluation, "optimize_outer_train", search)
    monkeypatch.setattr(outer_evaluation, "_evaluate_fold", fit)
    monkeypatch.setattr(outer_evaluation, "evaluation_identity", lambda *a, **k: "identity")
    args = (data, ref, "random_forest", {"1": {}, "2": {}},
            DeviceInfo("cpu", "CPU", 1, False, False, False), tmp_path / "checkpoints")
    result, reports = outer_evaluation.evaluate_family(*args, policy=policy)
    assert calls == [1, 2] and len(reports) == 2
    assert np.array_equal(result.predictions, y)
    assert result.final_params == {}
    result, _ = outer_evaluation.evaluate_family(*args, policy=policy)
    assert calls == [1, 2] and result.fold_table.resumed.all()
    database = tmp_path / "checkpoints/random_forest__refinement_v1/refinement_random_forest_fold_01.db"
    database.unlink()
    with pytest.raises(ValueError, match="Missing optimization database"):
        outer_evaluation.evaluate_family(*args, policy=policy)
    assert calls == [1, 2]
    database.touch()
    (tmp_path / "checkpoints/random_forest__refinement_v1/fold_01.json").write_text("{}")
    with pytest.raises(ValueError, match="Unresolved"):
        outer_evaluation.evaluate_family(*args, policy=policy)
    assert calls == [1, 2]


def test_comparison_rejects_incomplete_families():
    with pytest.raises(ValueError, match="All three"):
        compare_refinements(None, None, {}, {}, {})
