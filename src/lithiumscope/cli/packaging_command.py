"""Explicit maintenance menu; initially only diagnostics are enabled."""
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
    if choice == "1":
        from lithiumscope.results.packaging.audit import run_audit
        print("Inventariando archivos locales y dependencias; sin limpieza ni entrenamiento...")
        directory, report = run_audit()
        print(f"Estado: {report['state']} | Archivos: {report['files']} | "
              f"Vínculos: {report['dependency_links']} | Revisar tests: {report['review_test_runs']}")
        print(f"Evidencias: {directory}")
        print("No se eliminaron ni movieron archivos de entrada.")
        return None
    print("[PENDIENTE] Operación aún no habilitada; no se modificaron archivos.")
    return None
