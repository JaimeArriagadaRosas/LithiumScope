"""Interactive diagnostic laboratory; no fitting or promotion."""
from __future__ import annotations

import json
import os
import subprocess
import sys

from lithiumscope.cli.shared.display import clear_screen, pause
from lithiumscope.cli.shared.prompts import choose
from lithiumscope.core.paths import PROJECT_ROOT


def _prepare_eda(group):
    from lithiumscope.experiments.data_lab.workflow import analyze
    if group in ("model_1", "model_2"):
        from lithiumscope.datasets.management.sources.diagnostic import prepare_diagnostic_source
        from lithiumscope.cli.diagnostics.eda_console import show_eda_summary
        try:
            source = prepare_diagnostic_source(group)
        except (OSError, ValueError, RuntimeError, KeyError) as exc:
            return analyze(group, None, source_error=str(exc),
                source_blocked=not isinstance(exc, FileNotFoundError), display_canonical=show_eda_summary)
        return analyze(group, source, display_canonical=show_eda_summary)
    return analyze(group, _eda_source(group))


def _run_eda_m1():
    return _prepare_eda("model_1")


def _run_eda_m2():
    return _prepare_eda("model_2")


def _eda_source(model_group):
    from lithiumscope.datasets.management.sources.diagnostic import prepare_diagnostic_source
    try:
        return prepare_diagnostic_source(model_group)
    except FileNotFoundError:
        print(f"{model_group}: faltan datos locales. Las cohortes congeladas no se reconstruyen.")
        if choose("¿Autorizar adquisición de fuentes configuradas? [s/n]: ", {"s","n"}) != "s":
            raise
        from lithiumscope.runtime.dataset_provisioning import require_model_1_dataset, require_model_2_dataset
        def acquire_source(group):
            return (require_model_1_dataset if group == "model_1" else require_model_2_dataset)()
        return prepare_diagnostic_source(model_group, acquire=True, acquire_source=acquire_source)


def _eda_menu() -> bool | None:
    print("\nANÁLISIS EXPLORATORIO")
    print("1. Modelo 1")
    print("2. Modelo 2")
    print("3. Ambos modelos")
    print("0. Volver")
    choice = choose("Seleccione una opción [0-3]: ", set("0123"))
    if choice == "0":
        return False
    clear_screen()
    jobs = [("M1", _run_eda_m1), ("M2", _run_eda_m2)]
    selected = jobs if choice == "3" else [jobs[int(choice) - 1]]
    states = []
    records = {}
    for label, job in selected:
        try:
            from lithiumscope.core.logging.session import run_log
            with run_log("eda",label):
                outcome = job()
                path, prepared_state, record = outcome if isinstance(outcome, tuple) else (outcome, "complete", {})
                from lithiumscope.cli.diagnostics.eda_console import show_eda_summary
                displayed = record.get("canonical_displayed")
                if displayed is None:
                    displayed = show_eda_summary(path) if path is not None else False
            status = {"complete": "COMPLETADO", "partial": "PARCIAL", "blocked": "BLOQUEADO"}[prepared_state]
            if not displayed and status == "COMPLETADO":
                status = "PARCIAL"
            states.append(status)
            records[label] = {"state":status,"console_summary_ok":displayed,**record}
            print(f"[{status}] {label}: {path}")
        except FileNotFoundError as exc:
            states.append("BLOQUEADO")
            records[label] = {"state":"BLOQUEADO","reason":str(exc)}
            print(f"[BLOQUEADO] {label}: {exc}")
        except Exception as exc:
            states.append("ERROR")
            records[label] = {"state":"ERROR","reason":str(exc)}
            print(f"[ERROR] {label}: {exc}")
    state = "COMPLETADO" if all(s == "COMPLETADO" for s in states) else "PARCIAL" if any(s in {"COMPLETADO","PARCIAL"} for s in states) else "ERROR" if "ERROR" in states else "BLOQUEADO"
    print(f"Estado: {state}. Análisis descriptivo; no se prepararon tratamientos ni se entrenaron modelos.")
    from lithiumscope.results.eda_verification import write_verification
    for group, report in write_verification(state, records, scope='descriptive_eda_only').items():
        print(f"Informe {group}: {report}")


def _run_tests() -> bool:
    runner = PROJECT_ROOT / "scripts" / "validation" / "run_tests.py"
    if not runner.is_file() or not (PROJECT_ROOT / "tests").is_dir():
        print("[BLOQUEADO] Suite local no disponible.")
        return False
    print("\nValidación del software | Comprobaciones estáticas, suite completa y cobertura", flush=True)
    from lithiumscope.core.logging.session import current_session_directory
    env={**os.environ,"LITHIUMSCOPE_SESSION_DIR":str(current_session_directory())}
    completed = subprocess.run([sys.executable, str(runner), "--preflight", "--coverage", "--", "-q", "--continue-on-collection-errors", "tests"], cwd=PROJECT_ROOT, check=False,env=env)
    return completed.returncode == 0


