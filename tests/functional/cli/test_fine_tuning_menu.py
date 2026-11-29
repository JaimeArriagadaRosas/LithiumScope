from contextlib import nullcontext

import pytest

from lithiumscope.cli.training import fine_tuning_command as command


@pytest.mark.parametrize("choices, expected, result", [
    (["0"], [], False),
    (["1", "0"], ["clear"], False),
    (["1", "2"], ["clear", "clear", "preflight"], None),
    (["1", "1"], ["clear", "clear", "device", "summary", "campaign"], None),
    (["2"], ["clear"], None),
    (["3"], ["clear"], None),
])
def test_fine_tuning_clears_screen_before_dispatch(monkeypatch, capsys, choices, expected, result, tmp_path):
    from lithiumscope.core.logging import session
    from lithiumscope.model_1.fine_tuning import pipeline
    from lithiumscope.resources.detection import device

    calls = []
    selections = iter(choices)
    monkeypatch.setattr(command, "choose", lambda *_: next(selections))
    monkeypatch.setattr(command, "clear_screen", lambda: calls.append("clear"))
    monkeypatch.setattr(session, "run_log", lambda *_: nullcontext())
    monkeypatch.setattr(pipeline, "prepare_refinement",
                        lambda: calls.append("preflight") or tmp_path / "preflight.json")

    def detect(*, prefer_gpu):
        assert prefer_gpu is False
        calls.append("device")
        return "device"

    def campaign(selected_device, *, confirmed):
        assert selected_device == "device" and confirmed is True
        calls.append("campaign")
        return tmp_path / "summary"

    monkeypatch.setattr(device, "detect_device", detect)
    monkeypatch.setattr(command, "device_summary", lambda _: calls.append("summary"))
    monkeypatch.setattr(pipeline, "run_development_campaign", campaign)
    assert command.run() is result
    assert calls == expected
    out = capsys.readouterr().out
    if "preflight" in expected:
        assert "[OK] Preparación M1" in out
        assert "No se entrenó ningún modelo" in out
    if "campaign" in expected:
        assert "[OK] Campaña de desarrollo M1" in out
        assert "No se entrenó ningún modelo" not in out


def test_campaign_failure_never_claims_success(monkeypatch, capsys):
    from lithiumscope.core.logging import session
    from lithiumscope.model_1.fine_tuning import pipeline
    from lithiumscope.resources.detection import device

    choices = iter(["1", "1"])
    monkeypatch.setattr(command, "choose", lambda *_: next(choices))
    monkeypatch.setattr(command, "clear_screen", lambda: None)
    monkeypatch.setattr(command, "device_summary", lambda _: None)
    monkeypatch.setattr(device, "detect_device", lambda **_: None)
    monkeypatch.setattr(session, "run_log", lambda *_: nullcontext())

    def fail(*args, **kwargs):
        raise ValueError("Changed input")

    monkeypatch.setattr(pipeline, "run_development_campaign", fail)
    assert command.run() is None
    out = capsys.readouterr().out
    assert "[BLOQUEADO]" in out and "Changed input" in out
    assert "[OK] Campaña" not in out
