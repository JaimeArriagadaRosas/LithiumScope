"""Single cleanup and scientific-evidence packaging flow."""
from __future__ import annotations

from time import monotonic
from lithiumscope.cli.shared.display import clear_screen
from lithiumscope.cli.results.packaging_display import heading


def _require_complete(receipt, directory):
    if receipt.get("state") != "complete":
        raise RuntimeError(f"Operación no completada ({receipt.get('state', 'unknown')}); revise {directory}")


def run(*, preview_only: bool = False) -> None:
    from lithiumscope.results.packaging.release.workflow import run as package
    started = monotonic()
    clear_screen()
    heading("LITHIUMSCOPE | EMPAQUETADO Y LIMPIEZA")
    try:
        result = package(preview_only=preview_only)
        if preview_only:
            print("[DIAGNOSTICO] No se eliminaron archivos ni se genero paquete.")
        else:
            _require_complete(result, result.get("directory"))
            print("[OK] Empaquetado cientifico verificado.")
    except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
        print(f"[BLOQUEADO] Empaquetado: {exc}")
    except (EOFError, KeyboardInterrupt):
        print("[CANCELADO] Revise el comprobante de la ejecucion.")
    finally:
        seconds = int(monotonic() - started)
        print(f"Duracion total: {seconds // 60:02d}:{seconds % 60:02d}")
