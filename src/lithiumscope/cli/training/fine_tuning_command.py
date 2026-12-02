"""Run the selected fine-tuning workflow without additional menus."""
from __future__ import annotations

from lithiumscope.cli.shared.display import clear_screen, device_summary
from lithiumscope.cli.shared.prompts import choose


def _run_m1():
    from lithiumscope.core.logging.session import run_log, get_logger

    print("FINE-TUNING M1 | XGBOOST · DOMINIO ACADÉMICO")
    print("Dominio fijo de referencia; mismas asignaciones externas retenidas; sin promoción.")
    try:
        from lithiumscope.model_1.fine_tuning.pipeline import run_candidate_refinement
        from lithiumscope.cli.training.training_summary import print_outcome
        from lithiumscope.resources.detection.device import detect_device
        device = detect_device(prefer_gpu=False)
        device_summary(device)
        with run_log("training", "model_1_candidate_refinement"):
            outcome = run_candidate_refinement(device)
        print_outcome(outcome, "Fine-tuning M1")
    except (OSError, ValueError, RuntimeError, KeyError, ImportError, AssertionError, TypeError) as exc:
        get_logger("cli.fine_tuning").exception("M1 refinement failed")
        print(f"[BLOQUEADO] Fine-tuning M1: {exc}")
        print("Checkpoints conservados. El mismo flujo verificará el estado al volver a ejecutarse.")
    except KeyboardInterrupt:
        print("[CANCELADO] Fine-tuning M1 interrumpido; checkpoints conservados.")
    print("Los modelos activos no se modifican durante esta campaña.")
    return None


def _run_m2():
    from lithiumscope.core.logging.session import run_log,get_logger
    from lithiumscope.core.logging.training import training_session,register_training_run
    print("FINE-TUNING M2 | AJUSTE DIRIGIDO Y EVALUACIÓN FINAL")
    print("Referencia fija; ajuste dirigido y comparación pareada; sin nuevas adquisiciones ni promoción.")
    try:
        from lithiumscope.model_2.fine_tuning.pipeline import run_candidate_refinement
        from lithiumscope.cli.training.training_summary import print_outcome
        from lithiumscope.resources.detection.device import detect_device
        device=detect_device(prefer_gpu=False)
        device_summary(device)
        with training_session("fine_tuning"),run_log("training","model_2_candidate_refinement"):
            outcome=run_candidate_refinement(device)
            register_training_run("model_2",outcome.run_dir)
        if outcome.winner:
            print_outcome(outcome,"Fine-tuning M2")
        elif not outcome.failed and not outcome.ranking.empty:
            from lithiumscope.model_2.preparation.targeted.evidence import read_json
            record=read_json(outcome.run_dir/"run.json")
            state="OK" if record["state"]=="completed" else "INCOMPLETO"
            print(f"[{state}] M2 sin nuevo candidato | Evidencias: {outcome.run_dir}")
        else:
            print(f"[INCOMPLETO] Fine-tuning M2 | Evidencias: {outcome.run_dir}")
    except (OSError,ValueError,RuntimeError,KeyError,ImportError,AssertionError,TypeError) as exc:
        get_logger("cli.fine_tuning").exception("M2 refinement failed")
        print(f"[BLOQUEADO] Fine-tuning M2: {exc}")
        print("Checkpoints conservados; verifique el bloqueo antes de reanudar.")
    except KeyboardInterrupt:
        print("[CANCELADO] Fine-tuning M2 interrumpido; checkpoints conservados.")
    return None


def run() -> bool | None:
    print("\nFINE-TUNING")
    print("1. Modelo 1 — Predicción de Li")
    print("2. Modelo 2 — Prospectividad espacial")
    print("3. Ambos modelos")
    print("0. Volver")
    choice = choose("Seleccione fine-tuning [0-3]: ", set("0123"))
    if choice == "0":
        return False
    clear_screen()
    if choice == "1":
        return _run_m1()
    if choice == "2":
        return _run_m2()
    print("[PENDIENTE] Fine-tuning simultáneo de ambos modelos no implementado.")
    print("No se entrenó ningún modelo ni se modificaron los modelos activos.")
    return None
