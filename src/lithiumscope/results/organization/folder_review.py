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
        elif any(part in {"patches", "scene_metadata", "stac_item_cache", "stac_cache"} for part in parts):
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


def review_topology(root):
    """Advisory only: distinguish run collections from redundant-looking chains."""
    import re
    root = Path(root)
    findings = []
    run_pattern = re.compile(r"^(?:(?:[a-z][a-z0-9_]*_)?[0-9]{8}(?:T|_)|diagnosis_phase6_[0-9a-f]{20}$)")
    excluded = {"packaging", "historical_fixtures", "checkpoints", "train_treatments"}
    for directory, folders, files in os.walk(root, followlinks=False):
        path = Path(directory)
        folders[:] = sorted(n for n in folders if n not in excluded and not (path / n).is_symlink())
        runs = [n for n in folders if run_pattern.match(n)]
        if runs and len(runs) < len(folders):
            findings.append({"path": path.relative_to(root).as_posix(),
                             "kind": "mixed_runs_and_responsibilities",
                             "runs": len(runs), "other_directories": sorted(set(folders)-set(runs))})
        if len(folders) == 1 and not files and not runs:
            child = path / folders[0]
            if child.name == "runs":
                continue
            nested = list(child.iterdir())
            if len(nested) == 1 and nested[0].is_dir() and not nested[0].is_symlink() and not run_pattern.match(nested[0].name):
                findings.append({"path": path.relative_to(root).as_posix(),
                                 "kind": "singleton_chain_review",
                                 "child": child.name, "grandchild": nested[0].name})
    return sorted(findings, key=lambda row: (row["path"], row["kind"]))