def _treatment_experiments(*, groups=("model_1", "model_2")) -> bool:
    from lithiumscope.core.logging.session import run_log, get_logger
    from lithiumscope.results.treatment_verification import write_treatment_reference
    from lithiumscope.core.paths import RESULTS_DIR
    print("EVALUACIÓN INTEGRAL DE TRATAMIENTOS\n")
    print("Modelos: " + ", ".join(group.replace("model_", "M") for group in groups))
    print("Cierre de datos y pruebas acotadas; sin competencia de entrenamiento.\n",flush=True)
    records=[]
    for group in groups:
        try:
            with run_log("simulations",group+"_treatments"):
                if group=="model_1":
                    from lithiumscope.experiments.data_lab.closure.runner import run
                    path=run(_eda_source(group))
                elif group=="model_2":
                    from lithiumscope.experiments.generalization.screen import run_screen
                    path=run_screen(group,_eda_source(group))
                else:
                    raise ValueError("Unknown model group")
            manifest=json.loads((path/"manifest.json").read_text(encoding="utf-8"))
            try:
                from lithiumscope.results.excel_exporter import export_csv_workbook
                sources = sorted(path.glob("*.csv"))
                if sources:
                    report = export_csv_workbook(path / "exports" / "experiment_results.xlsx", sources)
                    print(f"Excel de revisión: {report}")
            except (OSError, ValueError, TypeError, ImportError) as exc:
                get_logger("cli.scientific_lab").warning("Excel report unavailable: %s", exc)
                print(f"[AVISO] Excel de revisión no disponible: {exc}")
            records.append({"model": group, "state": manifest["state"], "scope": manifest.get("scope"), "run": path})
        except Exception as exc:
            get_logger("cli.scientific_lab").exception("Treatment evaluation blocked: %s",group)
            records.append({"model":group,"state":"blocked" if isinstance(exc,(OSError,ValueError,KeyError)) else "error","reason":str(exc)})
            print(f"[{records[-1]['state'].upper()}] {group}: {exc}")
    complete=all(r["state"]=="complete" for r in records)
    for record in records:
        path = write_treatment_reference(RESULTS_DIR, record["model"], record["state"],
                                         scope=record.get("scope"), run=record.get("run"),
                                         reason=record.get("reason"))
        print(f"Informe de tratamientos: {path}")
    return complete


def _select_models(title):
    print(f"\n{title}")
    print("1. Modelo 1")
    print("2. Modelo 2")
    print("3. Ambos modelos")
    print("0. Volver")
    choice = choose("Seleccione una opción [0-3]: ", set("0123"))
    return {"1": ("model_1",), "2": ("model_2",),
            "3": ("model_1", "model_2")}.get(choice, ())


def _comparison_menu():
    groups = _select_models("COMPARACIONES DE MODELOS")
    if not groups:
        return False
    clear_screen()
    from lithiumscope.cli.diagnostics.model_comparison_command import run
    return run(groups)


def _treatment_menu():
    groups = _select_models("EVALUACIÓN INTEGRAL DE TRATAMIENTOS")
    if not groups:
        return False
    clear_screen()
    return _treatment_experiments(groups=groups)


def _validation_menu() -> bool | None:
    print("\nEJECUCIÓN DE TESTS Y SIMULACIONES\n")
    print("1. Validación del software")
    print("2. Comparaciones de modelos")
    print("3. Evaluación integral de tratamientos")
    print("0. Volver")
    choice = choose("Seleccione una opción [0-3]: ", set("0123"))
    if choice == "0":
        return False
    clear_screen()
    try:
        {"1": _run_tests, "2": _comparison_menu, "3": _treatment_menu}[choice]()
        # Keep the report visible even when an executed operation fails.
        return None
    except Exception as exc:
        print(f"[ERROR] {exc}")
        return None


def _health() -> None:
    from lithiumscope.tools.inspection.health import write_health_report

    from lithiumscope.core.logging.session import run_log
    with run_log("diagnostics","health"):
        path = write_health_report()
    report = json.loads(path.read_text(encoding="utf-8"))
    print("\nSALUD Y DIAGNÓSTICO DEL ENTORNO\nModo: SOLO LECTURA")
    for area, result in report["areas"].items():
        print(f"{area:<35} {result['state']}")
    for recommendation in report["recommendations"]:
        print(f"- {recommendation}")
    print(f"Estado: {report['state']}\nInforme: {path}")
    print("[OK] No se aplicaron reparaciones.")


def _preparation_menu():
    from lithiumscope.cli.diagnostics.data_preparation_command import run
    return run()


def run() -> None:
    while True:
        clear_screen()
        print("\nLABORATORIO DE DIAGNÓSTICO")
        print("1. Análisis exploratorio")
        print("2. Preparación y tratamiento de datos")
        print("3. Ejecución de tests y simulaciones")
        print("4. Salud y diagnóstico del entorno")
        print("0. Volver")
        choice = choose("Seleccione una opción [0-4]: ", set("01234"))
        if choice == "0":
            return
        clear_screen()
        actions = {"1": _eda_menu, "2": _preparation_menu, "3": _validation_menu, "4": _health}
        if actions[choice]() is not False:
            pause()
