"""Presentation regressions: no scientific fits, no lost logs."""
from io import StringIO
import logging

import pytest

from lithiumscope.cli.training.refinement_console import CampaignConsole, compact_refinement_console


class Terminal(StringIO):
    def isatty(self):
        return True


def test_compact_progress_preserves_details_and_reports_fold_metrics(caplog):
    stream = Terminal()
    logger = logging.getLogger("test.refinement_console")
    console = CampaignConsole(stream, logger)
    with caplog.at_level(logging.INFO, logger=logger.name):
        for _ in range(2):
            console.consume("    ✓ Dataset: 4765 filas × 114 columnas")
            console.consume("    ✓ 01_load_data filas=4765 columnas=114 faltantes=323086")
            console.consume("    ✓ Matriz de entrenamiento: X=(3420, 33), y=(3420,)")
            console.consume("    ✓ Grupos espaciales candidatos: 244")
        console.consume("[OK] Preflight M1 verificado; continuación automática de campaña.")
        console.consume("[INICIO] spatial_refinement | random_forest | máximo 400 internos + 5 exteriores")
        console.consume("[ESPACIAL] random_forest | fold 1/5")
        console.consume("[ESPACIAL] random_forest | fold 1 | trials terminados 0/16")
        console.optuna("Trial 0 finished with value: 0.615655 and parameters: {'x': 1}. "
                       "Best is trial 0 with value: 0.615655.", logging.INFO)
        console.consume("[ESPACIAL] random_forest | fold 1 | trials terminados 1/16")
        console.consume("[OK] random_forest__refinement_v1 | fold 1 | RMSE=14.5269")
        console.consume("[OK] spatial_refinement | random_forest | 707.16 s")
        console.close()
    output = stream.getvalue()
    assert output.count("4765 filas") == 1
    assert "01_load_data" not in output
    assert "01_load_data" in caplog.text
    assert "\r" in output and "0.615655" in output
    assert "14.5269" in output and "Trials terminales: 1/80" in output
    assert "parameters:" not in output
    assert "RMSE medio de folds" not in output


def test_noninteractive_output_is_readable_and_warnings_visible():
    stream = StringIO()
    console = CampaignConsole(stream, logging.getLogger("test.refinement_console"))
    console.consume("[INICIO] academic_refinement | catboost | máximo 400 internos + 5 exteriores")
    for count in range(17):
        console.consume(f"[ACADEMICO] catboost | fold 1 | trials terminados {count}/16")
    console.optuna("Trial 0 failed with unexpected error", logging.WARNING)
    console.consume("[BLOQUEADO] Unexpected checkpoint")
    console.close()
    output = stream.getvalue()
    assert "\r" not in output
    assert "4/16" in output and "16/16" in output and "3/16" not in output
    assert "RMSE interno" in output
    assert "[OPTUNA] Trial 0 failed" in output
    assert "[BLOQUEADO] Unexpected checkpoint" in output


def test_optuna_logging_restored_even_after_interruption(capsys, caplog):
    import optuna

    optuna.logging.get_verbosity()
    logger = logging.getLogger("optuna")
    original = (list(logger.handlers), logger.propagate, logger.level)
    with caplog.at_level(logging.INFO, logger="lithiumscope.cli.refinement"):
        with pytest.raises(KeyboardInterrupt):
            with compact_refinement_console():
                logger.info("Trial 0 finished with value: 0.8 and parameters: {'x': 2}.")
                print("unexpected diagnostic")
                raise KeyboardInterrupt
    assert (logger.handlers, logger.propagate, logger.level) == original
    assert "parameters:" in caplog.text and "unexpected diagnostic" in caplog.text
    assert "parameters:" not in capsys.readouterr().out


def test_recovered_trials_do_not_invent_missing_outcomes():
    stream = StringIO()
    console = CampaignConsole(stream, logging.getLogger("test.refinement_console"))
    console.consume("[INICIO] spatial_refinement | random_forest | máximo 400 internos + 5 exteriores")
    console.consume("[ESPACIAL] random_forest | fold 1 | trials terminados 16/16")
    console.consume("[RECUPERADO] random_forest__refinement_v1 | fold 1 | RMSE=14.5269")
    console.consume("[OK] spatial_refinement | random_forest | 0.20 s")
    assert "Trials terminales: 16/80" in stream.getvalue()
    assert "Completos:" not in stream.getvalue()

@pytest.mark.parametrize("value,expected", [("0.615655.", .615655), ("-1.25e-03.", -.00125), ("2.", 2.0)])
def test_best_metric_punctuation_and_exponent(value, expected):
    console = CampaignConsole(StringIO(), logging.getLogger("test.refinement_console"))
    console.consume("[ESPACIAL] random_forest | fold 1 | trials terminados 1/24")
    console.optuna(f"Best is trial 0 with value: {value}", logging.INFO)
    assert console.trials[1]["best"] == expected
    assert console.family_total == 120
