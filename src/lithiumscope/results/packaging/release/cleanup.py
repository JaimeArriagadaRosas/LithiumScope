"""Conservative retention of current evidence, with reversible retirement."""
from __future__ import annotations

from collections import defaultdict
import os
from pathlib import Path
from zipfile import ZipFile

from lithiumscope.results.organization.run_paths import eda_directories, eda_run
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.cache_policy import assert_idle, safe_path
from lithiumscope.results.packaging.review.inventory import git_tracked, reparse
from lithiumscope.results.validation_storage import rebuild_indexes, profile, pytest_passed
from .selection import read

META = {".json", ".yaml", ".yml", ".md", ".py"}
TERMINAL = {"completed", "complete", "failed", "cancelled", "partial", "incomplete"}
SKIP = ("results/packaging/", "results/tests/historical_fixtures/", "logs/")
INDEXES = {"logs/index.json", "results/tests/validation/index.json", "results/tests/focused/index.json"}


def archived_experiments(root):
    history = root / "results/packaging/historical/development-history.zip"
    if not history.is_file():
        return []
    eligible = []
    with ZipFile(history) as archive:
        import json
        manifest = json.loads(archive.read("manifest.json"))
        entries = {e["source_path"]: e for e in manifest["entries"] if e.get("source") == "current"}
        for model in ("model_1", "model_2"):
            base = root / "results" / model / "experiments"
            for parent in {p.parent.parent for p in base.rglob("manifest.json")}:
                runs = sorted(p.parent for p in parent.glob("*/manifest.json"))
                if len(runs) < 2:
                    continue
                for folder in runs[:-1]:
                    if read(folder / "manifest.json").get("state") not in {"completed", "complete", "passed"}:
                        continue
                    members = [p for p in folder.rglob("*") if p.is_file()]
                    if not members or any(reparse(p) for p in members):
                        continue
                    records = [entries.get(p.relative_to(root).as_posix()) for p in members]
                    if any(e is None for e in records):
                        continue
                    if any(file_sha256(p) != e["original_sha256"] for p, e in zip(members, records)):
                        continue
                    from hashlib import sha256
                    if all(sha256(archive.read(e["stored_path"])).hexdigest() == e["portable_sha256"]
                           for e in records):
                        eligible.append(folder)
    return eligible


def groups(root, models, protected):
    candidates = {}
    def add(path, kind):
        rel = path.relative_to(root).as_posix()
        if (path.is_dir() and not reparse(path) and not any(path.rglob(".active.json"))
                and not any(p.startswith(rel + "/") for p in protected)):
            candidates[rel] = kind

    for model, selection in models.items():
        base = root / "results" / model
        for path in (base / "runs").glob("*/run.json"):
            item = read(path)
            if (item.get("state") in {"completed", "failed", "cancelled"} and not item.get("active_process")
                    and item["run_id"] not in selection["runs"]):
                add(path.parent, "older_training")
        for path in (p / "manifest.json" for p in eda_directories(root / "results", model) if (p / "manifest.json").is_file()):
            if read(path).get("state") == "completed":
                add(path.parent, "older_eda")
    for path in archived_experiments(root):
        add(path, "archived_superseded_experiment")
    for scope in ("validation", "focused"):
        paths = sorted((root / "results/tests" / scope / "runs").glob("*/summary.json"))
        buckets = defaultdict(list)
        for path in paths:
            item = read(path)
            buckets[profile(item)].append((path, item))
        for values in buckets.values():
            keep = {values[-1][0]}
            passed = [p for p, item in values if item.get("state") == "passed" and pytest_passed(item)]
            full = [p for p, item in values if pytest_passed(item)]
            if passed:
                keep.add(passed[-1])
            if full:
                keep.add(full[-1])
            for path, item in values:
                if path not in keep and item.get("state") in TERMINAL | {"passed"}:
                    add(path.parent, "superseded_validation")
    for path in (root / "logs/sessions").iterdir() if (root / "logs/sessions").is_dir() else []:
        if not path.is_dir() or any(path.rglob(".active.json")):
            continue
        meta = path / "session.json"
        if meta.is_file() and read(meta).get("state") not in {"closed", "imported_historical", "historical_unclassified"}:
            continue
        add(path, "obsolete_session")
    return candidates


