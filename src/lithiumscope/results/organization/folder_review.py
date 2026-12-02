"""A non-blocking direct-file-count review, never an automatic deletion rule."""
from pathlib import Path
import os
from collections import Counter


def review_folders(root, limit=10):
    root = Path(root)
    findings = []
    for directory, folders, names in os.walk(root, followlinks=False):
        path = Path(directory)
        folders[:] = sorted(name for name in folders if not (path / name).is_symlink())
        if path == root / "packaging":
            folders[:] = []
            continue
        files = [path / name for name in names if (path / name).is_file()]
        if len(files) <= limit:
            continue
        parts = path.relative_to(root).parts
        if "checkpoints" in parts:
            category = "recovery_state"
        elif "train_treatments" in parts:
            category = "treatment_matrices"
        elif path.name in {"patches", "scene_metadata", "stac_item_cache"}:
            category = "imagery_or_cache"
        elif path.name == "figures":
            category = "figures"
        else:
            category = "scientific_tables_or_metadata"
        findings.append({"path": path.relative_to(root).as_posix(), "files": len(files),
                         "bytes": sum(p.stat().st_size for p in files), "category": category,
                         "extensions": dict(Counter(p.suffix.lower() for p in files)),
                         "disposition": "review_not_error"})
    return sorted(findings, key=lambda row: row["path"])
