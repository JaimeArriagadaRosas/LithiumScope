"""Console-only rendering of real evidence maintenance progress."""
from __future__ import annotations

import sys
from time import monotonic

from lithiumscope.runtime.console_status import Spinner


def number(value):
    return f"{value:,}".replace(",", ".")


def state_label(value):
    return {"complete": "COMPLETO", "partial": "PARCIAL — requiere revisión",
            "interrupted": "INTERRUMPIDO", "blocked": "BLOQUEADO", "blocked_protected_input_changed": "BLOQUEADO — integridad"}.get(value, value)


def mb(value):
    return f"{value / 1e6:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".") + " MB"


class MaintenanceProgress:
    def __init__(self):
        self.stage = None
        self.spinner = None
        self.started = self.updated = monotonic()
        self.last = ""
        self.terminal = sys.stdout.isatty()

    def __call__(self, stage, done, total, detail):
        now = monotonic()
        if self.stage != stage:
            self.finish()
            self.stage = stage
            self.started = self.updated = now
            self.last = detail
            self.spinner = Spinner(detail).start()
        elapsed = int(now - self.started)
        count = "" if done is None else number(done)
        if total is not None and done is not None:
            fraction = done / total if total else 1.
            filled = min(20, int(fraction * 20))
            count = f"[{'#' * filled}{'-' * (20 - filled)}] {count}/{number(total)} {format(fraction, '.1%').replace('.', ',')}"
        self.last = f"{detail} | {count} | {elapsed // 60:02d}:{elapsed % 60:02d}" if count else detail
        self.spinner.update(self.last)
        if not self.terminal and (now - self.updated >= 2 or (total is not None and done == total)):
            print(self.last, flush=True)
            self.updated = now

    def finish(self, *, success=True):
        if self.spinner:
            if success:
                self.spinner.succeed(self.last)
            else:
                self.spinner.stop(self.last)
        self.spinner = None
        self.stage = None


def heading(title):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def audit_summary(report, directory):
    print(f"  Estado                  : {state_label(report['state'])}")
    print(f"  Archivos inventariados  : {number(report['files'])}")
    print(f"  Vínculos detectados     : {number(report['dependency_links'])}")
    print(f"  Dependencias pendientes : {report.get('unresolved_dependencies', 'N/D')}")
    for kind, count in sorted(report.get("unresolved_by_kind", {}).items()):
        label = {"configuration_reference": "Rutas de configuración", "path_reference": "Rutas explícitas",
                 "unresolved_pattern": "Patrones sin coincidencia", "artifact_hash": "Artefactos con hash",
                 "metadata_hash_reference": "Identidades hash"}.get(kind, kind)
        print(f"    {label:28s} {number(count)}")
    for kind, count in sorted(report.get("dependency_review_counts", {}).items()):
        label = {"current_expansion_disabled": "Expansión M2 desactivada",
                 "current_prospective_disabled": "Evaluación prospectiva desactivada",
                 "acquisition_checkpoint_or_failure_output": "Salidas de adquisición",
                 "alternate_783_cohort_unavailable": "Cohorte alternativa 783",
                 "unresolved_requires_review": "Pendiente de revisión"}.get(kind, kind)
        print(f"    {label:32s} {number(count)}")
    print(f"  Duplicados exactos      : {report.get('duplicate_groups', 'N/D')}")
    if "duplicate_review_categories" in report:
        print("  Duplicados autorizados para eliminación: ninguno")
    if "result_groups" in report:
        print(f"  Conjuntos de resultados : {number(report['result_groups'])}")
        for layout, count in sorted(report["result_layout_counts"].items()):
            print(f"    {layout:32s} {number(count)}")
    print(f"  Evidencias              : {directory}")
    print("No se eliminaron ni movieron archivos de entrada.")


