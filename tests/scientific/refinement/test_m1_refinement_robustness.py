from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from lithiumscope.model_1.fine_tuning.outcomes import decision
from lithiumscope.model_1.fine_tuning.outcomes import robustness
from lithiumscope.model_1.fine_tuning.configuration.contracts import FAMILIES
from lithiumscope.model_1.fine_tuning.extrapolation.protocol import VARIANT


def test_robustness_budget_and_physical_predictor():
    contract = robustness.robustness_contract()
    assert contract["additional_fits_max"] == 50
    assert contract["seeds"] == [42, 43, 44]
    assert not contract["reoptimize"]
    assert not contract["physical_tolerance_certified"]
    x = pd.DataFrame({"x": [1., 2.]})
    valid = robustness.PhysicalPredictor(SimpleNamespace(predict=lambda frame: frame.x))
    np.testing.assert_array_equal(valid.predict(x), [1., 2.])
    invalid = robustness.PhysicalPredictor(SimpleNamespace(predict=lambda frame: [-1., 2.]))
    with pytest.raises(ValueError, match="Invalid physical"):
        invalid.predict(x)


def stress_rows(name, fold):
    return [{"variant_id": name, "fold": fold, "scenario": scenario, "magnitude": magnitude,
             "seed": 42 + 10000 + fold * 100 + offset, "status": "ok",
             "rmse_ppm": 1., "mae_ppm": 1., "rmse_delta_ppm": 0., "mae_delta_ppm": 0.,
             "mean_prediction_shift_ppm": 0.}
            for scenario, magnitudes in robustness.SCENARIOS.items()
            for magnitude in magnitudes for offset in robustness.SEED_OFFSETS]


def test_decision_requires_all_repeat_gates_and_complete_stress(monkeypatch):
    names = [family + "__refinement_v1" for family in FAMILIES] + [VARIANT]
    results = {name: SimpleNamespace(predictions=np.ones(2), outer_splits=[]) for name in names}
    ranking = pd.DataFrame({"algorithm": names, "is_baseline": False,
                            "scientific_candidate_eligible": True, "rmse_mean": [1., 2., 3., 4.],
                            "mae_mean": 1., "r2_mean": .5})
    repeated = {42: dict(results), 43: {n: results[n] for n in names[:-1]},
                44: {n: results[n] for n in names[:-1]}}
    repeated[42][names[1]] = SimpleNamespace(predictions=np.array([2., 1.]), outer_splits=[])
    calls = []

    def compare(*args):
        calls.append(1)
        current = ranking.copy()
        if len(calls) == 2:
            current.loc[current.algorithm.eq(names[0]), "scientific_candidate_eligible"] = False
        return {"ranking": current}, {}

    monkeypatch.setattr(decision, "compare_refinements", compare)
    monkeypatch.setattr(decision, "regression_oof_table", lambda *a: pd.DataFrame({"prediction": [1., 1.]}))
    shifts = pd.DataFrame([{"variant_id": name, "seed": seed, "fold": 1,
                            "reproduces_original": not (seed == 42 and name == names[1]),
                            "max_abs_shift_ppm": float(seed == 42 and name == names[1]),
                            "mean_abs_shift_ppm": .5 * (seed == 42 and name == names[1])}
                           for seed, variants in repeated.items() for name in variants])
    physical = pd.DataFrame([row for name in names for row in stress_rows(name, 1)])
    physical.loc[physical.variant_id.eq(names[2]), "status"] = "failed"
    prepared = SimpleNamespace(outer_splits=[(np.array([], int), np.array([0, 1]))])
    sheets, report = decision.decide_development(prepared, None, None, results, {}, ranking,
                                                repeated, physical, shifts)
    assert report["nominee"] is None
    assert not report["release_eligible"]
    assert not report["academic_used_for_selection"]
    assert sheets["development_decision"].development_nomination_eligible.sum() == 0
    assert sheets["development_decision"].loc[lambda t: t.variant_id.eq(VARIANT), "candidate_role"].iloc[0] == "experimental_only"
    calls.clear()
    principal_stress = physical.copy()
    principal_stress.loc[principal_stress.variant_id.eq(names[2]), "status"] = "ok"
    _, principal = decision.decide_development(prepared, None, None, results, {}, ranking,
                                               repeated, principal_stress, shifts)
    assert principal["nominee"] == names[2]
    assert len(sheets["seed_rankings"]) == 10
    assert sheets["development_decision"].loc[lambda t: t.variant_id.eq(VARIANT), "seed_count"].iloc[0] == 1
    physical.loc[physical.variant_id.eq(VARIANT), "status"] = "unavailable"
    calls.clear()
    _, report = decision.decide_development(prepared, None, None, results, {}, ranking,
                                           repeated, physical, shifts)
    assert report["nominee"] is None
    assert report["state"] == "no_eligible_development_candidate"
    with pytest.raises(ValueError, match="Incomplete physical"):
        decision.decide_development(prepared, None, None, results, {}, ranking,
                                    repeated, physical.iloc[:-1], shifts)


def test_seed_shift_rejects_forged_reproducibility():
    prepared = SimpleNamespace(outer_splits=[(np.array([], int), np.array([0, 1]))])
    results = {"candidate": SimpleNamespace(predictions=np.ones(2))}
    repeated = {42: {"candidate": SimpleNamespace(predictions=np.array([2., 1.]))}}
    shifts = pd.DataFrame([{"variant_id": "candidate", "seed": 42, "fold": 1,
                            "reproduces_original": False, "max_abs_shift_ppm": 1.,
                            "mean_abs_shift_ppm": .5}])
    decision._verify_seed_shifts(prepared, results, repeated, shifts)
    shifts.loc[0, "reproduces_original"] = True
    with pytest.raises(ValueError, match="disagrees"):
        decision._verify_seed_shifts(prepared, results, repeated, shifts)
    with pytest.raises(ValueError, match="duplicate"):
        decision._verify_seed_shifts(prepared, results, repeated, pd.concat([shifts, shifts]))


def test_inner_objective_rejects_overflow():
    from lithiumscope.model_1.fine_tuning.execution.objective import inner_score

    with pytest.raises(ValueError, match="Nonfinite"):
        inner_score([0., 1.], [1e200], [0.])
