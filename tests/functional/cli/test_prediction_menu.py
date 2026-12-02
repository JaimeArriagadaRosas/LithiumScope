from pathlib import Path


def test_prediction_menu_has_approved_labels():
    root = next(parent for parent in Path(__file__).resolve().parents if (parent / "pyproject.toml").is_file())
    text = (
        root
        / "src"
        / "lithiumscope"
        / "cli"
        / "prediction"
        / "predict_command.py"
    ).read_text(encoding="utf-8")

    assert 'print("3. Modelo 1 — Predicción de concentración")' in text
    assert 'print("4. Modelo 2 — Prospectividad espacial")' in text
    assert 'print("1. Predicción completa")' in text
    assert 'print("2. Demostración integrada automática")' in text
    assert "Modelos 1 + 2" not in text


def test_prediction_console_progress_does_not_claim_success_on_error(monkeypatch, capsys):
    import pytest
    from lithiumscope.cli.prediction import prediction_console
    from lithiumscope.runtime.progress_events import observe_progress, progress_stage

    console = prediction_console.PredictionConsole("PREDICCION")
    cleared = []
    monkeypatch.setattr(prediction_console, "clear_screen", lambda: cleared.append(True))
    console.open()
    with observe_progress(console):
        with progress_stage("Primera etapa") as stage:
            stage.update("1/2 casos procesados", completed=1, total=2)
            assert "[######------] 50%" in console._message(stage, bar=True)
            stage.finish("1/2 resultados disponibles", warning=True)
        with pytest.raises(RuntimeError, match="fallo"):
            with progress_stage("Segunda etapa"):
                raise RuntimeError("fallo")
    text = capsys.readouterr().out
    assert cleared == [True]
    assert "[AVISO] 01 | Primera etapa | 1/2 resultados disponibles" in text
    assert "[ERROR] 02 | Segunda etapa" in text
    assert "[OK] 02" not in text
    assert console.active is None
    assert console.warnings == 1


def test_individual_predictions_emit_real_publication_stages(monkeypatch, tmp_path):
    import pandas as pd
    from lithiumscope.model_1.prediction import predictor as m1
    from lithiumscope.model_2.prediction import predictor as m2
    from lithiumscope.runtime.progress_events import observe_progress

    source = tmp_path / "input.csv"
    source.write_text("Li_icpms\\n10\\n".replace(chr(92) + "n", chr(10)), encoding="utf-8")
    model = tmp_path / "model.joblib"
    model.write_bytes(b"fixture")
    monkeypatch.setattr(m1, "load_latest_model", lambda group: ({"schema": object()}, model))
    monkeypatch.setattr(m1, "load_prediction_input", lambda *args: pd.DataFrame({"Li_icpms": [10]}))
    monkeypatch.setattr(m1, "predict_model_1_frame",
                        lambda frame, **kw: (frame.assign(Li_icpms_predicted=11.), {}))
    monkeypatch.setattr(m2, "load_latest_model", lambda group: ({}, model))
    monkeypatch.setattr(m2, "score_model_2_image",
                        lambda *args, **kw: ({"prospectivity_score": None, "priority": "baja"}, {}))
    for predictor, expected in ((m1.predict_model_1, "complete"), (m2.predict_model_2, "warning")):
        events = []
        with observe_progress(lambda state, stage: events.append((state, stage.name))):
            _, output, _ = predictor(source, destination_dir=tmp_path / expected)
        assert output.is_file()
        assert [state for state, _ in events] == [
            "start", "complete", "start", expected, "start", "complete"]
        assert events[-1][1] == "Publicaci\u00f3n local"