def references(root, candidates):
    names = {Path(path).name: path for path in candidates}
    refs, edges = defaultdict(set), defaultdict(set)
    for base in ("results", "config", "src", "tests", "models"):
        for directory, subdirs, names_on_disk in os.walk(root / base):
            folder = Path(directory)
            subdirs[:] = [n for n in subdirs if not reparse(folder / n)
                          and not (folder / n).relative_to(root).as_posix().startswith(SKIP)
                          and n != "__pycache__"]
            for name in names_on_disk:
                path = folder / name
                relative = path.relative_to(root).as_posix()
                if (relative in INDEXES or relative.startswith(SKIP)
                        or relative == "src/lithiumscope/results/organization/relocations.py"
                        or "/eda/index/" in relative or "/eda_index/" in relative
                        or "/checkpoints/" in relative or path.suffix.lower() not in META
                        or reparse(path) or path.stat().st_size > 4_000_000):
                    continue
                text = path.read_text(encoding="utf-8-sig", errors="replace")
                owner = next((p for p in candidates if relative.startswith(p + "/")), None)
                for key, target in names.items():
                    if target != owner and key in text:
                        if owner:
                            edges[owner].add(target)
                        else:
                            refs[target].add(relative)
    while True:
        count = len(refs)
        for source in list(refs):
            for target in edges[source]:
                refs[target].add(source)
        if len(refs) == count:
            return refs


def snapshot(root, relative):
    path = safe_path(root, relative)
    result = {}
    for item in [path, *path.rglob("*")]:
        if reparse(item):
            raise ValueError(f"Linked retirement candidate: {relative}")
        if item.is_file():
            result[item.relative_to(path).as_posix()] = file_sha256(item)
    return result


def plan(root, models, protected):
    tracked, known = git_tracked(root)
    if not known:
        raise ValueError("Cannot establish tracked paths")
    candidates = groups(root, models, protected)
    refs = references(root, candidates)
    items = []
    for rel, kind in sorted(candidates.items()):
        if rel in refs or any(t == rel or t.startswith(rel + "/") for t in tracked):
            continue
        # A session with an operation for a retained run is not obsolete even if
        # older result manifests fail to record the session link.
        if kind == "obsolete_session":
            content = ""
            for f in (root / rel).rglob("operation.json"):
                content += f.read_text(encoding="utf-8-sig", errors="replace")
            if any(identity in content for model in models.values() for identity in model["runs"]):
                continue
        items.append({"path": rel, "kind": kind, "files": snapshot(root, rel)})
    return {"items": items, "protected_references": {k: sorted(v) for k, v in refs.items()},
            "candidate_groups": len(candidates)}


def repair_indexes(root, moved):
    for p in (root / "logs/index.json",):
        if p.is_file():
            x = read(p)
            x["sessions"] = [r for r in x["sessions"] if (root / "logs/sessions" / r["session_id"]).is_dir()]
            write_json(p, x)
    rebuild_indexes(root)
    for folder in (root / "results/model_1/eda/index", root / "results/model_2/eda/index"):
        model = folder.relative_to(root).parts[1]
        for p in folder.glob("*.json"):
            if eda_run(root / "results", model, read(p)["eda_run_id"]).relative_to(root).as_posix() in moved:
                p.unlink()


def apply(root, plan_data, directory):
    assert_idle(root)
    items = plan_data["items"]
    if not items:
        return {"state": "complete", "retired": 0, "files": 0}
    # Retire unique historical bytes outside the checkout, without copying.
    retirement = root.parent / (root.name + "-retired-" + directory.name)
    retirement.mkdir(exist_ok=False)
    moved = []
    index_files = [root / p for p in INDEXES]
    index_files.extend((root / "results/model_1/eda/index").glob("*.json"))
    index_files.extend((root / "results/model_2/eda/index").glob("*.json"))
    originals = {p: p.read_bytes() for p in index_files if p.is_file()}
    try:
        for item in items:
            relative = item["path"]
            tracked, known = git_tracked(root)
            if not known or any(t == relative or t.startswith(relative + "/") for t in tracked):
                raise ValueError("Retirement path is tracked or unverified")
            if snapshot(root, relative) != item["files"]:
                raise ValueError(f"Retirement candidate changed: {relative}")
            source = safe_path(root, relative)
            target = retirement / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            source.rename(target)
            moved.append(item)
            if snapshot(retirement, relative) != item["files"]:
                raise ValueError("Retirement verification failed")
            write_json(retirement / "journal.json", {"moved": moved})
        repair_indexes(root, {item["path"] for item in moved})
    except BaseException:
        for item in reversed(moved):
            (retirement / item["path"]).rename(root / item["path"])
        for path, raw in originals.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        raise
    receipt = {"state": "complete", "retired": len(moved),
               "files": sum(len(item["files"]) for item in moved),
               "retirement_directory": retirement.name}
    write_json(retirement / "receipt.json", {**receipt, "items": moved})
    return receipt


def empty_residuals(root, protected):
    tracked, known = git_tracked(root)
    if not known:
        raise ValueError("Cannot establish tracked paths")
    removed = []
    for base in (root / "results/model_1/experiments", root / "results/model_2/experiments"):
        for folder, _, _ in os.walk(base, topdown=False):
            path = Path(folder)
            rel = path.relative_to(root).as_posix()
            if path == base or reparse(path) or any(t.startswith(rel + "/") for t in tracked):
                continue
            if not any(path.iterdir()) and not any(p.startswith(rel + "/") for p in protected):
                path.rmdir()
                removed.append(rel)
    return removed
