from pathlib import Path

from lithiumscope.cli.shared.file_picker import pick_file
from lithiumscope.cli.shared.prompts import choose
from lithiumscope.cli.prediction.prediction_console import PredictionConsole, integrated_summary, display_path, number
from lithiumscope.runtime.progress_events import observe_progress
from lithiumscope.cli.shared.report_viewer import open_report_in_default_browser
from lithiumscope.core.logging.session import run_log


def _print_integrated_result(result) -> None:
    integrated_summary(result)
    if open_report_in_default_browser(result.report_path):
        print("  [OK] Reporte PDF enviado al navegador predeterminado")
    else:
        print("  [AVISO] No fue posible abrir el navegador automáticamente")


def _run_model_1() -> None:
    from lithiumscope.model_1.prediction.predictor import predict_model_1

    path = pick_file(
        "Seleccione Excel/CSV para predecir Li",
        [("Datos tabulares", "*.xlsx *.xls *.csv"), ("Todos", "*.*")],
    )
    if path is None:
        return
    console = PredictionConsole("MODELO 1 | PREDICCIÓN DE CONCENTRACIÓN")
    console.open()
    with observe_progress(console), run_log("prediction", "model_1"):
        output, destination, model_path = predict_model_1(path)
    console.completed()
    print("\nRESULTADOS PREDICTIVOS")
    print(f"  Modelo: {model_path.parent.name} | Casos: {len(output)}")
    columns = [key for key in ("case_id", "Li_icpms_predicted", "applicability_warning") if key in output]
    print(output[columns].head(10).to_string(index=False))
    if len(output) > 10:
        print(f"  Vista de 10/{len(output)} casos; resultados completos en el archivo.")
    print(f"  Archivo: {display_path(destination)}")


def _run_model_2() -> None:
    from lithiumscope.model_2.prediction.predictor import predict_model_2

    path = pick_file(
        "Seleccione imagen multibanda",
        [("GeoTIFF / NumPy", "*.tif *.tiff *.npy"), ("Todos", "*.*")],
    )
    if path is None:
        return
    console = PredictionConsole("MODELO 2 | PROSPECTIVIDAD ESPACIAL")
    console.open()
    with observe_progress(console), run_log("prediction", "model_2"):
        payload, destination, model_path = predict_model_2(path)
    console.completed()
    print("\nRESULTADOS PREDICTIVOS")
    print(f"  Modelo: {model_path.parent.name}")
    print(f"  Score: {number(payload.get('prospectivity_score'))} | Prioridad: {payload['priority'].upper()}")
    if payload.get("prospectivity_score") is None:
        print(f"  [AVISO] {payload.get('warning', 'Sin score')}")
    print(f"  Aplicabilidad: {payload.get('applicability_warning', 'N/D')}")
    print(f"  Archivo: {display_path(destination)}")


def _run_complete() -> None:
    from lithiumscope.prediction.execution.complete import run_complete_prediction

    model_1_path = pick_file(
        "Predicción completa · seleccione datos tabulares para Modelo 1",
        [("Datos tabulares", "*.xlsx *.xls *.csv"), ("Todos", "*.*")],
    )
    if model_1_path is None:
        return
    model_2_path = pick_file(
        "Predicción completa · seleccione imagen o manifest para Modelo 2",
        [
            ("Imagen o manifest", "*.tif *.tiff *.npy *.csv *.xlsx *.xls"),
            ("Todos", "*.*"),
        ],
    )
    if model_2_path is None:
        return
    console = PredictionConsole("PREDICCIÓN COMPLETA")
    console.open()
    with observe_progress(console):
        result = run_complete_prediction(Path(model_1_path), Path(model_2_path))
    console.completed()
    _print_integrated_result(result)


def _run_demonstration() -> None:
    from lithiumscope.prediction.demonstration.automatic import run_automatic_demonstration

    console = PredictionConsole("DEMOSTRACIÓN DE PREDICCIÓN INTEGRADA")
    console.open()
    with observe_progress(console):
        result = run_automatic_demonstration()
    console.completed()
    _print_integrated_result(result)


def run() -> None:
    print("\nREALIZAR PREDICCIÓN")
    print("1. Predicción completa")
    print("2. Demostración integrada automática")
    print("3. Modelo 1 — Predicción de concentración")
    print("4. Modelo 2 — Prospectividad espacial")
    print("0. Volver")
    choice = choose("Seleccione una opción [0-4]: ", {"0", "1", "2", "3", "4"})

    if choice == "0":
        return False

    if choice == "1":
        _run_complete()
    elif choice == "2":
        _run_demonstration()
    elif choice == "3":
        _run_model_1()
    elif choice == "4":
        _run_model_2()
