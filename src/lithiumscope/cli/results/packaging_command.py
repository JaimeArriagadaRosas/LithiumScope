"""Single evidence maintenance flow; each destructive step requires confirmation."""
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
    print("[ETAPA 2.1] Vista previa de cachés regenerables")
    from lithiumscope.results.packaging.cache_cleanup import (
        CONFIRMATION, plan_cache_cleanup, apply_cache_cleanup,
    )
    try:
        output, plan, identity = plan_cache_cleanup(directory)
        print(f"Candidatos: {plan['files']} | Bytes: {plan['bytes']:,} | "
              f"Entradas protegidas verificadas: {len(plan['critical_inputs'])}")
        for name, count in sorted(plan["categories"].items()):
            print(f"  {name}: {count}")
        print(f"Plan: {output / 'plan.json'}")
        if plan["files"]:
            print("Cierre otros procesos de Python/pytest/Ruff del proyecto antes de confirmar.")
            answer = input(f"Escriba {CONFIRMATION} para borrar solo estos archivos (Enter cancela): ").strip()
            if answer == CONFIRMATION:
                receipt = apply_cache_cleanup(output, identity, answer)
                print(f"Estado: {receipt['state']} | Eliminados: {receipt['files_removed']} | "
                      f"Bytes: {receipt['bytes_removed']:,} | Omitidos: {receipt['files_skipped']}")
                print(f"Comprobante: {output / 'receipt.json'}")
            else:
                print("[CANCELADO] No se eliminaron archivos.")
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        print(f"[BLOQUEADO] Limpieza de caché: {exc}")
    except (EOFError, KeyboardInterrupt):
        print("[CANCELADO] Revise el comprobante si se inició la limpieza.")
    print("Fin del flujo actual. Reorganización de logs/results y empaquetado pendientes de implementación.")
