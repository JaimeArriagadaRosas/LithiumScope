from types import SimpleNamespace

import pandas as pd
import pytest

from lithiumscope.model_1.fine_tuning import pipeline
from lithiumscope.model_1.fine_tuning.outcomes.evidence import publish_comparison


def test_preparation_never_fits(tmp_path, monkeypatch):
    monkeypatch.setattr(pipeline, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(pipeline, "verify_preflight",
                        lambda: SimpleNamespace(report={"fits": 0, "promotion": False}))
    monkeypatch.setattr(pipeline, "_execute_verified", lambda *a: pytest.fail("Unexpected fit"))
    output = pipeline.prepare_refinement()
    assert output.is_file()
    with pytest.raises(RuntimeError, match="not authorized"):
        pipeline.run_refinement(None)


def test_evidence_rejects_release_claim(tmp_path):
    sheets = {"ranking": pd.DataFrame({"release_eligible": [True]})}
    with pytest.raises(ValueError, match="cannot authorize"):
        publish_comparison(tmp_path, sheets, {}, {}, {})


def test_comparison_requires_all_evidence_tables(tmp_path):
    sheets = {"ranking": pd.DataFrame({"release_eligible": [False]})}
    gate = {"release_eligible": False, "independent_holdout": False}
    with pytest.raises(ValueError, match="Incomplete"):
        publish_comparison(tmp_path, sheets, gate, {}, {})
    assert not (tmp_path / "manifest.json").exists()


def test_complete_campaign_remains_gated(monkeypatch):
    monkeypatch.setattr(pipeline, "verify_preflight", lambda: pytest.fail("Unexpected preparation"))
    with pytest.raises(RuntimeError, match="not authorized"):
        pipeline.run_development_campaign(None)


def test_partition_evidence_requires_unique_complete_rows():
    from lithiumscope.model_1.fine_tuning.outcomes.evidence import require_partition_table

    table = pd.DataFrame({"variant_id": ["a", "a", "b", "b"], "row_id": [1, 2, 1, 2]})
    require_partition_table(table, "variant_id", {"a", "b"}, ["row_id"], 2)
    with pytest.raises(ValueError, match="Incomplete"):
        require_partition_table(table.iloc[:-1], "variant_id", {"a", "b"}, ["row_id"], 2)
    table.loc[1, "row_id"] = 1
    with pytest.raises(ValueError, match="duplicate"):
        require_partition_table(table, "variant_id", {"a", "b"}, ["row_id"], 2)


@pytest.mark.parametrize("confirmed", [False, None, 1, "yes"])
def test_campaign_requires_explicit_boolean_authorization(monkeypatch, confirmed):
    monkeypatch.setattr(pipeline, "verify_preflight", lambda: pytest.fail("Unexpected preparation"))
    with pytest.raises(RuntimeError, match="not authorized"):
        pipeline.run_development_campaign(None, confirmed=confirmed)


def test_confirmed_campaign_runs_verified_protocols_in_order(tmp_path, monkeypatch):
    from lithiumscope.model_1.fine_tuning.academic import pipeline as academic
    from lithiumscope.model_1.fine_tuning.outcomes import finalization
    from lithiumscope.resources.detection.device import DeviceInfo

    selected_device = DeviceInfo("cpu", "CPU", 1, False, False, False)
    calls = []
    academic_report = {"state": "complete", "fits": 0, "promotion": False}
    report = {"state": "complete", "fits": 0, "promotion": False,
              "partition_changed": False, "academic": academic_report,
              "source_sha256": "a" * 64, "code_signature": "b" * 64, "environment": {}}
    verified = SimpleNamespace(report=report, academic=SimpleNamespace(report=academic_report))
    monkeypatch.setattr(pipeline, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(pipeline, "verify_preflight", lambda: calls.append("verify") or verified)

    def check(record, root):
        assert record is report and root == tmp_path.resolve()
        calls.append("inputs")

    def execute_spatial(data, device, *, confirmed):
        assert data is verified and device == selected_device and confirmed is True
        assert list(tmp_path.glob("results/model_1/fine_tuning/preflights/preflight_*/preflight.json"))
        calls.append("spatial")
        return "spatial"

    def execute_academic(data, device, *, confirmed):
        assert data is verified and device == selected_device and confirmed is True
        calls.append("academic")
        return "academic"

    def consolidate(root, spatial, academic_run):
        assert root == tmp_path and spatial == "spatial" and academic_run == "academic"
        calls.append("consolidate")
        return "summary"

    monkeypatch.setattr(pipeline, "_verify_inputs", check)
    monkeypatch.setattr(pipeline, "_execute_verified", execute_spatial)
    monkeypatch.setattr(academic, "execute_verified_academic", execute_academic)
    monkeypatch.setattr(finalization, "consolidate_development", consolidate)
    assert pipeline.run_development_campaign(selected_device, confirmed=True) == "summary"
    assert calls == ["verify", "inputs", "spatial", "academic", "consolidate"]


def test_campaign_rejects_incomplete_preflight_before_any_fit(monkeypatch):
    monkeypatch.setattr(pipeline, "verify_preflight",
                        lambda: SimpleNamespace(report={"state": "partial"}, academic=None))
    monkeypatch.setattr(pipeline, "_execute_verified", lambda *a, **k: pytest.fail("Unexpected fit"))
    with pytest.raises(ValueError, match="Incomplete"):
        pipeline.run_development_campaign(None, confirmed=True)


def test_campaign_discovery_distinguishes_new_resume_complete_and_changed(tmp_path, capsys):
    from lithiumscope.core.reproducibility import canonical_json_hash
    from lithiumscope.resources.detection.device import DeviceInfo

    device = DeviceInfo("cpu", "CPU", 1, False, False, False)
    academic = {"state": "complete"}
    verified = SimpleNamespace(report={"academic": academic, "source_sha256": "a",
                                      "code_signature": "b", "environment": {}},
                               academic=SimpleNamespace(report=academic))
    pipeline.diagnose_campaign(tmp_path, verified, device)
    assert capsys.readouterr().out.count("[NUEVO]") == 2
    paths = {protocol: tmp_path / "runs" / protocol / (
        protocol + "_" + canonical_json_hash(pipeline.execution_contract(verified, device, protocol))[:20])
             for protocol in ("spatial", "academic")}
    paths["spatial"].mkdir(parents=True)
    (paths["academic"] / "evidence").mkdir(parents=True)
    (paths["academic"] / "evidence/manifest.json").write_text("{}", encoding="utf-8")
    pipeline.diagnose_campaign(tmp_path, verified, device)
    out = capsys.readouterr().out
    assert "[REANUDACIÓN] spatial" in out and "[VERIFICACIÓN] academic" in out
    verified.report["code_signature"] = "different"
    with pytest.raises(ValueError, match="different identity"):
        pipeline.diagnose_campaign(tmp_path, verified, device)
    assert paths["spatial"].is_dir() and paths["academic"].is_dir()


def test_abandoned_local_lock_recovered_live_and_foreign_locks_preserved(tmp_path, monkeypatch):
    import json
    import platform

    import psutil

    from lithiumscope.model_1.fine_tuning.execution.optimization import exclusive_study

    path = tmp_path / "study"
    lock = tmp_path / "study.lock"
    owner = {"pid": 12345, "hostname": platform.node()}
    lock.write_text(json.dumps(owner), encoding="utf-8")
    monkeypatch.setattr(psutil, "pid_exists", lambda _: True)
    with pytest.raises(RuntimeError, match="locked"):
        with exclusive_study(path):
            pytest.fail("Live lock stolen")
    assert json.loads(lock.read_text()) == owner
    monkeypatch.setattr(psutil, "pid_exists", lambda _: False)
    with exclusive_study(path) as abandoned:
        assert abandoned is True
        assert lock.is_file()
        receipt = json.loads((tmp_path / "study.lock_recovery.json").read_text())
        assert receipt["previous_owner"] == owner
    assert not lock.exists()
    with exclusive_study(path) as abandoned:
        assert abandoned is False
    owner["hostname"] += "-foreign"
    lock.write_text(json.dumps(owner), encoding="utf-8")
    with pytest.raises(RuntimeError, match="locked"):
        with exclusive_study(path):
            pytest.fail("Foreign lock stolen")
    assert json.loads(lock.read_text()) == owner


def test_abandoned_trials_consume_original_budget():
    import optuna

    from lithiumscope.model_1.fine_tuning.execution.optimization import reconcile_abandoned_trials
    from lithiumscope.core.scientific.optimization.optuna_contract import bind_study, summarize_study

    study = optuna.create_study(direction="minimize")
    contract = {"direction": "minimize", "planned_attempts": 2, "expected_inner_folds": 1}
    bind_study(study, contract)
    trial = study.ask()
    with pytest.raises(RuntimeError, match="without verified abandoned owner"):
        reconcile_abandoned_trials(study, contract, abandoned=False)
    reconcile_abandoned_trials(study, contract, abandoned=True)
    assert study.user_attrs["interrupted_attempts"] == [trial.number]
    report = summarize_study(study, contract)
    assert report["attempted"] == report["failed"] == 1
    assert report["running"] == 0
    reconcile_abandoned_trials(study, contract, abandoned=False)
    assert len(study.trials) == 1
