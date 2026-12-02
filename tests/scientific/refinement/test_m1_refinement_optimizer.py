from dataclasses import replace

import numpy as np
import pandas as pd
import pytest

from lithiumscope.model_1.fine_tuning.configuration.contracts import POLICY
from lithiumscope.model_1.fine_tuning.execution.optimization import optimize_outer_train, exclusive_study
from lithiumscope.model_1.fine_tuning.execution.spatial_protocol import outer_train_views
from lithiumscope.model_1.training.preprocessing.tabular import FeatureSchema
from lithiumscope.resources.detection.device import DeviceInfo


def test_outer_train_views_are_isolated():
    x = pd.DataFrame({"x": np.arange(12.)})
    y = pd.Series(np.arange(12.))
    groups = pd.Series(np.repeat(["a", "b", "c", "d", "e", "f"], 2))
    ref = pd.DataFrame({"row_position": np.arange(12), "spatial_group": groups,
                        "Li_icpms_real": y, "outer_fold": np.repeat([1, 2, 3], 4)})
    views = outer_train_views(x, y, groups, ref, replace(POLICY, outer_folds=3))
    for view in views:
        assert len(view.x) == 8
        assert not set(view.x.index) & set(ref.index[ref.outer_fold.eq(view.fold)])
    ref.loc[0, "outer_fold"] = 2
    with pytest.raises(ValueError, match="Spatial leakage"):
        outer_train_views(x, y, groups, ref, replace(POLICY, outer_folds=3))


def test_sqlite_refinement_resumes_and_rejects_changed_center(tmp_path, monkeypatch):
    pytest.importorskip("optuna")
    from sklearn.dummy import DummyRegressor
    from lithiumscope.model_1.training import factory

    x = pd.DataFrame({"x": np.arange(12.)})
    y = pd.Series(np.arange(12.))
    g = pd.Series(np.repeat(["a", "b", "c", "d"], 3))
    calls = []

    class Model(DummyRegressor):
        def fit(self, X, y, **kwargs):
            calls.append(set(X.index))
            return super().fit(X, y, **kwargs)

    monkeypatch.setattr(factory, "build_pipeline", lambda *a, **k: Model(strategy="median"))
    center = {"n_estimators": 350, "max_depth": 12, "min_samples_split": 4,
              "min_samples_leaf": 2, "max_features": "sqrt", "treatment_policy": "nonnegative"}
    kwargs = {"fold": 1, "storage_path": tmp_path / "refinement_random_forest_fold_01.db",
              "policy": replace(POLICY, inner_folds=2, trials_per_outer_fold=2)}
    device = DeviceInfo("cpu", "CPU", 1, False, False, False)
    args = ("random_forest", x, y, g, FeatureSchema(["x"], []), device)
    first = optimize_outer_train(*args, center, **kwargs)
    assert first["attempted"] == first["complete_valid"] == 2
    assert len(calls) == 4
    assert len(first["best_inner_components"]) == 2
    assert all(len(indices) == 6 for indices in calls)
    assert optimize_outer_train(*args, center, **kwargs)["best_params"] == first["best_params"]
    assert len(calls) == 4
    with pytest.raises(ValueError, match="contract mismatch"):
        optimize_outer_train(*args, {**center, "max_depth": 13}, **kwargs)
    assert len(calls) == 4


def test_concurrent_study_lock(tmp_path):
    path = tmp_path / "study.db"
    with exclusive_study(path):
        import json
        import os
        assert json.loads(path.with_name("study.db.lock").read_text())["pid"] == os.getpid()
        with pytest.raises(RuntimeError, match="locked"):
            with exclusive_study(path):
                pytest.fail("Concurrent writer")
    assert not path.with_name("study.db.lock").exists()


def test_completed_study_never_replenishes_missing_trials():
    from types import SimpleNamespace
    from lithiumscope.model_1.fine_tuning.execution.optimization import completed_study_report
    from lithiumscope.core.scientific.optimization.optuna_contract import summarize_study

    contract = {"direction": "minimize", "planned_attempts": 2, "expected_inner_folds": 2}
    class Study:
        study_name = "test"
        direction = SimpleNamespace(name="MINIMIZE")
        user_attrs = {"evaluation_contract": contract}
        def get_trials(self, **kwargs):
            return []
        def optimize(self, *args, **kwargs):
            pytest.fail("Completed study must never fit")
    assert summarize_study(Study(), contract)["attempted"] == 0
    with pytest.raises(ValueError, match="Incomplete completed"):
        completed_study_report(Study(), contract)