def plan_summary(plan, output):
    print(f"  Archivos candidatos     : {number(plan['files'])}")
    print(f"  Espacio recuperable     : {mb(plan['bytes'])}")
    print(f"  Directorios candidatos  : {len(plan['directories'])}")
    print(f"  Entradas protegidas     : {len(plan['critical_inputs'])}")
    print(f"  Archivos excluidos      : {sum(plan['skipped'].values())}")
    for name, count in sorted(plan["categories"].items()):
        print(f"    {name:20s} {number(count)}")
    roots = sorted({path.split('/')[0] for path in plan["directories"]})
    print("  Raíces a revisar        : " + (", ".join(roots) or "ninguna"))
    print(f"  Plan                    : {output / 'plan.json'}")


def receipt_summary(receipt, output):
    heading("RESUMEN DE LIMPIEZA")
    print(f"  Estado                  : {state_label(receipt['state'])}")
    print(f"  Archivos eliminados     : {number(receipt['files_removed'])}")
    print(f"  Espacio recuperado      : {mb(receipt['bytes_removed'])}")
    print(f"  Archivos omitidos       : {number(receipt['files_skipped'])}")
    print(f"  Directorios retirados   : {receipt['directories_removed']}")
    print(f"  Directorios omitidos    : {receipt['directories_skipped']}")
    verified = receipt["critical_inputs_verified"]
    print(f"  Integridad protegida    : {'OK' if verified else 'ERROR'} ({receipt['critical_input_count']} entradas)")
    print(f"  Evidencias científicas eliminadas : {receipt['scientific_files_removed']}")
    print(f"  Comprobante             : {output / 'receipt.json'}")
    print(f"  Registro                : {output / 'journal.jsonl'}")


def migration_summary(plan, output):
    print(f"  Conjuntos históricos    : {number(plan['group_count'])}")
    print(f"  Conjuntos para copia    : {number(plan['copy_preview_groups'])}")
    print(f"  Archivos para copia     : {number(plan['copy_preview_files'])}")
    print(f"  Tamaño de copia prevista: {mb(plan['copy_preview_bytes'])}")
    print(f"  Conjuntos bloqueados    : {number(plan['blocked_groups'])}")
    print(f"  Fixtures para revisión  : {number(plan['fixture_review_groups'])}")
    print(f"  Plan                    : {output / 'plan.json'}")
    print("  Solo diagnóstico: no se copiaron, movieron ni eliminaron originales.")


def copy_summary(receipt, output):
    heading("RESUMEN DE IMPORTACIÓN HISTÓRICA")
    print(f"  Estado                  : {state_label(receipt['state'])}")
    print(f"  Archivos copiados       : {number(receipt['files_copied'])}")
    print(f"  Tamaño copiado          : {mb(receipt['bytes_copied'])}")
    print(f"  Conjuntos sellados      : {len(receipt['sealed_groups'])}")
    print(f"  Índice actualizado      : {'OK' if receipt['index_updated'] else 'PENDIENTE'}")
    print(f"  Entradas protegidas     : {'OK' if receipt['protected_inputs_verified'] else 'ERROR'}")
    print("  Originales eliminados  : 0")
    print(f"  Comprobante             : {output / 'copy_receipt.json'}")


def closure_summary(report, directory):
    print(f"  Estado                  : {state_label(report['state'])}")
    print(f"  Archivos comparados     : {number(report['stable_baseline_files'])}")
    if report.get("flow_interrupted"):
        print("  Flujo de mantenimiento  : INTERRUMPIDO")
    if not report.get("critical_inventory_verified", True):
        print("  Entradas críticas       : INVENTARIO NO VERIFICADO")
    else:
        print(f"  Entradas críticas       : {report['critical_inputs_verified']}/{report['critical_input_count']}")
    print(f"  Traslados verificados    : {number(report['relocated_files_verified'])}")
    print(f"  Copias de logs          : {number(report['copied_logs_verified'])}")
    print(f"  Cambios inesperados     : {len(report['unexpected_changes'])}")
    print(f"  Dependencias pendientes : {report['remaining_dependencies']}")
    print(f"  Dependencias nuevas     : {len(report['new_unresolved_dependencies'])}")
    print(f"  Incidencias nuevas      : {len(report['new_inventory_or_record_issues'])}")
    print(f"  Informe                 : {directory / 'verification.json'}")
