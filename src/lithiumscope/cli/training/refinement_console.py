"""Presentation-only adapter for M1 campaign output; never changes scientific state."""
from __future__ import annotations

from contextlib import contextmanager, redirect_stdout
import logging
import re
import shutil
import sys
import threading
from time import monotonic

_TRIAL = re.compile(r"^\[(ESPACIAL|ACADEMICO)\] (\w+) \| fold (\d+) \| trials terminados (\d+)/(\d+)$")
_FOLD = re.compile(r"^\[(ESPACIAL|ACADEMICO)\] (\w+) \| fold (\d+)/(\d+)$")
_FINISHED = re.compile(r"^\[(OK|RECUPERADO)\] (\w+) \| fold (\d+) \| RMSE=([0-9.eE+-]+)$")
_STAGE = re.compile(r"^\[(INICIO|OK|INTERRUMPIDO)\] (spatial_refinement|academic_refinement|chemical_extrapolation) \| (\w+) \| (.+)$")
_NUMBER = r"[+-]?(?:\d+(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?"
_RESULT = re.compile(rf"Trial (\d+) finished with value: ({_NUMBER})(?=\s|[.,;]|$)")
_BEST = re.compile(rf"Best is trial (\d+) with value: ({_NUMBER})(?=\s|[.,;]|$)")
_PRUNED = re.compile(r"Trial (\d+) pruned")
_FAILED = re.compile(r"Trial (\d+) failed")
_RIDGE = re.compile(r"^\[RIDGE\] fold (\d+) \| perfil (\d+)/(\d+) \| (.+)$")
_ROBUST = re.compile(r"^\[(OK|RECUPERADO)\] robustez \| (.+) \| semilla (\d+) \| fold (\d+)$")
_STAGES = {"spatial_refinement": "01 OPTIMIZACIÓN ESPACIAL",
           "chemical_extrapolation": "02 EXTRAPOLACIÓN QUÍMICA",
           "academic_refinement": "04 OPTIMIZACIÓN ACADÉMICA"}
_LABELS = {"random_forest": "Random Forest", "hist_gradient_boosting": "HistGradientBoosting",
           "catboost": "CatBoost", "chemical_ridge": "Ridge químico"}


def _bar(done, total):
    filled = 20 * done // total if total else 0
    return "[" + "#" * filled + "-" * (20 - filled) + "]"


