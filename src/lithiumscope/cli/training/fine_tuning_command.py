"""Run the selected fine-tuning workflow without additional menus."""
from __future__ import annotations

from lithiumscope.cli.display import clear_screen, device_summary
from lithiumscope.cli.prompts import choose


def _run_m1():
    from lithiumscope.core.logging.session import run_log, get_logger

    print("FINE-TUNING M1 | XGBOOST · DOMINIO ACADÉMICO")
    print("Dominio fijo de referencia; mismas asignaciones externas retenidas; sin promoción.")
    try:
        from lithiumscope.model_1.fine_tuning.pipeline import run_candidate_refinement
        from lithiumscope.cli.train_command import _print_outcome
        from lithiumscope.resources.detection.device import detect_device
        device = detect_device(prefer_gpu=False)
        device_summary(device)
        with run_log("training", "model_1_candidate_refinement"):
            outcome = run_candidate_refinement(device)
        _print_outcome(outcome, "Fine-tuning M1")
    except (OSError, ValueError, RuntimeError, KeyError, ImportError, AssertionError, TypeError) as exc:
        get_logger("cli.fine_tuning").exception("M1 refinement failed")
        print(f"[BLOQUEADO] Fine-tuning M1: {exc}")
        print("Checkpoints conservados. El mismo flujo verificará el estado al volver a ejecutarse.")
    except KeyboardInterrupt:
        print("[CANCELADO] Fine-tuning M1 interrumpido; checkpoints conservados.")
    print("Los modelos activos no se modifican durante esta campaña.")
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
    print("[PENDIENTE] Fine-tuning de M2 y ambos modelos no implementado.")
    print("No se entrenó ningún modelo ni se modificaron los modelos activos.")
    return None
