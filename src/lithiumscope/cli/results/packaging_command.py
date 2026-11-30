"""Single maintenance flow; packaging is deferred until both models finish."""
from __future__ import annotations

from time import monotonic

from lithiumscope.cli.display import clear_screen
from lithiumscope.cli.results.packaging_display import (
    MaintenanceProgress, heading, audit_summary, plan_summary, receipt_summary,
)


def _require_complete(receipt, directory):
    if receipt.get("state") != "complete":
        raise RuntimeError(f"Operación no completada ({receipt.get('state', 'unknown')}); revise {directory}")


def run(*, preview_only: bool = False) -> None:
    from lithiumscope.results.packaging.audit import run_audit
    from lithiumscope.results.packaging.cache_cleanup import (
        CONFIRMATION, plan_cache_cleanup, apply_cache_cleanup,
    )

    started = monotonic()
    clear_screen()
    heading("LITHIUMSCOPE | EMPAQUETADO Y LIMPIEZA")
    mode = "solo diagnóstico" if preview_only else "mantenimiento automático conservador"
    print(f"Modo: {mode} | Empaquetado: aplazado")
    print("  Histórico excluido de mutaciones; fuentes científicas intactas.")
    print("  01 Inventario y diagnóstico")
    print("  02 Limpieza regenerable y directorios residuales")
    print("  03 Selección y reparación de resultados operativos")
    print("  04 Compactación operativa reversible")
    print("  05 Verificación integral                    [DISPONIBLE]")
    progress = MaintenanceProgress()
    receipts = []
    directory = None
    closure_attempted = False
    try:
        heading("[ETAPA 1] INVENTARIO Y DIAGNÓSTICO")
        directory, report = run_audit(progress=progress)
        progress.finish()
        audit_summary(report, directory)
        heading("[ETAPA 2] VISTA PREVIA")
        progress("preview", None, None, "Verificación del inventario y entradas protegidas")
        output, plan, identity = plan_cache_cleanup(directory, progress=progress)
        progress.finish()
        plan_summary(plan, output)
        if plan["files"] or plan["directories"]:
            if not preview_only:
                print("[AUTO] Limpieza de caché regenerable verificada.")
                heading("[ETAPA 2] EJECUCIÓN Y VERIFICACIÓN")
                progress("check", None, None, "Verificación previa de seguridad")
                receipts.append(("cache", output))
                receipt = apply_cache_cleanup(output, identity, CONFIRMATION, progress=progress)
                progress.finish()
                _require_complete(receipt, output)
                receipt_summary(receipt, output)
            else:
                print("[DIAGNÓSTICO] No se eliminaron archivos ni directorios.")
        else:
            print("[OK] No hay candidatos elegibles para esta etapa.")
        heading("[ETAPA 3] REPARACIÓN OPERATIVA TEMPORAL")
        from lithiumscope.results.packaging.operational_repair import refresh_operational_views
        report = refresh_operational_views(directory, preview_only=preview_only, progress=progress)
        progress.finish(success=report["state"] in {"complete", "preview"})
        print(f"  Estado: {report['state']}")
        for key, item in report["selected"].items():
            print(f"    {key}: {item['run_id']}")
        if not preview_only:
            print(f"  Informes: {report['directory']}")
            for key, item in report["reports"].items():
                print(f"    {key}: {item['state']} | omisiones: {len(item['omissions'])}")
        heading("[ETAPA 4] COMPACTACIÓN OPERATIVA REVERSIBLE")
        if not preview_only and report["state"] in {"complete", "partial"}:
            from lithiumscope.results.packaging.operational_retention import compact_operational
            compact_path, compact = compact_operational(directory, report["selected"], reports=report["reports"])
            if compact_path is not None:
                receipts.append(("operational", compact_path))
                _require_complete(compact, compact_path)
                print(f"  Originales compactados: {compact['removed']} | Tablas nuevas: {compact['generated']}")
                print(f"  ZIP recuperable y recibo: {compact_path}")
                # Refresh the view from the new compact files, not removed source paths.
                refreshed, _ = run_audit(progress=progress)
                report = refresh_operational_views(refreshed, progress=progress)
                progress.finish(success=report["state"] == "complete")
            else:
                print("  No hay candidatos seguros de compactación.")
        print("  Histórico, modelos y fuentes científicas protegidas: sin cambios.")
        if report["state"] == "partial":
            print("[AVISO] Algunas tablas no se pudieron reconstruir; revise Omisiones y manifest.json.")
        heading("[ETAPA 5] VERIFICACIÓN INTEGRAL")
        from lithiumscope.results.organization.verification import verify_maintenance
        from lithiumscope.cli.results.packaging_display import closure_summary
        progress("closure_start", None, None, "Validación de comprobantes e inventario posterior")
        closure_attempted = True
        closure_path, closure = verify_maintenance(directory, receipts, progress=progress)
        progress.finish(success=closure["state"] != "blocked")
        closure_summary(closure, closure_path)
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, AttributeError) as exc:
        progress.finish(success=False)
        print(f"[BLOQUEADO] Mantenimiento: {exc}")
    except (EOFError, KeyboardInterrupt):
        progress.finish(success=False)
        print("[CANCELADO] Revise los journals y comprobantes de cualquier operación iniciada.")
    finally:
        progress.finish(success=False)
        if directory is not None and not closure_attempted:
            try:
                from lithiumscope.results.organization.verification import verify_maintenance
                from lithiumscope.cli.results.packaging_display import closure_summary
                heading("[CIERRE DE DIAGNÓSTICO] OPERACIÓN INTERRUMPIDA")
                closure_path, closure = verify_maintenance(directory, receipts, progress=progress,
                                                           interrupted=True)
                progress.finish(success=False)
                closure_summary(closure, closure_path)
            except (OSError, ValueError, RuntimeError, KeyError, TypeError, AttributeError, EOFError, KeyboardInterrupt) as exc:
                progress.finish(success=False)
                print(f"[BLOQUEADO] No se pudo completar el diagnóstico: {exc}")
                print("Conserve el inventario inicial, los journals y los comprobantes.")
    seconds = int(monotonic() - started)
    print(f"\nDuración total: {seconds // 60:02d}:{seconds % 60:02d}")
    print("\nEmpaquetado definitivo aplazado hasta cerrar ambos modelos. El fine-tuning se valida por separado.")
