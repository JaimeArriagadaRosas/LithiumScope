"""Group independent fold recovery files while retaining historical file names."""
from pathlib import Path
import re


def checkpoint_subdirectory(filename):
    match = re.search(r"(?:^|_)fold_([0-9]+)(?:[._-]|$)", filename)
    if match:
        return f"fold_{int(match.group(1)):02d}"
    match = re.match(r"outer_fit_([0-9]+)(?:[._-]|$)", filename)
    if match:
        return f"fold_{int(match.group(1)):02d}"
    if filename.startswith("optuna_final.") or filename.startswith("optuna_final_"):
        return "final"
    return None


def checkpoint_artifact(folder, filename, *, create=False):
    folder = Path(folder)
    if not filename or Path(filename).name != filename or filename in {".", ".."} or any(c in filename for c in ("/", chr(92), ":")):
        raise ValueError("Invalid checkpoint artifact name")
    child = checkpoint_subdirectory(filename)
    old = folder / filename
    new = folder / child / filename if child else old
    if old != new and old.exists() and new.exists():
        raise ValueError("Ambiguous checkpoint artifact location")
    path = old if old.exists() else new
    for parent in (path, path.parent, folder):
        if parent.is_symlink() or (parent.exists() and getattr(parent.lstat(), "st_file_attributes", 0) & 0x400):
            raise ValueError("Linked checkpoint artifact")
    if create:
        path.parent.mkdir(parents=True, exist_ok=True)
    return path
