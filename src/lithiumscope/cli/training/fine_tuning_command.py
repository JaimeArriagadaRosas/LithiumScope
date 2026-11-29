"""Fine-tuning menu; explicit confirmation before scientific execution."""
from __future__ import annotations

from lithiumscope.cli.display import clear_screen, device_summary
from lithiumscope.cli.prompts import choose


def _run_m1():
    from lithiumscope.core.logging.session import run_log, get_logger
    from lithiumscope.model_1.fine_tuning.pipeline import prepare_refinement, run_development_campaign

    print("FINE-TUNING M1 | DESARROLLO CIENTÍFICO")
    print("1. Ejecutar o reanudar campaña completa")
    print("2. Verificar preparación (sin ajustes)")
    print("0. Volver")
    print("\nMáximo: 2.635 ajustes; sin promoción ni ajuste final sobre toda la cohorte.")
    action = choose("Confirme operación [0-2]: ", set("012"))
    if action == "0":
        return False
    clear_screen()
    try:
        if action == "2":
            with run_log("diagnostics", "model_1_refinement_preflight"):
                report = prepare_refinement()
            print(f"[OK] Preparación M1: {report}")
            print("No se entrenó ningún modelo ni se modificaron los modelos activos.")
        else:
            from lithiumscope.resources.detection.device import detect_device

            device = detect_device(prefer_gpu=False)
            device_summary(device)
            with run_log("training", "model_1_development_campaign"):
                directory = run_development_campaign(device, confirmed=True)
            print(f"[OK] Campaña de desarrollo M1: {directory}")
            print("Revise la evidencia consolidada antes de seleccionar un candidato.")
    except (OSError, ValueError, RuntimeError, KeyError, ImportError, AssertionError, TypeError) as exc:
        get_logger("cli.fine_tuning").exception("M1 refinement failed")
        print(f"[BLOQUEADO] Fine-tuning M1: {exc}")
        print("Conserve los checkpoints y revise el diagnóstico antes de reintentar.")
    except KeyboardInterrupt:
        print("[CANCELADO] Fine-tuning M1 interrumpido; conserve los checkpoints.")
    print("Los modelos activos no se modifican durante esta campaña.")
    return None


def run() -> bool | None:
    print("\nFINE-TUNING")
    print("1. Modelo 1 — Predicción de Li")
    print("2. Modelo 2 — Prospectividad espacial")
    print("3. Ambos modelos")
    print("0. Volver")
    choice = choose("Seleccione fine-tuning [0-3]: ", set("0123"))
    if choice == "0":
        return False
    clear_screen()
    if choice == "1":
        return _run_m1()
    print("[PENDIENTE] Fine-tuning de M2 y ambos modelos no implementado.")
    print("No se entrenó ningún modelo ni se modificaron los modelos activos.")
    return None
