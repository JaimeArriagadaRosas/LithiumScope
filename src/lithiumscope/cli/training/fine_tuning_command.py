"""Run the selected fine-tuning workflow without additional menus."""
from __future__ import annotations

from lithiumscope.cli.display import clear_screen, device_summary
from lithiumscope.cli.prompts import choose


def _run_m1():
    from lithiumscope.core.logging.session import run_log, get_logger

    print("FINE-TUNING M1 | DESARROLLO CIENTÍFICO")
    print("Sin promoción ni ajuste final sobre toda la cohorte.")
    try:
        from lithiumscope.model_1.fine_tuning.pipeline import run_development_campaign
        from lithiumscope.model_1.fine_tuning.contracts import POLICY
        from lithiumscope.model_1.fine_tuning.academic.protocol import academic_contract
        from lithiumscope.model_1.fine_tuning.extrapolation.protocol import extrapolation_contract
        from lithiumscope.model_1.fine_tuning.robustness import robustness_contract

        maximum = sum(contract["max_inner_fits"] + contract["max_outer_fits"] for contract in
                      (POLICY.contract(), academic_contract(), extrapolation_contract()))
        maximum += robustness_contract()["additional_fits_max"]
        print(f"Máximo: {maximum:,} ajustes.".replace(",", "."))
        from lithiumscope.resources.detection.device import detect_device

        device = detect_device(prefer_gpu=False)
        device_summary(device)
        from lithiumscope.cli.training.refinement_console import compact_refinement_console

        with run_log("training", "model_1_development_campaign"):
            with compact_refinement_console():
                directory = run_development_campaign(device, confirmed=True)
        print(f"[OK] Evidencia de desarrollo M1 verificada: {directory}")
        from lithiumscope.cli.training.refinement_summary import show_campaign_summary

        try:
            show_campaign_summary(directory)
        except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
            get_logger("cli.fine_tuning").warning("Unable to display consolidated summary: %s", exc)
            print(f"[AVISO] Resumen de consola no disponible: {exc}. Consulte los informes guardados.")
        print("Revise la evidencia consolidada antes de seleccionar un candidato.")
    except (OSError, ValueError, RuntimeError, KeyError, ImportError, AssertionError, TypeError) as exc:
        get_logger("cli.fine_tuning").exception("M1 refinement failed")
        print(f"[BLOQUEADO] Fine-tuning M1: {exc}")
        print("Checkpoints conservados. El mismo flujo verificará el estado al volver a ejecutarse.")
    except KeyboardInterrupt:
        print("[CANCELADO] Fine-tuning M1 interrumpido; checkpoints conservados.")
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
