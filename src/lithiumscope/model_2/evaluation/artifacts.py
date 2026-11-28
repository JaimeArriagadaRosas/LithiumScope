"""Workbook evidence for the full M2 competition."""
from pathlib import Path
import pandas as pd


def _identified(frame, algorithm):
    data = frame.copy()
    if "algorithm" in data:
        if not data["algorithm"].eq(algorithm).all():
            raise ValueError("Inconsistent algorithm identity in workbook")
    else:
        data.insert(0, "algorithm", algorithm)
    return data


def competition_workbook_sheets(
    ranking: pd.DataFrame,
    results: dict[str, object],
    y: pd.Series,
    baseline,
    evidence_dir: Path | None = None,
) -> dict[str, pd.DataFrame]:
    sheets: dict[str, pd.DataFrame] = {
        "ranking": ranking,
        "baseline_folds": baseline[1],
    }
    folds, predictions = [], []
    for algorithm, result in results.items():
        if len(result.probabilities) != len(y):
            raise ValueError("Prediction and label lengths differ")
        folds.append(_identified(result.fold_table, algorithm))
        predictions.append(_identified(pd.DataFrame(
            {
                "row_position": range(len(y)),
                "y_true": y.to_numpy(),
                "prospectivity_score": result.probabilities,
                "predicted_class_0_5": (result.probabilities >= 0.5).astype(int),
            }
        ), algorithm))
    if folds:
        sheets["folds"] = pd.concat(folds, ignore_index=True, sort=False)
        sheets["predictions"] = pd.concat(predictions, ignore_index=True, sort=False)
    if evidence_dir is not None:
        for filename,sheet in (
            ("old_release_protocol_comparison_706.csv","release_706"),
            ("old_release_protocol_intervals_706.csv","release_intervals"),
            ("scientific_stratified_metrics.csv","scientific_strata"),
            ("three_zone_competition_cases.csv","three_zone_cases"),
        ):
            evidence_path=evidence_dir/filename
            if evidence_path.exists():
                sheets[sheet]=pd.read_csv(evidence_path)
    return sheets
