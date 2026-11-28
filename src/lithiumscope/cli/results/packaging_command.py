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


def run() -> None:
    from lithiumscope.results.packaging.audit import run_audit
    from lithiumscope.results.packaging.cache_cleanup import (
        CONFIRMATION, plan_cache_cleanup, apply_cache_cleanup,
    )

    started = monotonic()
    clear_screen()
    heading("LITHIUMSCOPE | EMPAQUETADO Y LIMPIEZA")
    print("Modo: limpieza y organización | Empaquetado: aplazado")
    print("  01 Inventario y diagnóstico")
    print("  02 Limpieza regenerable y directorios residuales")
    print("  03 Dependencias y duplicados                [DIAGNÓSTICO]")
    print("  04 Reorganización de logs y results         [VISTA PREVIA]")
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
            print("Cierre otros procesos de Python/pytest/Ruff del proyecto antes de confirmar.")
            answer = input(f"Escriba {CONFIRMATION} (Enter cancela): ").strip()
            if answer == CONFIRMATION:
                heading("[ETAPA 2] EJECUCIÓN Y VERIFICACIÓN")
                progress("check", None, None, "Verificación previa de seguridad")
                receipts.append(("cache", output))
                receipt = apply_cache_cleanup(output, identity, answer, progress=progress)
                progress.finish()
                _require_complete(receipt, output)
                receipt_summary(receipt, output)
            else:
                print("[CANCELADO] No se eliminaron archivos ni directorios.")
        else:
            print("[OK] No hay candidatos elegibles para esta etapa.")
        heading("[ETAPA 3] PLAN DE MIGRACIÓN HISTÓRICA")
        from lithiumscope.results.packaging.log_migration import plan_log_migration
        from lithiumscope.cli.results.packaging_display import migration_summary
        progress("migration_preview", None, None, "Verificación de conjuntos históricos")
        migration_path, migration_plan = plan_log_migration(directory, progress=progress)
        progress.finish()
        migration_summary(migration_plan, migration_path)
        from lithiumscope.results.packaging.log_retirement import plan_log_retirement
        retirement_path, retirement_plan, retirement_identity = plan_log_retirement(directory, progress=progress)
        progress.finish()
        print(f"  Importaciones previas revisadas: {retirement_plan['groups_reviewed']}")
        print(f"  Grupos para revisión de retirada: {retirement_plan['groups_for_manual_retirement_review']}")
        print(f"  Plan de retirada (sin borrado): {retirement_path / 'plan.json'}")
        if retirement_plan["groups_for_manual_retirement_review"]:
            from lithiumscope.results.packaging.log_retirement import CONFIRM_RETIREMENT, apply_log_retirement
            print("Retire únicamente originales de logs ya copiados y revisados; cierre otros procesos.")
            answer = input(f"Escriba {CONFIRM_RETIREMENT} (Enter omite): ").strip()
            if answer == CONFIRM_RETIREMENT:
                receipts.append(("log_retirement", retirement_path))
                receipt = apply_log_retirement(retirement_path, retirement_identity, answer, progress=progress)
                progress.finish()
                _require_complete(receipt, retirement_path)
                print(f"  Originales de logs retirados: {receipt['files_removed']}")
                print(f"  Comprobante: {retirement_path / 'retirement_receipt.json'}")
        if migration_plan["copy_preview_groups"]:
            from lithiumscope.core.reproducibility import canonical_json_hash
            from lithiumscope.results.packaging.log_copy import CONFIRM_COPY, apply_log_copy
            answer = input(f"Escriba {CONFIRM_COPY} para copiar sin borrar originales (Enter omite): ").strip()
            if answer == CONFIRM_COPY:
                heading("[ETAPA 3] COPIA Y VERIFICACIÓN")
                receipts.append(("log_copy", migration_path))
                receipt = apply_log_copy(migration_path, canonical_json_hash(migration_plan), answer,
                                         progress=progress)
                progress.finish()
                from lithiumscope.cli.results.packaging_display import copy_summary
                _require_complete(receipt, migration_path)
                copy_summary(receipt, migration_path)
            else:
                print("[OMITIDO] No se copiaron registros históricos.")
        from lithiumscope.results.organization.fixtures import plan_fixtures, archive_fixtures, CONFIRM_FIXTURES
        fixture_path, fixture_plan, fixture_identity = plan_fixtures(directory)
        print(f"  Conjuntos de fixtures elegibles: {fixture_plan['eligible_groups']}")
        print(f"  Plan de fixtures: {fixture_path / 'plan.json'}")
        if fixture_plan["eligible_groups"]:
            for group in fixture_plan["groups"]:
                if group["decision"] == "review_for_archival":
                    print(f"    {group['source']}")
            answer = input(f"Escriba {CONFIRM_FIXTURES} (Enter omite): ").strip()
            if answer == CONFIRM_FIXTURES:
                receipts.append(("fixtures", fixture_path))
                receipt = archive_fixtures(fixture_path, fixture_identity, answer, progress=progress)
                progress.finish()
                _require_complete(receipt, fixture_path)
                print(f"  Fixtures trasladados: {receipt['files_moved']}")
                print(f"  Comprobante: {fixture_path / 'receipt.json'}")
        heading("[ETAPA 4] REORGANIZACIÓN DE RESULTADOS")
        from lithiumscope.results.organization.migration import plan_result_migration
        from lithiumscope.results.organization.relocation import CONFIRM_RELOCATION, apply_result_migration
        progress("result_preview", None, None, "Revisión de productores y conjuntos completos")
        result_path, result_plan, result_identity = plan_result_migration(directory)
        progress.finish()
        print(f"  Conjuntos elegibles: {result_plan['eligible_groups']}")
        print(f"  Plan: {result_path / 'plan.json'}")
        if result_plan["eligible_groups"]:
            for group in result_plan["groups"]:
                if group["decision"] == "review_for_relocation":
                    print(f"    {group['source']} -> {group['destination']}")
            answer = input(f"Escriba {CONFIRM_RELOCATION} (Enter omite): ").strip()
            if answer == CONFIRM_RELOCATION:
                receipts.append(("results", result_path))
                receipt = apply_result_migration(result_path, result_identity, answer, progress=progress)
                progress.finish()
                _require_complete(receipt, result_path)
                print(f"  Archivos trasladados: {receipt['files_moved']}")
                print(f"  Comprobante: {result_path / 'receipt.json'}")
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
    print(f"\nDuración total (incluye confirmación): {seconds // 60:02d}:{seconds % 60:02d}")
    print("\nFine-tuning y empaquetado definitivo aplazados hasta validar el mantenimiento.")
