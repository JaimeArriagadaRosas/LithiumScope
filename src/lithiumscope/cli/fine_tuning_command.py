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
        print("[PENDIENTE] M1: falta revisar la competencia y congelar el plan científico.")
    else:
        print("[PENDIENTE] Fine-tuning de M2 y ambos modelos no implementado.")
    print("No se entrenó ningún modelo ni se modificaron artefactos.")
    return None
