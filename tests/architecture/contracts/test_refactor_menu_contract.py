from contextlib import contextmanager
from types import SimpleNamespace

import pytest

from lithiumscope.cli import menu
from lithiumscope.cli.training import train_command
from lithiumscope.cli.prediction import predict_command
from lithiumscope.cli.distribution import model_release_command
from lithiumscope.runtime import lifecycle


def test_main_menu_approved_order_and_dispatch(monkeypatch, capsys):
    choices = iter(["1", "2", "0"])
    calls = []
    monkeypatch.setattr(menu, "choose", lambda *_: next(choices))
    monkeypatch.setattr(menu, "clear_screen", lambda: None)
    monkeypatch.setattr(menu, "ensure_runtime_directories", lambda: None)
    monkeypatch.setattr(menu, "configure_logging", lambda: None)
    monkeypatch.setattr(menu.predict_command, "run", lambda: calls.append("prediction") or False)
    monkeypatch.setattr(menu.train_command, "run", lambda: calls.append("training") or False)
    assert menu.main() == 0
    assert calls == ["prediction", "training"]
    out = capsys.readouterr().out
    assert "1. Realizar predicción" in out
    assert "2. Entrenar modelos" in out
    assert "5. Laboratorio de diagnóstico" in out


@pytest.mark.parametrize("option,method", [("1", "_run_complete"), ("2", "_run_demonstration"),
                                         ("3", "_run_model_1"), ("4", "_run_model_2")])
def test_prediction_submenu_dispatch(monkeypatch, option, method):
    calls = []
    monkeypatch.setattr(predict_command, "choose", lambda *_: option)
    for name in ("_run_complete", "_run_demonstration", "_run_model_1", "_run_model_2"):
        monkeypatch.setattr(predict_command, name, lambda n=name: calls.append(n))
    predict_command.run()
    assert calls == [method]


def test_preboot_pause_precedes_menu(monkeypatch):
    calls = []
    monkeypatch.setattr(lifecycle, "get_shutdown_manager", lambda: SimpleNamespace(
        install=lambda: None, finalize=lambda: None))
    monkeypatch.setattr(lifecycle, "install_warning_capture", lambda: None)
    monkeypatch.setattr(lifecycle, "configure_headless_matplotlib", lambda: "Agg")
    monkeypatch.setattr(lifecycle, "recover_abandoned_runs", lambda: [])
    monkeypatch.setattr(lifecycle, "run_preboot",
                        lambda **_: calls.append("preboot") or SimpleNamespace(core_ready=True))
    monkeypatch.setattr(lifecycle, "_print_session_summary", lambda: None)
    monkeypatch.setattr("builtins.input", lambda _: calls.append("enter") or "")
    assert lifecycle.run_application(lambda: calls.append("menu") or 0) == 0
    assert calls == ["preboot", "enter", "menu"]


def test_cancelled_training_removes_only_new_session(monkeypatch, tmp_path, capsys):
    old = tmp_path / "old-session"
    old.mkdir()
    (old / "evidence").write_text("keep")
    new = tmp_path / "new-session"
    @contextmanager
    def fake_session(_):
        new.mkdir()
        (new / "status.json").write_text("{}")
        yield new
    monkeypatch.setattr(train_command, "training_session", fake_session)
    monkeypatch.setattr(train_command, "_run_impl", lambda: False)
    prompts = []
    monkeypatch.setattr("builtins.input", lambda prompt: prompts.append(prompt) or "")
    assert train_command._run_training() is False
    assert not new.exists()
    assert (old / "evidence").read_text() == "keep"
    assert prompts == ["Se ha limpiado el registro de entrenamiento. Presione ENTER para continuar"]


def test_release_confirmation_cancellation_does_not_download(monkeypatch, tmp_path):
    release = SimpleNamespace(tag_name="test", published_at="2026-01-01", asset_size=42,
                              asset_name="test-artifacts.zip")
    monkeypatch.setattr(model_release_command, "list_model_releases", lambda: [release])
    monkeypatch.setattr(model_release_command, "choose", lambda *_: "1")
    monkeypatch.setattr("builtins.input", lambda _: "n")
    monkeypatch.setattr(model_release_command, "MODELS_DIR", tmp_path / "models")
    def forbidden(*args, **kwargs):
        pytest.fail("Download should not start after cancellation")
    monkeypatch.setattr(model_release_command, "download_release_asset", forbidden)
    assert model_release_command.run() is False
    assert not (tmp_path / "models").exists()


def test_release_local_option_is_next_number(monkeypatch,capsys):
    releases=[SimpleNamespace(tag_name=f"release-{i}",published_at="2026-01-01",
                              asset_size=42,asset_name="bundle.zip") for i in range(4)]
    monkeypatch.setattr(model_release_command,"list_model_releases",lambda:releases)
    def select(prompt,allowed):
        assert "5" in allowed and "L" not in allowed
        return "5"
    monkeypatch.setattr(model_release_command,"choose",select)
    monkeypatch.setattr(model_release_command,"_local_install",lambda:"local")
    assert model_release_command.run()=="local"
    assert "5. Instalar ZIP oficial local" in capsys.readouterr().out


