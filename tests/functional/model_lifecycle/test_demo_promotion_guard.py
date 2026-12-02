import json

import pytest

from lithiumscope.cli.distribution.candidate_admin import main
from lithiumscope.evaluation.candidates import evaluator
from lithiumscope.evaluation.candidates.gates import model_1_gate, model_2_gate


def test_demo_never_updates_candidate_or_active(tmp_path):
    active = tmp_path / "active" / "model.joblib"
    candidate = tmp_path / "candidate" / "model.joblib"
    for path in (active, candidate):
        path.parent.mkdir()
        path.write_bytes(b"model")
    state = candidate.parent / "candidate_status.json"
    state.write_text(json.dumps({"status": "pending"}))
    original = state.read_bytes()
    decision = evaluator._record_decision(
        model_group="model_1", active_path=active, candidate_path=candidate,
        active_metrics={"rmse": 2}, candidate_metrics={"rmse": 1},
        passed=True, reasons=[], evaluation_id="test", promote_if_better=True,
    )
    assert decision["demo_metrics_passed"]
    assert not decision["passed_gate"]
    assert not decision["promoted"]
    assert decision["status"] == "comparison_only"
    assert state.read_bytes() == original


def test_api_promotion_fails_before_evaluation(monkeypatch):
    def forbidden():
        pytest.fail("must not read evaluation targets")
    monkeypatch.setattr(evaluator, "_evaluation_targets", forbidden)
    with pytest.raises(ValueError, match="independent holdout"):
        evaluator.evaluate_pending_candidates(promote_if_better=True)


def test_cli_promotion_blocked():
    assert main(["promote", "--confirm"]) == 2


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -1, None])
def test_invalid_m1_metrics_cannot_pass(value):
    active = {"rmse": 2, "mae": 1, "r2": 0.4}
    candidate = {"rmse": value, "mae": 0.5, "r2": 0.5}
    assert not model_1_gate(active, candidate)[0]


def test_impossible_m2_metric_cannot_pass():
    active = {"roc_auc": 0.6, "average_precision": 0.6, "balanced_accuracy": 0.5}
    candidate = dict(active, roc_auc=1.1)
    assert not model_2_gate(active, candidate, same_reference_threshold=True)[0]

def test_comparison_requires_same_cases_and_truth():
    import pandas as pd
    from lithiumscope.evaluation.candidates.gates import comparable_cases

    expected = pd.DataFrame({"case_id": ["a", "b"], "Li_icpms": [10, 20]})
    active = expected.assign(score=[0.2, 0.8])
    assert comparable_cases(active, active.iloc[::-1], expected, prediction_column="score")
    assert not comparable_cases(active, active.iloc[:1], expected, prediction_column="score")
    assert not comparable_cases(active, active.assign(score=[0.2, float("nan")]), expected, prediction_column="score")
    assert not comparable_cases(active, active.assign(Li_icpms=[10, 21]), expected, prediction_column="score")

def test_no_pending_candidates_creates_no_results(tmp_path, monkeypatch):
    results = tmp_path / "results"
    monkeypatch.setattr(evaluator, "RESULTS_DIR", results)
    monkeypatch.setattr(evaluator, "_evaluation_targets", lambda: {})
    monkeypatch.setattr(evaluator, "load_demonstration_cases", lambda: pytest.fail("no evaluation needed"))
    result = evaluator.evaluate_pending_candidates()
    assert result.manifest_paths == {}
    assert set(result.decisions) == {"model_1", "model_2"}
    assert all(d["status"] == "not_evaluated" for d in result.decisions.values())
    assert not results.exists()


@pytest.mark.parametrize("selection", [None, "model_1", "model_2"])
def test_candidate_results_are_owned_by_model(tmp_path, monkeypatch, selection):
    import pandas as pd
    from lithiumscope.evaluation.candidates import evaluator_evaluate_pending_candidates as runner
    from lithiumscope.persistence import model_deserialization

    results = tmp_path / "results"
    targets = {}
    for group in ("model_1", "model_2"):
        paths = [tmp_path / group / role / "model.joblib" for role in ("active", "candidate")]
        for path in paths:
            path.parent.mkdir(parents=True)
            path.write_bytes(b"model")
        targets[group] = tuple(paths)
    cases = pd.DataFrame({"case_id": ["a"], "Li_icpms": [20]})
    calls = []

    def load(path, *, model_group):
        calls.append(model_group)
        return {}

    def compare(*args):
        return cases, cases, {"rmse": 2}, {"rmse": 1}, True, []

    monkeypatch.setattr(evaluator, "RESULTS_DIR", results)
    monkeypatch.setattr(evaluator, "_evaluation_targets", lambda: targets)
    monkeypatch.setattr(evaluator, "load_demonstration_cases", lambda: cases)
    monkeypatch.setattr(evaluator, "ensure_case_ids", lambda frame: frame)
    monkeypatch.setattr(evaluator, "audit_demo_overlap", lambda frame: {"known": True})
    monkeypatch.setattr(model_deserialization, "load_model_artifact", load)
    monkeypatch.setattr(runner, "_compare_m1", compare)
    monkeypatch.setattr(runner, "_compare_m2", compare)
    result = evaluator.evaluate_pending_candidates(model_group=selection)
    expected = {selection} if selection else set(targets)
    assert set(result.manifest_paths) == set(result.decisions) == expected
    assert set(calls) == expected
    assert not (results / "candidate_evaluations").exists()
    assert not (results / "release_candidates").exists()
    for group, manifest in result.manifest_paths.items():
        assert manifest == results / group / "validation/candidates" / result.evaluation_id / "evaluation.json"
        assert {p.name for p in manifest.parent.iterdir()} == {
            "active_predictions.csv", "candidate_predictions.csv", "evaluation.json"}
        record = json.loads(manifest.read_text(encoding="utf-8"))
        assert record["model_group"] == group
        assert record["decision"]["model_group"] == group
        assert not record["promotion_allowed"]
        assert not record["decision"]["promoted"]
    for group in set(targets) - expected:
        assert not (results / group).exists()


def test_failed_candidate_publication_leaves_no_empty_run(tmp_path, monkeypatch):
    import pandas as pd
    from lithiumscope.evaluation.candidates import evaluator_evaluate_pending_candidates as runner

    def broken(*args, **kwargs):
        raise OSError("simulated write failure")

    results = tmp_path / "results"
    monkeypatch.setattr(runner, "write_legacy_evidence_json", broken)
    frame = pd.DataFrame({"case_id": ["a"]})
    with pytest.raises(OSError, match="simulated"):
        runner._publish_evaluation(results, "model_1", "run", frame, frame, {}, {})
    assert not list(results.iterdir())


def test_cli_selects_model_without_promotion(monkeypatch, capsys):
    def fake(**kwargs):
        assert kwargs == {"promote_if_better": False, "model_group": "model_2"}
        return evaluator.CandidateEvaluationResult("test", {}, {"model_2": {"status": "not_evaluated"}})
    monkeypatch.setattr(evaluator, "evaluate_pending_candidates", fake)
    assert main(["evaluate", "--model", "model_2"]) == 0
    assert "model_2: not_evaluated" in capsys.readouterr().out
