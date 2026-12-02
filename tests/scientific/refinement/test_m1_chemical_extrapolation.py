from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from lithiumscope.model_1.fine_tuning.configuration.contracts import POLICY
from lithiumscope.model_1.fine_tuning.extrapolation import protocol
from lithiumscope.model_1.fine_tuning.extrapolation.estimator import (
    CHEMICAL_COLUMNS, fit_chemical_ridge,
)


def chemical_frame(values):
    values = np.asarray(values, float)
    return pd.DataFrame({c: values if i == 0 else np.ones(len(values))
                         for i, c in enumerate(CHEMICAL_COLUMNS)})


def test_ridge_can_extrapolate_without_outer_labels_or_coordinates():
    train = chemical_frame(np.arange(1., 21.))
    y = train[CHEMICAL_COLUMNS[0]] * 10.
    model = fit_chemical_ridge(train, y, "identity", 1.)
    test = chemical_frame([100.]).set_axis([999])
    predicted, evidence = model.predict_with_evidence(test.assign(Latitude=123., Li_icpms=9000.))
    assert predicted[0] > y.max()
    assert evidence.above_train_target_max.iloc[0]
    assert evidence.outside_train_feature_ranges.iloc[0] == 1
    np.testing.assert_array_equal(predicted, model.predict(test))
    assert model.train_max == y.max()


def test_chemical_ridge_rejects_missing_schema_and_misaligned_targets():
    x = chemical_frame([1., 2., 3.])
    y = pd.Series([1., 2., 3.])
    with pytest.raises(ValueError, match="Canonical"):
        fit_chemical_ridge(x.drop(columns=[CHEMICAL_COLUMNS[0]]), y, "identity", 1.)
    with pytest.raises(ValueError, match="Misaligned"):
        fit_chemical_ridge(x, y.set_axis([3, 4, 5]), "identity", 1.)
    with pytest.raises(ValueError, match="Undeclared"):
        fit_chemical_ridge(x, y, "identity", 999.)


def test_extrapolation_selects_only_on_disjoint_inner_groups(monkeypatch):
    x = chemical_frame(np.arange(1., 13.))
    y = x[CHEMICAL_COLUMNS[0]] * 2.
    groups = pd.Series(np.repeat(["a", "b", "c", "d"], 3))
    view = SimpleNamespace(x=x, y=y, groups=groups, fold=1)
    calls = []

    def fit(train, target, *args):
        calls.append(set(train.index))
        return SimpleNamespace(predict=lambda valid: (
            pytest.fail("TRAIN/VALID overlap") if set(train.index) & set(valid.index)
            else valid[CHEMICAL_COLUMNS[0]].to_numpy() * 2.))

    monkeypatch.setattr(protocol, "fit_chemical_ridge", fit)
    selected, records = protocol.select_profile(view, replace(POLICY, inner_folds=2))
    assert selected["valid_profiles"] == 6
    assert len(calls) == len(records) == 12
    assert selected["best_inner_score"] == 0.
    assert all(len(rows) == 6 for rows in calls)
    assert protocol.extrapolation_contract()["max_inner_fits"] == 150
    assert protocol.extrapolation_contract()["execution_authorized"] is False


def test_extrapolation_checkpoint_prevents_duplicate_fits(tmp_path, monkeypatch):
    x = chemical_frame(np.arange(1., 13.))
    y = x[CHEMICAL_COLUMNS[0]] * 2.
    groups = pd.Series(np.repeat(["a", "b", "c", "d"], 3))
    assignment = np.repeat([1, 2], 6)
    reference = pd.DataFrame({"row_position": np.arange(12), "spatial_group": groups,
                              "Li_icpms_real": y, "outer_fold": assignment})
    splits = [(np.flatnonzero(assignment != i), np.flatnonzero(assignment == i)) for i in (1, 2)]
    data = SimpleNamespace(x=x, y=y, groups=groups, outer_splits=splits,
                           validation_strategy="group_kfold_spatial")
    policy = replace(POLICY, outer_folds=2, inner_folds=2)
    calls = []
    real_fit = protocol.fit_chemical_ridge

    def fit(*args):
        calls.append(list(args[0].index))
        return real_fit(*args)

    monkeypatch.setattr(protocol, "fit_chemical_ridge", fit)
    monkeypatch.setattr(protocol, "evaluation_identity", lambda *a, **k: "test-identity")
    root = tmp_path / "checkpoints"
    result, trials, support = protocol.evaluate_extrapolation(data, reference, root, policy=policy)
    assert len(calls) == 26
    assert len(trials) == 24 and len(support) == 12
    cached, _, _ = protocol.evaluate_extrapolation(data, reference, root, policy=policy)
    assert len(calls) == 26
    np.testing.assert_array_equal(result.predictions, cached.predictions)
    assert cached.fold_table.resumed.all()
    (root / protocol.VARIANT / "fold_01/fold_01.json").write_text("{}")
    with pytest.raises(ValueError, match="Unresolved"):
        protocol.evaluate_extrapolation(data, reference, root, policy=policy)
    assert len(calls) == 26
