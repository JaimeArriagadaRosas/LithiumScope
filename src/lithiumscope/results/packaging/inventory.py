"""Bounded, non-destructive inventory of local evidence and tracked files."""
from __future__ import annotations

import os
from pathlib import Path
import stat
import subprocess

from lithiumscope.core.reproducibility.hashing import file_sha256

ROOTS = ("data", "models", "results", "logs", "docs", "config", "src", "scripts")
CACHE_ROOTS = (".cache", ".pytest_cache", ".pytest_tmp", ".ruff_cache", ".test_logs", "__pycache__")
SKIP_ROOTS = {".git", ".venv", "venv", "node_modules", ".idea", ".vscode"}
HASH_LIMIT = 64 * 1024 * 1024
EXCLUDED = {"results/packaging/audits", "results/packaging/migrations", "results/packaging/historical", "results/packaging/current", "results/packaging/packages"}
_SOURCE_SUFFIXES = {".py", ".json", ".yaml", ".yml", ".toml", ".md", ".sh", ".ps1", ".bat", ".cmd"}
_ROOT_SOURCE_SUFFIXES = _SOURCE_SUFFIXES - {".md"}


def operational_source(relative):
    """Include direct entrypoints/configuration as well as nested consumers."""
    path = Path(relative)
    if len(path.parts) == 1:
        return not path.name.startswith(".") and path.suffix.lower() in _ROOT_SOURCE_SUFFIXES
    return path.parts[0] in {"src", "scripts", "config", "tests"} and path.suffix.lower() in _SOURCE_SUFFIXES


def reparse(path):
    info = path.lstat()
    return path.is_symlink() or bool(getattr(info, "st_file_attributes", 0) &
                                     getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400))


def git_tracked(root):
    try:
        result = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True,
                                check=True, timeout=30)
        return set(result.stdout.decode("utf-8", errors="strict").split("\0")), True
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return set(), False


def _row(path, root, tracked, tracked_known, max_hash_bytes):
    relative = path.relative_to(root).as_posix()
    row = {"path": relative, "root": relative.split("/")[0], "size_bytes": 0,
           "mtime_ns": 0, "sha256": "", "hash_state": "unreadable",
           "tracked": relative in tracked if tracked_known else None}
    try:
        before = path.lstat()
        row.update(size_bytes=before.st_size, mtime_ns=before.st_mtime_ns)
        if reparse(path):
            row["hash_state"] = "link_skipped"
        elif not stat.S_ISREG(before.st_mode):
            row["hash_state"] = "special_skipped"
        elif before.st_size > max_hash_bytes:
            row["hash_state"] = "size_limit"
        else:
            digest = file_sha256(path)
            after = path.lstat()
            if reparse(path) or (before.st_size, before.st_mtime_ns, before.st_ino) != (
                    after.st_size, after.st_mtime_ns, after.st_ino):
                row["hash_state"] = "changed_during_scan"
            else:
                row.update(sha256=digest, hash_state="verified")
    except OSError:
        pass
    return row


def inventory_roots(root):
    """Include unexpected directories, without entering environments or VCS internals."""
    names = set(ROOTS) | set(CACHE_ROOTS)
    for item in root.iterdir():
        if item.name not in SKIP_ROOTS and (item.is_dir() or item.is_symlink()
                                               or operational_source(item.name)):
            names.add(item.name)
    return sorted(names)


def scan(root, *, max_hash_bytes=HASH_LIMIT, progress=None):
    """Never follow symlinks/junctions, scan outside root, or traverse prior audits."""
    root = Path(root).resolve(strict=True)
    if max_hash_bytes < 0:
        raise ValueError("Negative hash limit")
    tracked, tracked_known = git_tracked(root)
    rows, errors = [], []

    def error(exc):
        try:
            path = Path(exc.filename).relative_to(root).as_posix()
        except (TypeError, ValueError):
            path = "<unknown>"
        errors.append({"path": path, "reason": type(exc).__name__})

    def notify():
        if progress and len(rows) % 100 == 0:
            progress("inventory", len(rows), None, "Archivos examinados y clasificados")

    for name in inventory_roots(root):
        base = root / name
        try:
            if reparse(base):
                rows.append(_row(base, root, tracked, tracked_known, max_hash_bytes))
                continue
            if not base.is_dir() and operational_source(name):
                rows.append(_row(base, root, tracked, tracked_known, max_hash_bytes))
                notify()
                continue
            if not base.is_dir():
                errors.append({"path": name, "reason": "not_directory"})
                continue
        except FileNotFoundError:
            continue
        except OSError as exc:
            error(exc)
            continue
        for directory, dirs, files in os.walk(base, followlinks=False, onerror=error):
            folder = Path(directory)
            for item in sorted(dirs):
                path = folder / item
                relative = path.relative_to(root).as_posix()
                if relative in EXCLUDED or item in SKIP_ROOTS:
                    dirs.remove(item)
                    continue
                try:
                    if reparse(path) or not path.resolve().is_relative_to(root):
                        dirs.remove(item)
                        rows.append(_row(path, root, tracked, tracked_known, max_hash_bytes))
                except OSError as exc:
                    dirs.remove(item)
                    error(exc)
            for item in sorted(files):
                path = folder / item
                if path.parent.resolve().is_relative_to(root):
                    rows.append(_row(path, root, tracked, tracked_known, max_hash_bytes))
                    notify()
    if progress:
        progress("inventory", len(rows), len(rows), "Inventario finalizado")
    rows.sort(key=lambda row: row["path"])
    return rows, errors, tracked_known
