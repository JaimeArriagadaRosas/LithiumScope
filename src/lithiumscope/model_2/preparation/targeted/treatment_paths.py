"""Resolve materialized treatments without rewriting sealed preparation records."""
from pathlib import Path, PurePosixPath
import re


def canonical_treatment(relative):
    parts = PurePosixPath(relative).parts
    if len(parts) == 3 and parts[0] == "train_treatments" and re.fullmatch(r"outer_[0-9]+_inner_[0-9]+", parts[1]):
        for kind in ("population", "features"):
            prefix = kind + "_"
            if parts[2].startswith(prefix) and parts[2].endswith(".npz"):
                return "/".join((*parts[:2], kind, parts[2][len(prefix):]))
    return relative


def treatment_path(directory, relative):
    directory = Path(directory).resolve()
    parts = PurePosixPath(relative).parts
    if not parts or "/".join(parts) != relative or any(p in {".", "..", "/"} or chr(92) in p or ":" in p for p in parts):
        raise ValueError("Invalid prepared artifact path")
    old = directory / relative
    new = directory / canonical_treatment(relative)
    if old != new and old.exists() and new.exists():
        raise ValueError("Duplicate prepared treatment location")
    path = old if old.exists() else new
    for parent in [path, *path.parents]:
        if parent == directory:
            break
        if parent.is_symlink() or (parent.exists() and getattr(parent.lstat(), "st_file_attributes", 0) & 0x400):
            raise ValueError("Linked prepared artifact")
    if not path.resolve().is_relative_to(directory):
        raise ValueError("Prepared artifact escapes workspace")
    return path


def physical_inventory(directory, artifacts):
    paths = {name: treatment_path(directory, name) for name in artifacts}
    if len(set(paths.values())) != len(paths):
        raise ValueError("Duplicate prepared artifact identities")
    return paths
