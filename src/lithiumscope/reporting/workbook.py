from __future__ import annotations

from pathlib import Path

import pandas as pd
from lithiumscope.results.excel_exporter import export_workbook
from lithiumscope.core.logging.session import get_logger

logger = get_logger("reporting.workbook")


def write_workbook(
    path: Path,
    *,
    model_1: pd.DataFrame,
    model_2: pd.DataFrame,
    paired: pd.DataFrame,
    correlations: pd.DataFrame,
    concordance: pd.DataFrame,
    training_vs_external: pd.DataFrame,
) -> Path:
    try:
        export_workbook(path, {
            "modelo_1": model_1,
            "modelo_2": model_2,
            "casos_emparejados": paired,
            "correlaciones": correlations,
            "concordancia": concordance,
            "training_vs_external": training_vs_external,
        }, include_index=True)
        logger.info("Prediction workbook written: %s", path.name)
    except Exception:
        logger.exception("Prediction workbook failed: %s", path.name)
        raise
    return path
