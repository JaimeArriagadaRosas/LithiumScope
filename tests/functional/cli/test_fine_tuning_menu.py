from contextlib import nullcontext

import pytest

from lithiumscope.cli.training import fine_tuning_command as command


@pytest.mark.parametrize("choice", ["0", "1", "2", "3"])
def test_fine_tuning_clears_screen_before_dispatch(monkeypatch, capsys, choice, tmp_path):
    from lithiumscope.core.logging import session
    from lithiumscope.model_1.fine_tuning import pipeline

    calls = []
    monkeypatch.setattr(command, "choose", lambda *_: choice)
    monkeypatch.setattr(command, "clear_screen", lambda: calls.append("clear"))
    monkeypatch.setattr(session, "run_log", lambda *_: nullcontext())
    monkeypatch.setattr(pipeline, "prepare_refinement",
                        lambda: calls.append("preflight") or tmp_path / "preflight.json")
    monkeypatch.setattr(pipeline, "run_development_campaign",
                        lambda *_: pytest.fail("Unexpected scientific execution"))
    assert command.run() is (False if choice == "0" else None)
    assert calls == ([] if choice == "0" else
                     ["clear", "preflight"] if choice == "1" else ["clear"])
    out = capsys.readouterr().out
    if choice == "1":
        assert "[OK] Preparación M1" in out
    if choice != "0":
        assert "No se entrenó ningún modelo" in out
