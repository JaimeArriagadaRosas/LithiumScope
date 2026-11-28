"""Single evidence maintenance flow; initially diagnostic-only."""
from __future__ import annotations


def run() -> None:
    from lithiumscope.results.packaging.audit import run_audit

    print("\nEMPAQUETADO Y LIMPIEZA")
    print("[ETAPA 1] Diagnóstico e inventario de evidencias")
    print("Inventariando archivos locales, dependencias y privacidad...")
    directory, report = run_audit()
    print(f"Estado: {report['state']} | Archivos: {report['files']} | "
          f"Vínculos: {report['dependency_links']} | Revisar tests: {report['review_test_runs']}")
    print(f"Evidencias: {directory}")
    print("No se eliminaron ni movieron archivos de entrada.")
    print("Fin del flujo actual. Limpieza y empaquetado pendientes de implementación.")
