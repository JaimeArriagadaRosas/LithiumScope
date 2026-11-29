"""Fine-tuning menu; no implicit execution before scientific authorization."""
from __future__ import annotations

from lithiumscope.cli.display import clear_screen
from lithiumscope.cli.prompts import choose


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
        from lithiumscope.core.logging.session import run_log, get_logger
        try:
            from lithiumscope.model_1.fine_tuning.pipeline import prepare_refinement
            with run_log("diagnostics", "model_1_refinement_preflight"):
                report = prepare_refinement()
            print(f"[OK] Preparación M1: {report}")
        except (OSError, ValueError, RuntimeError, KeyError, ImportError, AssertionError, TypeError) as exc:
            get_logger("cli.fine_tuning").exception("M1 refinement preflight failed")
            print(f"[BLOQUEADO] Preparación M1: {exc}")
        except KeyboardInterrupt:
            print("[CANCELADO] Preparación M1 interrumpida.")
        print("[PENDIENTE] Ejecución de fine-tuning: requiere validación y autorización científica.")
    else:
        print("[PENDIENTE] Fine-tuning de M2 y ambos modelos no implementado.")
    print("No se entrenó ningún modelo ni se modificaron los modelos activos.")
    return None
