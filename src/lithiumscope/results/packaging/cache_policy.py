"""E2.1: a narrow allowlist of regenerable caches, never scientific evidence."""
from __future__ import annotations

import os
from pathlib import Path, PurePosixPath
import re
import stat

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.packaging.review.inventory import reparse

_BYTECODE = re.compile(r".+\.(?:cpython|pypy)-\d+(?:[-.][A-Za-z0-9_.-]+)?\.pyc$")
_PYTEST = {".gitignore", "CACHEDIR.TAG", "README.md", "v/cache/nodeids", "v/cache/lastfailed",
           "v/cache/stepwise"}


def cache_category(relative):
    parts = PurePosixPath(relative).parts
    if len(parts) < 2 or ".." in parts or "\\" in relative or ":" in relative:
        return None
    if _BYTECODE.fullmatch(parts[-1]) and (
            parts[:2] == (".cache", "python")
            or (parts[0] in {"src", "tests", "scripts", "__pycache__"} and "__pycache__" in parts[:-1])):
        return "python_bytecode"
    for prefix in ((".pytest_cache",), (".cache", "pytest", "cache")):
        if parts[:len(prefix)] == prefix and "/".join(parts[len(prefix):]) in _PYTEST:
            return "pytest_cache"
    for prefix in ((".ruff_cache",), (".cache", "ruff")):
        if parts[:len(prefix)] == prefix:
            suffix = parts[len(prefix):]
            if suffix in {(".gitignore",), ("CACHEDIR.TAG",)} or (
                    len(suffix) == 2 and re.fullmatch(r"\d+(?:\.\d+)+", suffix[0])
                    and suffix[1].isdigit()):
                return "ruff_cache"
    return None


def safe_path(root, relative):
    """Check each ancestor (including Windows junctions) without following links."""
    if not isinstance(relative, str) or not relative or "\\" in relative or ":" in relative:
        raise ValueError("Unsafe relative path")
    parts = PurePosixPath(relative).parts
    if not parts or any(p in {"..", "/", "."} for p in parts) or relative != "/".join(parts):
        raise ValueError("Unsafe relative path")
    path = root
    for part in parts:
        path = path / part
        if path.exists() or path.is_symlink():
            if reparse(path):
                raise ValueError(f"Unsafe link: {relative}")
    if not path.resolve().is_relative_to(root):
        raise ValueError("Path escapes workspace")
    return path


def verified_file(root, relative, digest, *, size=None, mtime=None, single_link=False):
    path = safe_path(root, relative)
    before = path.lstat()
    if (not stat.S_ISREG(before.st_mode) or (single_link and before.st_nlink != 1)
            or (size is not None and before.st_size != size)
            or (mtime is not None and before.st_mtime_ns != mtime)
            or file_sha256(path) != digest):
        raise ValueError(f"Changed or unsafe file: {relative}")
    after = path.lstat()
    if reparse(path) or (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
        raise ValueError(f"Changed during verification: {relative}")
    return path


def assert_idle(root):
    """Best-effort local process guard; no concurrent workspace tools are permitted."""
    import psutil
    me = psutil.Process()
    if me.children(recursive=True):
        raise RuntimeError("Stop child processes before cache cleanup")
    ancestors = {parent.pid for parent in me.parents()}
    needle = str(root).replace("\\", "/").casefold()
    for process in psutil.process_iter(["pid", "name"]):
        if process.pid == os.getpid() or process.pid in ancestors:
            continue
        name = (process.info.get("name") or "").lower()
        if not any(token in name for token in ("python", "pytest", "ruff", "lithiumscope")):
            continue
        try:
            cwd = process.cwd().replace("\\", "/").casefold()
            args = " ".join(process.cmdline()).replace("\\", "/").casefold()
            if cwd == needle or cwd.startswith(needle + "/") or needle + "/" in args:
                raise RuntimeError(f"Other workspace runtime active: PID {process.pid}")
        except (psutil.NoSuchProcess, psutil.ZombieProcess):
            continue
        except psutil.AccessDenied as exc:
            raise RuntimeError(f"Cannot establish runtime ownership: PID {process.pid}") from exc