class CampaignConsole:
    """Compact progress view. Raw lines remain in the operation logging stream."""

    def __init__(self, stream, logger):
        self.stream = stream
        self.logger = logger
        self.interactive = stream.isatty()
        self.lock = threading.RLock()
        self.width = 0
        self.stage = None
        self.family = None
        self.fold = None
        self.trials = {}
        self.metrics = {}
        self.robust = set()
        self.data = {}
        self.last_progress = None
        self.started = monotonic()
        self.family_total = None

    def _clear(self):
        if self.width:
            self.stream.write("\r" + " " * self.width + "\r")
            self.width = 0

    def line(self, value):
        self._clear()
        self.stream.write(value + "\n")
        self.stream.flush()

    def status(self, value):
        if self.interactive:
            self._clear()
            limit = max(20, shutil.get_terminal_size((100, 24)).columns - 1)
            value = value[:limit]
            self.stream.write("\r" + value)
            self.width = len(value)
            self.stream.flush()
        elif value != self.last_progress:
            self.line(value)
        self.last_progress = value

    def _trial_record(self, fold):
        return self.trials.setdefault(fold, {"done": 0, "total": 16, "best": None,
                                             "complete": set(), "pruned": set(), "failed": set()})

    def optuna(self, message, level):
        with self.lock:
            if self.fold is not None:
                row = self._trial_record(self.fold)
                for pattern, key in ((_RESULT, "complete"), (_PRUNED, "pruned"), (_FAILED, "failed")):
                    match = pattern.search(message)
                    if match:
                        row[key].add(int(match[1]))
                best = _BEST.search(message)
                if best:
                    row["best"] = float(best[2])
            if level >= logging.WARNING:
                self.line("[OPTUNA] " + message.splitlines()[0])

    def _show_trial(self, protocol, family, fold, done, total):
        self.fold = fold
        self.family_total = total * 5
        row = self._trial_record(fold)
        row.update(done=done, total=total)
        # Fold totals count terminal trials, not the upper bound on individual fits.
        best = "—" if row["best"] is None else f'{row["best"]:.6f}'
        label = "RMSE interno" if protocol == "ACADEMICO" else "Objetivo interno"
        overall = sum(item["done"] for item in self.trials.values())
        value = f"{_LABELS.get(family, family)} | fold {fold}/5 | {_bar(done, total)} {done}/{total}"
        value += f" | {label}: {best} | familia {overall}/{self.family_total}"
        if self.interactive or done in (0, total) or done % 4 == 0:
            self.status(value)

    def _summary(self, detail):
        self.line("")
        self.line(f"[OK] {_LABELS.get(self.family, self.family)} | {detail}")
        if self.trials:
            attempted = sum(row["done"] for row in self.trials.values())
            self.line(f"Trials terminales: {attempted}/{self.family_total}")
            counts = [sum(len(row[key]) for row in self.trials.values())
                      for key in ("complete", "pruned", "failed")]
            if sum(counts) == attempted and attempted:
                self.line(f"Completos: {counts[0]} | Podados: {counts[1]} | Fallidos: {counts[2]}")
        if self.metrics:
            self.line("Fold     Objetivo interno     RMSE exterior (ppm)")
            for fold, rmse in sorted(self.metrics.items()):
                best = self.trials.get(fold, {}).get("best")
                label = "—" if best is None else f"{best:.6f}"
                self.line(f"{fold:>4}     {label:>15}     {rmse:>19.4f}")
            if len(self.metrics) == 5:
                self.line(f"RMSE medio de folds: {sum(self.metrics.values()) / 5:.4f} ppm")
        self.line("")

    def consume(self, raw):
        with self.lock:
            line = raw.strip()
            if not line:
                return
            self.logger.info("CONSOLE_RAW %s", raw)
            if line.startswith("✓"):
                if "Dataset:" in line:
                    self.data["source"] = line.split("Dataset:", 1)[1].strip()
                elif "Matriz de entrenamiento:" in line:
                    self.data["matrix"] = line.split("Matriz de entrenamiento:", 1)[1].strip()
                elif "Grupos espaciales candidatos:" in line:
                    self.data["groups"] = line.split(":", 1)[1].strip()
                elif not (re.match(r"✓ \d{2}_\w+", line) or line.startswith("✓ CSV:")):
                    self.line(line)
                return
            if line.startswith("[OK] Preflight M1"):
                if self.data:
                    self.line("Datos | " + " | ".join(self.data.values()))
                self.line(line)
                return
            stage = _STAGE.fullmatch(line)
            if stage:
                state, name, family, detail = stage.groups()
                if state == "INICIO":
                    if self.stage != name:
                        self.line("\n" + _STAGES[name])
                    self.stage, self.family, self.fold = name, family, None
                    self.trials, self.metrics = {}, {}
                    self.family_total = None
                    self.line(f"[INICIO] {_LABELS.get(family, family)} | {detail}")
                elif state == "OK":
                    self._summary(detail)
                    self.fold = None
                else:
                    self.line(line)
                return
            match = _FOLD.fullmatch(line)
            if match:
                self.fold = int(match[3])
                self.status(f"{_LABELS.get(match[2], match[2])} | fold {match[3]}/{match[4]} | preparando")
                return
            trial = _TRIAL.fullmatch(line)
            if trial:
                self._show_trial(trial[1], trial[2], *map(int, trial.groups()[2:]))
                return
            finished = _FINISHED.fullmatch(line)
            if finished:
                fold, rmse = int(finished[3]), float(finished[4])
                self.metrics[fold] = rmse
                self.line(f"[{finished[1]}] Fold {fold}/5 | RMSE exterior: {rmse:.4f} ppm")
                return
            ridge = _RIDGE.fullmatch(line)
            if ridge:
                self.status(f"Ridge | fold {ridge[1]}/5 | perfil {ridge[2]}/{ridge[3]} | {ridge[4]}")
                return
            if line.startswith("[INICIO] Robustez espacial:"):
                self.line("\n03 ROBUSTEZ")
                self.line(line)
                return
            robust = _ROBUST.fullmatch(line)
            if robust:
                self.robust.add(tuple(robust.groups()[1:]))
                self.status(f"Robustez | {len(self.robust)}/50 ajustes | {robust[2]} | semilla {robust[3]} | fold {robust[4]}")
                return
            self.line(raw)

    def close(self):
        with self.lock:
            self._clear()
            self.stream.flush()


class _LineStream:
    def __init__(self, console):
        self.console = console
        self.pending = ""

    def write(self, value):
        with self.console.lock:
            self.pending += value
            while "\n" in self.pending:
                line, self.pending = self.pending.split("\n", 1)
                self.console.consume(line)
        return len(value)

    def flush(self):
        self.console.stream.flush()

    def finish(self):
        if self.pending:
            self.console.consume(self.pending)
            self.pending = ""

    def __getattr__(self, name):
        return getattr(self.console.stream, name)


class _OptunaHandler(logging.Handler):
    def __init__(self, console):
        super().__init__()
        self.console = console

    def emit(self, record):
        message = record.getMessage()
        self.console.logger.log(record.levelno, "OPTUNA %s", message, exc_info=record.exc_info)
        self.console.optuna(message, record.levelno)


@contextmanager
def compact_refinement_console():
    """Scope display and Optuna routing to a single CLI operation."""
    logger = logging.getLogger("lithiumscope.cli.refinement")
    console = CampaignConsole(sys.stdout, logger)
    stream = _LineStream(console)
    optuna_logger = logging.getLogger("optuna")
    # Initialize Optuna's logger before swapping its handlers.
    import optuna

    optuna.logging.get_verbosity()
    handlers, propagate, level = list(optuna_logger.handlers), optuna_logger.propagate, optuna_logger.level
    handler = _OptunaHandler(console)
    optuna_logger.handlers = [handler]
    optuna_logger.propagate = False
    optuna_logger.setLevel(logging.INFO)
    try:
        with redirect_stdout(stream):
            yield
    finally:
        try:
            stream.finish()
            console.close()
        finally:
            optuna_logger.handlers = handlers
            optuna_logger.propagate = propagate
            optuna_logger.setLevel(level)
            handler.close()
