"""Explicit maintenance menu; initially only diagnostics are planned."""
from __future__ import annotations

from lithiumscope.cli.prompts import choose


def run() -> bool | None:
    print("\nEMPAQUETADO Y LIMPIEZA")
    print("1. Diagnóstico e inventario de evidencias")
    print("2. Limpieza de evidencias obsoletas")
    print("3. Empaquetado de la versión final")
    print("4. Empaquetado de antecedentes históricos")
    print("5. Verificación de paquetes")
    print("0. Volver")
    choice = choose("Seleccione una opción [0-5]: ", set("012345"))
    if choice == "0":
        return False
    print("[PENDIENTE] Operación aún no habilitada; no se modificaron archivos.")
    return None
