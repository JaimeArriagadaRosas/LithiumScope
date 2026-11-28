"""Central workspace cache configuration; never classify evidence as disposable."""
from __future__ import annotations

import os
from pathlib import Path
import sys

from lithiumscope.core.paths import CACHE_DIR


def configure_runtime_cache(root: Path = CACHE_DIR) -> None:
    """Apply only defaults; explicit caller configuration is respected.

    Set before transitive plotting imports. Python's runtime prefix also affects
    imports occurring after bootstrap, while child processes inherit the env.
    """
    root = Path(root)
    if sys.pycache_prefix is None and not os.environ.get("PYTHONPYCACHEPREFIX"):
        sys.pycache_prefix = str(root / "python")
        os.environ["PYTHONPYCACHEPREFIX"] = str(root / "python")
    os.environ.setdefault("MPLCONFIGDIR", str(root / "matplotlib"))
    os.environ.setdefault("RUFF_CACHE_DIR", str(root / "ruff"))
