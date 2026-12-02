"""Plan empty-directory removal only; never recursively delete contents."""
from pathlib import PurePosixPath

from lithiumscope.results.packaging.cache_policy import safe_path
from lithiumscope.results.packaging.review.inventory import reparse

LEGACY = (".pytest_cache", ".ruff_cache", ".pytest_tmp", ".test_logs", "%DST%", "__pycache__")
CANONICAL = (".cache/python", ".cache/pytest/cache", ".cache/ruff")


def permitted(relative):
    parts = PurePosixPath(relative).parts
    if not parts:
        return False
    if parts[0] in LEGACY:
        return True
    if any(relative.startswith(base + "/") for base in CANONICAL):
        return True
    return parts[0] in {"src", "tests", "scripts"} and "__pycache__" in parts


def related(relative, protected):
    value = relative.casefold()
    return any(value == item or value.startswith(item + "/") or item.startswith(value + "/")
               for item in protected if item)


def plan_directories(root, candidates, rows, protected):
    """Only directories that can become empty after the exact approved file plan."""
    removable_files = {row["path"] for row in candidates}
    roots = set(LEGACY) | set(CANONICAL)
    for row in rows:
        parts = PurePosixPath(row["path"]).parts
        if parts and parts[0] in {"src", "tests", "scripts"} and "__pycache__" in parts:
            roots.add("/".join(parts[:parts.index("__pycache__") + 1]))
    # Include empty __pycache__ directories that the file inventory cannot see.
    import os
    for base in ("src", "tests", "scripts"):
        path = safe_path(root, base)
        if not path.is_dir():
            continue
        for folder, dirs, _ in os.walk(path, followlinks=False):
            from pathlib import Path
            for name in list(dirs):
                child = Path(folder) / name
                if reparse(child) or name in {".git", ".venv", "venv", "node_modules"}:
                    dirs.remove(name)
                elif name == "__pycache__":
                    roots.add(child.relative_to(root).as_posix())
                    dirs.remove(name)
    planned = set()

    def visit(relative):
        try:
            path = safe_path(root, relative)
            if not path.is_dir() or related(relative, protected):
                return False
            empty_after = True
            for child in path.iterdir():
                name = child.relative_to(root).as_posix()
                if reparse(child):
                    empty_after = False
                elif child.is_dir():
                    if not visit(name):
                        empty_after = False
                elif name not in removable_files:
                    empty_after = False
            if empty_after and permitted(relative):
                planned.add(relative)
                return True
            return False
        except (OSError, ValueError):
            return False

    for base in sorted(roots):
        visit(base)
    return sorted(planned, key=lambda p: (-len(PurePosixPath(p).parts), p))


def remove_empty(root, relative, protected):
    if not permitted(relative) or related(relative, protected):
        raise ValueError("Protected or unexpected directory")
    path = safe_path(root, relative)
    if not path.is_dir() or reparse(path):
        raise ValueError("Unsafe directory")
    path.rmdir()  # Refuses nonempty directories, including files created after preview.
