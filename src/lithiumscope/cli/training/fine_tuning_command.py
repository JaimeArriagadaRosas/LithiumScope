"""Fine-tuning menu; no implicit execution before scientific authorization."""
from __future__ import annotations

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
    if choice == "1":
        from lithiumscope.model_1.fine_tuning.pipeline import prepare_refinement
        from lithiumscope.core.logging.session import run_log
        try:
            with run_log("diagnostics", "model_1_refinement_preflight"):
                report = prepare_refinement()
            print(f"[OK] Preparación M1: {report}")
        except (OSError, ValueError, RuntimeError, KeyError) as exc:
            print(f"[BLOQUEADO] Preparación M1: {exc}")
        print("[PENDIENTE] Ejecución de fine-tuning: requiere validación y autorización científica.")
    else:
        print("[PENDIENTE] Fine-tuning de M2 y ambos modelos no implementado.")
    print("No se entrenó ningún modelo ni se modificaron artefactos.")
    return None
