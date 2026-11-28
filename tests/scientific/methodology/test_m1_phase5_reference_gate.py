from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from lithiumscope.model_1.evaluation.reference_gate import (
    apply_reference_gate, reference_checks, spatial_metrics,
)
from lithiumscope.model_1.validation.reference_checkpoint import REFERENCES, align_references


def fixture():
    y = pd.Series([10., 60., 800., 1000.], index=[10, 20, 30, 40])
    groups = pd.Series(["a", "a", "b", "b"], index=y.index)
    splits = [(np.array([2, 3]), np.array([0, 1])),
              (np.array([0, 1]), np.array([2, 3]))]
    rows = [{"protocol": "spatial", "policy": name, "row_id": str(row_id),
             "fold": 1 if pos < 2 else 2, "group": groups.iloc[pos],
             "truth": value, "prediction": value + 10}
            for name in REFERENCES for pos, (row_id, value) in enumerate(y.items())]
    return y, groups, splits, pd.DataFrame(rows)


def test_archive_alignment_is_independent_of_file_order():
    y, g, splits, table = fixture()
    aligned = align_references(table.sample(frac=1, random_state=42), y, g, splits)
    assert set(aligned) == set(REFERENCES)
    for values in aligned.values():
        np.testing.assert_array_equal(values, y.to_numpy() + 10)


@pytest.mark.parametrize("column,value", [("fold", 2), ("group", "other"), ("truth", 99.), ("prediction", float("nan"))])
def test_archive_rejects_changed_identity_or_prediction(column, value):
    y, g, splits, table = fixture()
    table.loc[0, column] = value
    with pytest.raises(ValueError):
        align_references(table, y, g, splits)


def test_archive_rejects_duplicate_and_overlapping_fold():
    y, g, splits, table = fixture()
    with pytest.raises(ValueError):
        align_references(pd.concat([table, table.iloc[:1]]), y, g, splits)
    with pytest.raises(ValueError):
        align_references(table, y, g, [(np.array([1, 3]), np.array([0, 2]))])


def test_guard_does_not_accept_only_global_rmse():
    y, _, splits, _ = fixture()
    control = spatial_metrics(y, y + 10, splits)
    changed = dict(control, rmse_global=1., rmse_mean=1., mae_global=12.)
    assert not all(reference_checks(changed, control).values())
    assert not all(reference_checks(control, control).values())


def test_gate_preserves_baseline_rejection_and_filters_failed_candidate():
    y, g, splits, table = fixture()
    prepared = SimpleNamespace(y=y, groups=g, outer_splits=splits)
    references = align_references(table, y, g, splits)
    ranking = pd.DataFrame({"algorithm": ["good", "worse", "blocked"],
                            "scientific_candidate_eligible": [True, True, False]})
    results = {name: (SimpleNamespace(predictions=y.to_numpy() + delta,
                                     outer_splits=splits), prepared)
               for name, delta in (("good", 1), ("worse", 20))}
    updated, evidence = apply_reference_gate(ranking, prepared, results, references)
    assert updated.scientific_candidate_eligible.tolist() == [True, False, False]
    assert updated.algorithm.tolist() == ranking.algorithm.tolist()
    assert len(evidence["candidates"]) == 2 and not evidence["release_eligible"]


def test_gate_fails_closed_when_reference_missing():
    y, g, splits, _ = fixture()
    with pytest.raises(ValueError):
        apply_reference_gate(pd.DataFrame(), SimpleNamespace(y=y, groups=g, outer_splits=splits), {}, {})


def test_historical_svm_negative_is_preserved_but_new_negative_is_rejected():
    y, g, splits, table = fixture()
    table.loc[0, "prediction"] = -6.5
    aligned = align_references(table, y, g, splits)
    assert aligned["archived_svm"][0] == -6.5
    bad = table.index[table.policy.eq("archived_rf")][0]
    table.loc[bad, "prediction"] = -1.
    with pytest.raises(ValueError):
        align_references(table, y, g, splits)
    candidate = spatial_metrics(y, [-1., 60., 800., 1000.], splits)
    control = spatial_metrics(y, y + 20, splits)
    assert not reference_checks(candidate, control)["physical"]
