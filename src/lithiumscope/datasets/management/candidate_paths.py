"""Canonical result roots for research-only dataset candidates."""
from pathlib import Path

from lithiumscope.core.paths import RESULTS_DIR

GROUPS = ("model_1", "model_2")


def candidate_root(model_group: str, results_root: Path = RESULTS_DIR) -> Path:
    if model_group not in GROUPS:
        raise ValueError("Unknown candidate model group")
    return Path(results_root) / model_group / "data_preparation" / "candidates"


def reference_group(key: str) -> str:
    if key == "mamani09_public_mirror":
        return "model_1"
    if key in {"sentinel2", "fregeneda_almendra", "greenpeg"}:
        return "model_2"
    raise ValueError("Unknown reference source")
