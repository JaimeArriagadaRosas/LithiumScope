from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from lithiumscope.model_1.fine_tuning.configuration.contracts import POLICY
from lithiumscope.model_1.fine_tuning.execution import outer_evaluation
from lithiumscope.model_1.fine_tuning.outcomes.comparison import compare_refinements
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
    database = tmp_path / "checkpoints/random_forest__refinement_v1/fold_01/refinement_random_forest_fold_01.db"
    database.unlink()
    with pytest.raises(ValueError, match="Missing optimization database"):
        outer_evaluation.evaluate_family(*args, policy=policy)
    assert calls == [1, 2]
    database.touch()
    (tmp_path / "checkpoints/random_forest__refinement_v1/fold_01/fold_01.json").write_text("{}")
    with pytest.raises(ValueError, match="Unresolved"):
        outer_evaluation.evaluate_family(*args, policy=policy)
    assert calls == [1, 2]


def test_comparison_rejects_incomplete_families():
    with pytest.raises(ValueError, match="All three"):
        compare_refinements(None, None, {}, {}, {})


def test_comparison_retains_rejected_candidates_and_ridge_reference():
    from lithiumscope.core.scientific.evaluation.regression_metrics import regression_metrics
    from lithiumscope.model_1.evaluation.baseline import evaluate_baselines
    from lithiumscope.model_1.evaluation.oof_evidence import regression_oof_table
    from lithiumscope.model_1.fine_tuning.configuration.contracts import FAMILIES
    from lithiumscope.model_1.fine_tuning.extrapolation.protocol import VARIANT
    from lithiumscope.model_1.training.execution.cv_runner import CVRunResult
    from lithiumscope.model_1.validation.reference_checkpoint import REFERENCES

    index = pd.Index([str(i) for i in range(12)], name="row_index")
    x = pd.DataFrame({"x": np.arange(12.)}, index=index)
    y = pd.Series([1., 2., 3., 4., 50., 60., 3., 6., 9., 12., 100., 1000.], index=index)
    groups = pd.Series(np.repeat(["a", "b", "c", "d"], 3), index=index)
    assignment = np.repeat([1, 2], 6)
    splits = [(np.flatnonzero(assignment != i), np.flatnonzero(assignment == i)) for i in (1, 2)]
    frame = pd.DataFrame({"source_dataset": "source"}, index=index)
    data = SimpleNamespace(x=x, y=y, groups=groups, frame=frame,
                           outer_splits=splits, validation_strategy="group_kfold_spatial")
    ref = pd.DataFrame({"row_position": np.arange(12), "spatial_group": groups,
                        "Li_icpms_real": y, "outer_fold": assignment,
                        "source_dataset": "source"}, index=index)
    config = {"validation": {"prefer_spatial_groups": True, "allow_random_fallback": False},
              "baseline": {"minimum_rmse_gain_ppm": 0.},
              "competition": {"development_gate": {"max_worst_fold_rmse_ratio": 1.,
                  "min_fold_win_fraction": .6, "max_high_mae_ratio": 1.,
                  "max_high_abs_bias_ratio": 1., "max_source_abs_bias_ratio": 1.}}}
    _, _, base = evaluate_baselines(data, config)
    old = {name: base.loc[base.algorithm.eq(name)] for name in ("baseline_mean", "baseline_median")}
    reference_oof = regression_oof_table(data, y.to_numpy() + 1., splits)
    old.update({name: reference_oof for name in REFERENCES})
    old.update({family + "__identity": reference_oof for family in FAMILIES})
    results = {}
    for family in (*FAMILIES, "chemical_ridge"):
        name = VARIANT if family == "chemical_ridge" else family + "__refinement_v1"
        pred = np.full(len(y), 10000.)
        folds = pd.DataFrame([{"fold": i, **regression_metrics(y.iloc[te], pred[te]).to_dict()}
                              for i, (_, te) in enumerate(splits, 1)])
        results[name] = CVRunResult(family, family, pred, folds,
                                   regression_metrics(y, pred).to_dict(), 0., {},
                                   variant_id=name, outer_splits=splits)
    sheets, gate = compare_refinements(data, ref, old, results, config)
    assert len(sheets["ranking"]) == 6
    assert not sheets["ranking"].scientific_candidate_eligible.any()
    assert len(sheets["reference_checks"]) == 16
    assert len(sheets["predictions"]) == 48
    assert set(sheets["robustness_summary"].variant_id) == set(results)
    assert set(sheets["paired_phase5"].loc[lambda t: t.variant_id.eq(VARIANT), "reference"]) == {
        "random_forest__identity"}
    assert not gate["release_eligible"]

    # A finite but inconsistent cached metric must not influence the ranking.
    results["random_forest__refinement_v1"].fold_table.loc[0, "rmse"] = 0.
    with pytest.raises(ValueError, match="metrics disagree"):
        compare_refinements(data, ref, old, results, config)
