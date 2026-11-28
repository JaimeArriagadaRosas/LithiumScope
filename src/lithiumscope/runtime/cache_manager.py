"""Central workspace cache configuration; never classify evidence as disposable."""
from __future__ import annotations

from contextlib import contextmanager
import os
from pathlib import Path
import sys
import stat
import tempfile
from threading import RLock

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


# Only directories created by this process are eligible for automatic cleanup.
_LOCK = RLock()
_OWNED = {}
_CLEANED = 0


def _safe_cache_root(root):
    root = Path(root)
    for candidate in (root, root / "temporary"):
        if candidate.exists() or candidate.is_symlink():
            info = candidate.lstat()
            if (candidate.is_symlink() or not candidate.is_dir() or
                    getattr(info, "st_file_attributes", 0) &
                    getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)):
                raise ValueError("Unsafe cache directory")
    directory = root / "temporary"
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def _dispose(path):
    global _CLEANED
    with _LOCK:
        item = _OWNED.get(path)
        if item is None:
            return True
        owner, temporary = item
        if owner != os.getpid():
            return False
        try:
            temporary.cleanup()
        except OSError:
            return False
        _OWNED.pop(path, None)
        _CLEANED += 1
        return True


@contextmanager
def managed_temporary_directory(*, prefix="operation-", root=CACHE_DIR):
    """Owned scratch space; independent from scientific checkpoints and old caches."""
    directory = _safe_cache_root(root)
    temporary = tempfile.TemporaryDirectory(prefix=prefix, dir=directory)
    path = Path(temporary.name)
    with _LOCK:
        _OWNED[path] = (os.getpid(), temporary)
    try:
        yield path
    finally:
        _dispose(path)


def finalize_owned_temporaries():
    """Retry cleanup after operation contexts unwind; do not scan arbitrary old caches."""
    with _LOCK:
        pending = [path for path, item in _OWNED.items() if item[0] == os.getpid()]
    for path in pending:
        _dispose(path)
    with _LOCK:
        return {"cleaned_owned_temporaries": _CLEANED,
                "pending_owned_temporaries": sum(item[0] == os.getpid() for item in _OWNED.values()),
                "historical_cache_cleanup": "deferred_until_inventory_review"}
