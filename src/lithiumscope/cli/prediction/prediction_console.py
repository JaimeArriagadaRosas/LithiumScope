"""Terminal presentation of prediction progress and compact result summaries."""
from pathlib import Path
from time import monotonic
import json
import math

from lithiumscope.cli.shared.display import clear_screen, header
from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.scientific.integration.decision import calculate_decision
from lithiumscope.runtime.console_status import Spinner


class PredictionConsole:
    def __init__(self, title):
        self.title = title
        self.started = monotonic()
        self.number = 0
        self.active = None
        self.warnings = 0

    def open(self):
        clear_screen()
        header()
        print(self.title)
        print("=" * 52, flush=True)

    def __call__(self, state, stage):
        if state == "start":
            self.number += 1
            self.prefix = f"{self.number:02d} | {stage.name}"
            self.stage_started = monotonic()
            self.active = Spinner("[EN CURSO] " + self._message(stage)).start()
        elif state == "update":
            if self.active:
                self.active.update("[EN CURSO] " + self._message(stage, bar=True))
        elif self.active:
            elapsed = monotonic() - self.stage_started
            message = f"{self._message(stage)} | {elapsed:.1f} s"
            if state == "error":
                self.active.fail(message)
            elif state == "warning":
                self.warnings += 1
                self.active.warn(message)
            else:
                self.active.succeed(message)
            self.active = None

    def _message(self, stage, *, bar=False):
        message = self.prefix
        if bar and stage.total and stage.completed is not None:
            fraction = min(1., max(0., stage.completed / stage.total))
            width = 12
            filled = int(fraction * width)
            message += " | [" + "#" * filled + "-" * (width - filled) + f"] {fraction:.0%}"
        return message + (" | " + stage.detail if stage.detail else "")

    def completed(self):
        status = f" | {self.warnings} etapas con avisos" if self.warnings else ""
        print(f"\nPROCESAMIENTO FINALIZADO | {monotonic() - self.started:.1f} s{status}", flush=True)


def number(value, decimals=3):
    try:
        value = float(value)
        if math.isfinite(value):
            return f"{value:.{decimals}f}"
    except (TypeError, ValueError):
        pass
    return "N/D"


def display_path(path):
    path = Path(path)
    try:
        return str(path.resolve().relative_to(PROJECT_ROOT.resolve()))
    except ValueError:
        return str(path)


def _metrics(label, values, fields):
    print(label)
    if not values:
        print("  Sin referencias observadas suficientes para calcular métricas.")
        return
    print("  " + " | ".join(f"{title}: {number(values.get(key))}{unit}"
                            for key, title, unit in fields))
    if values.get("n") is not None:
        print(f"  Referencias observadas: {values['n']}")


def integrated_summary(result):
    manifest = json.loads(result.manifest_path.read_text(encoding="utf-8"))
    counts = manifest["counts"]
    print("\nRESULTADOS PREDICTIVOS")
    print("=" * 52)
    print(f"Casos: M1 {counts['model_1_cases']} | M2 {counts['model_2_cases']} | "
          f"Emparejados {counts['paired_cases']}")
    print("Métricas sobre las referencias de esta ejecución:")
    _metrics("Modelo 1 - Concentración de litio", result.model_1_metrics,
             (("rmse", "RMSE", " ppm"), ("mae", "MAE", " ppm"), ("r2", "R²", "")))
    _metrics("Modelo 2 - Prospectividad espacial", result.model_2_metrics,
             (("roc_auc", "ROC-AUC", ""), ("average_precision", "AP", ""),
              ("balanced_accuracy", "Balanced Acc.", "")))
    m2 = result.model_2_metrics
    print(f"  Umbral operativo: {number(manifest['thresholds']['model_2_classification_score'])} | "
          f"Clasificados positivos: {counts['model_2_predicted_positive']}")
    if all(k in m2 for k in ("tp", "fp", "tn", "fn")):
        print(f"  VP: {m2['tp']} | FP: {m2['fp']} | VN: {m2['tn']} | FN: {m2['fn']}")
    decision = calculate_decision(result.paired)
    print("\nSELECCIÓN INTEGRADA")
    if not decision.selected.empty:
        print(f"  Primer puesto geoquímico: {decision.selected.iloc[0].case_id}")
    if decision.winner_id:
        row = decision.selected[decision.selected.case_id.astype(str).eq(decision.winner_id)]
        score = number(row.iloc[0]["_m2_score"]) if not row.empty else "N/D"
        status = {"EXPLORATORY": "exploratoria", "PROVISIONAL": "provisional"}.get(decision.status, "relativa")
        print(f"  Prioridad {status}: {decision.winner_id} | Score M2: {score}")
    else:
        print(f"  Sin prioridad asignada: {decision.reason}")
    for label, frame in (("M1", result.model_1_predictions), ("M2", result.model_2_predictions)):
        if "applicability_warning" in frame:
            count = int(frame["applicability_warning"].astype(str).str.upper().ne("OK").sum())
            if count:
                print(f"  [AVISO] {label}: {count} casos con diagnóstico de aplicabilidad distinto de OK.")
    audit = manifest.get("overlap_audit") or {}
    if audit.get("status"):
        print(f"  Independencia: {audit['status']}")
    print("\nARCHIVOS GENERADOS")
    print(f"  Directorio: {display_path(result.report_path.parent)}")
    for path in (result.report_path, result.workbook_path, result.manifest_path):
        print(f"  {'[OK]' if path.is_file() else '[ERROR]'} {path.name}")
