from __future__ import annotations

import os
from pathlib import Path, PureWindowsPath


def _project_root() -> Path:
    """Preserve checkout paths; use a writable home for installed wheels."""
    override = os.environ.get("LITHIUMSCOPE_HOME")
    if override:
        return Path(override).expanduser().resolve()
    checkout = Path(__file__).resolve().parents[3]
    if (checkout / "pyproject.toml").is_file() and (checkout / "src" / "lithiumscope").is_dir():
        return checkout
    return (Path.home() / ".lithiumscope").resolve()


PROJECT_ROOT = _project_root()

def resolve_project_path(raw: str | Path, root: Path = PROJECT_ROOT) -> Path:
    """Resolve configuration paths against the selected runtime root."""
    path = Path(raw).expanduser()
    return path if path.is_absolute() else root / path


def project_relative_path(path: str | Path, root: Path | None = None) -> str:
    """Stable POSIX reference for an artifact inside the selected workspace."""
    root = Path(root or PROJECT_ROOT).resolve()
    value = Path(path)
    resolved = (value if value.is_absolute() else root / value).resolve()
    return resolved.relative_to(root).as_posix()


def resolve_artifact_path(reference: str | Path, root: Path | None = None) -> Path:
    """Resolve a portable reference without escaping the workspace."""
    root = Path(root or PROJECT_ROOT).resolve()
    raw = str(reference)
    value = Path(raw)
    if value.is_absolute() or PureWindowsPath(raw).drive or "\\" in raw or ".." in value.parts:
        raise ValueError("Expected a workspace-relative artifact reference")
    resolved = (root / value).resolve()
    if not resolved.is_relative_to(root):
        raise ValueError("Artifact reference escapes workspace")
    return resolved


DATA_DIR = PROJECT_ROOT / "data"
MODELS_DIR = PROJECT_ROOT / "models"
RESULTS_DIR = PROJECT_ROOT / "results"
LOGS_DIR = PROJECT_ROOT / "logs"
CONFIG_DIR = PROJECT_ROOT / "config"
CACHE_DIR = PROJECT_ROOT / ".cache"

RUNTIME_DIRECTORIES = (
    DATA_DIR / "raw" / "model_1",
    DATA_DIR / "raw" / "model_2",
    DATA_DIR / "interim" / "model_1",
    DATA_DIR / "interim" / "model_2",
    DATA_DIR / "processed" / "model_1",
    DATA_DIR / "processed" / "model_2",
    MODELS_DIR / "model_1" / "trained",
    MODELS_DIR / "model_1" / "metadata",
    MODELS_DIR / "model_2" / "trained",
    MODELS_DIR / "model_2" / "metadata",
    RESULTS_DIR / "model_1" / "metrics",
    RESULTS_DIR / "model_1" / "predictions",
    RESULTS_DIR / "model_1" / "figures",
    RESULTS_DIR / "model_2" / "metrics",
    RESULTS_DIR / "model_2" / "predictions",
    RESULTS_DIR / "model_2" / "figures",
    LOGS_DIR,
)


def ensure_runtime_directories() -> None:
    for directory in RUNTIME_DIRECTORIES:
        directory.mkdir(parents=True, exist_ok=True)