@pytest.mark.parametrize("option,target", [("1", "training"), ("2", "fine_tuning")])
def test_training_operation_dispatch(monkeypatch, option, target):
    from lithiumscope.cli.training import fine_tuning_command
    calls = []
    monkeypatch.setattr(train_command, "choose", lambda *_: option)
    monkeypatch.setattr(train_command, "_run_training", lambda: calls.append("training"))
    monkeypatch.setattr(fine_tuning_command, "run", lambda: calls.append("fine_tuning"))
    train_command.run()
    assert calls == [target]


def test_training_parent_cancel_creates_no_session(monkeypatch):
    monkeypatch.setattr(train_command, "choose", lambda *_: "0")
    monkeypatch.setattr(train_command, "training_session",
                        lambda *_: pytest.fail("Navigation must not create training logs"))
    assert train_command.run() is False


@pytest.mark.parametrize("choice", ["1", "2", "3", "0"])
def test_fine_tuning_dispatches_only_implemented_campaign(monkeypatch, choice, capsys, tmp_path):
    from contextlib import nullcontext
    from lithiumscope.cli.training import fine_tuning_command
    from lithiumscope.cli.training import training_summary
    from lithiumscope.model_1.fine_tuning import pipeline
    from lithiumscope.model_2.fine_tuning import pipeline as m2_pipeline
    from lithiumscope.core.logging import training
    from types import SimpleNamespace
    from lithiumscope.core.logging import session
    from lithiumscope.resources.detection import device

    calls = []
    monkeypatch.setattr(fine_tuning_command, "choose", lambda *_: choice)
    monkeypatch.setattr(fine_tuning_command, "clear_screen", lambda: None)
    monkeypatch.setattr(fine_tuning_command, "device_summary", lambda *_: None)
    monkeypatch.setattr(device, "detect_device", lambda **_: "device")
    monkeypatch.setattr(session, "run_log", lambda *a: nullcontext())
    monkeypatch.setattr(pipeline, "prepare_refinement", lambda: pytest.fail("Unexpected separate preflight"))
    monkeypatch.setattr(pipeline, "run_refinement", lambda *a: pytest.fail("Unexpected direct fit"))

    def campaign(selected_device):
        assert selected_device == "device"
        calls.append("campaign")
        return tmp_path if choice=="1" else SimpleNamespace(winner="extra_trees",run_dir=tmp_path)

    monkeypatch.setattr(pipeline, "run_candidate_refinement", campaign)
    monkeypatch.setattr(m2_pipeline,"run_candidate_refinement",campaign)
    monkeypatch.setattr(training,"training_session",lambda *_:nullcontext())
    monkeypatch.setattr(training,"register_training_run",lambda *_:None)
    def show(outcome, name):
        if choice=="1":
            assert outcome == tmp_path and name == "Fine-tuning M1"
        else:
            assert outcome.run_dir == tmp_path and name == "Fine-tuning M2"
        calls.append("summary")
        print("[OK] Candidato revisado")
    monkeypatch.setattr(training_summary, "print_outcome", show)
    monkeypatch.setattr(pipeline, "run_development_campaign", lambda *a, **k: pytest.fail("Historical campaign must not run"))
    outcome = fine_tuning_command.run()
    assert calls == (["campaign", "summary"] if choice in {"1","2"} else [])
    assert (outcome is False) == (choice == "0")
    out = capsys.readouterr().out
    if choice == "3":
        assert "[PENDIENTE]" in out
    elif choice in {"1","2"}:
        assert "[OK] Candidato revisado" in out


def test_fine_tuning_reports_preflight_failure(monkeypatch, capsys):
    from contextlib import nullcontext
    from lithiumscope.cli.training import fine_tuning_command
    from lithiumscope.model_1.fine_tuning import pipeline
    from lithiumscope.core.logging import session
    from lithiumscope.resources.detection import device

    def fail(*args, **kwargs):
        raise AssertionError("Prepared snapshot differs")

    monkeypatch.setattr(fine_tuning_command, "choose", lambda *_: "1")
    monkeypatch.setattr(fine_tuning_command, "clear_screen", lambda: None)
    monkeypatch.setattr(fine_tuning_command, "device_summary", lambda *_: None)
    monkeypatch.setattr(device, "detect_device", lambda **_: "device")
    monkeypatch.setattr(session, "run_log", lambda *args: nullcontext())
    monkeypatch.setattr(pipeline, "run_candidate_refinement", fail)
    assert fine_tuning_command.run() is None
    out = capsys.readouterr().out
    assert "[BLOQUEADO]" in out and "Prepared snapshot differs" in out
    assert "[OK] Evidencia" not in out
