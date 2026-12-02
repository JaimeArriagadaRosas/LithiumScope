from contextlib import nullcontext

import pytest

from lithiumscope.cli.training import fine_tuning_command as command


@pytest.mark.parametrize("choice, expected, result", [
    ("0", [], False),
    ("1", ["clear", "device", "summary", "campaign"], None),
    ("2", ["clear", "device", "summary", "campaign"], None),
    ("3", ["clear"], None),
])
def test_fine_tuning_clears_screen_and_dispatches_directly(monkeypatch, capsys, choice, expected, result, tmp_path):
    from lithiumscope.core.logging import session
    from lithiumscope.model_1.fine_tuning import pipeline
    from lithiumscope.model_2.fine_tuning import pipeline as m2_pipeline
    from lithiumscope.core.logging import training
    from types import SimpleNamespace
    from lithiumscope.resources.detection import device

    calls = []
    selections = iter([choice])
    monkeypatch.setattr(command, "choose", lambda *_: next(selections))
    monkeypatch.setattr(command, "clear_screen", lambda: calls.append("clear"))
    monkeypatch.setattr(session, "run_log", lambda *_: nullcontext())
    monkeypatch.setattr(pipeline, "prepare_refinement", lambda: pytest.fail("Separate preparation not requested"))

    def detect(*, prefer_gpu):
        assert prefer_gpu is False
        calls.append("device")
        return "device"

    def campaign(selected_device):
        assert selected_device == "device"
        calls.append("campaign")
        return tmp_path / "summary" if choice=="1" else SimpleNamespace(winner="random_forest",run_dir=tmp_path/"summary")

    monkeypatch.setattr(device, "detect_device", detect)
    monkeypatch.setattr(command, "device_summary", lambda _: calls.append("summary"))
    from lithiumscope.cli.training import training_summary
    def show(outcome, name):
        if choice=="1":
            assert outcome == tmp_path / "summary" and name == "Fine-tuning M1"
        else:
            assert outcome.run_dir == tmp_path / "summary" and name == "Fine-tuning M2"
        print("[OK] Candidato revisado")
    monkeypatch.setattr(training_summary, "print_outcome", show)
    monkeypatch.setattr(pipeline, "run_candidate_refinement", campaign)
    monkeypatch.setattr(m2_pipeline,"run_candidate_refinement",campaign)
    monkeypatch.setattr(training,"training_session",lambda *_:nullcontext())
    monkeypatch.setattr(training,"register_training_run",lambda *_:None)
    monkeypatch.setattr(pipeline, "run_development_campaign", lambda *a, **k: pytest.fail("Historical campaign must not run"))
    assert command.run() is result
    assert calls == expected
    out = capsys.readouterr().out
    if choice in {"1","2"}:
        assert "[OK] Candidato revisado" in out
        assert "Confirme operación" not in out
        assert "No se entrenó ningún modelo" not in out


def test_campaign_failure_never_claims_success(monkeypatch, capsys):
    from lithiumscope.core.logging import session
    from lithiumscope.model_1.fine_tuning import pipeline
    from lithiumscope.resources.detection import device

    choices = iter(["1"])
    monkeypatch.setattr(command, "choose", lambda *_: next(choices))
    monkeypatch.setattr(command, "clear_screen", lambda: None)
    monkeypatch.setattr(command, "device_summary", lambda _: None)
    monkeypatch.setattr(device, "detect_device", lambda **_: None)
    monkeypatch.setattr(session, "run_log", lambda *_: nullcontext())

    def fail(*args, **kwargs):
        raise ValueError("Changed input")

    monkeypatch.setattr(pipeline, "run_candidate_refinement", fail)
    assert command.run() is None
    out = capsys.readouterr().out
    assert "[BLOQUEADO]" in out and "Changed input" in out
    assert "[OK] Evidencia" not in out
