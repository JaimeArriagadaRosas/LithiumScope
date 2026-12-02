"""Conservative, auditable retention of completed software test runs."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
from uuid import uuid4
import xml.etree.ElementTree as ET

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.cache_policy import safe_path
from lithiumscope.results.packaging.review.inventory import git_tracked, reparse
from lithiumscope.results.validation_storage import (
    full_verified, profile, pytest_passed, read_summary, rebuild_indexes, summaries,
)

SUFFIXES = {".json", ".jsonl", ".yaml", ".yml", ".toml", ".md", ".txt", ".py", ".csv", ".xml"}


def inventory(directory):
    if reparse(directory):
        raise ValueError("Linked test result directory")
    entries = {}
    for p in sorted(directory.rglob("*")):
        if reparse(p):
            raise ValueError("Linked test evidence")
        if p.is_file():
            entries[p.relative_to(directory).as_posix()] = {
                "sha256": file_sha256(p), "bytes": p.stat().st_size}
    return entries


def external_references(root, records, *, historical_progress=False):
    """Fail closed on unreadable references; logs are linked separately via manifests."""
    keys = {p.parent.name: (p.parent.name.encode(), file_sha256(p).encode())
            for p in records}
    found = {key: [] for key in keys}
    candidate_roots = tuple(p.parent.relative_to(root).as_posix() + "/" for p in records)
    for area in ("results", "models", "data", "src", "scripts", "config", "docs"):
        for p in (root / area).rglob("*"):
            if not p.is_file() or p.suffix.lower() not in SUFFIXES:
                continue
            rel = p.relative_to(root).as_posix()
            if rel.startswith(("results/packaging/migrations/", "results/packaging/audits/", "results/packaging/packages/", "results/tests/retention/")) or rel.startswith(candidate_roots):
                continue
            if rel in {"results/tests/validation/index.json", "results/tests/focused/index.json"}:
                continue
            if historical_progress and rel == "docs/integral-refactor/progress.md":
                continue
            if reparse(p):
                raise ValueError("Linked reference: " + rel)
            raw = p.read_bytes()
            for key, tokens in keys.items():
                if any(token in raw for token in tokens):
                    found[key].append(rel)
    return {key: value for key, value in found.items() if value}


def failed_cases(path):
    """Use JUnit identity, never counts alone, to establish a corrected failure."""
    try:
        return {(x.get("classname"), x.get("name")) for x in ET.parse(path).iter("testcase")
                if x.find("failure") is not None or x.find("error") is not None}
    except (OSError, ET.ParseError):
        return None


def passed_cases(path):
    try:
        return {(x.get("classname"), x.get("name")) for x in ET.parse(path).iter("testcase")
                if all(x.find(tag) is None for tag in ("failure", "error", "skipped"))}
    except (OSError, ET.ParseError):
        return set()


def plan_retirement(root, records, current_run):
    """Only a newer successful, equivalent selection can retire prior evidence."""
    current = next((p for p in records if p.parent.name == current_run), None)
    if current is None:
        return {}
    latest = read_summary(current)
    if not latest or not pytest_passed(latest) or latest.get("git_identity_unchanged") is not True:
        return {}
    scope = latest.get("result_scope")
    if scope == "validation" and not full_verified(latest):
        return {}
    same = [p for p in records if p.parent.name < current_run and
            profile(read_summary(p) or {}) == profile(latest)]
    passed = passed_cases(current.parent / "junit.xml")
    result = {}
    for p in same:
        prior = read_summary(p) or {}
        if prior.get("state") not in {"passed", "failed", "incomplete", "cancelled"}:
            continue
        if prior.get("state") == "passed" and latest.get("state") != "passed":
            continue
        if prior.get("state") == "failed":
            failed = failed_cases(p.parent / "junit.xml")
            if not failed or not failed <= passed:
                continue
        result[p] = current
    return result


def linked_operations(root, identity):
    for p in (root / "logs/sessions").glob("*/operations/" + identity + "/operation.json"):
        if reparse(p) or reparse(p.parent):
            raise ValueError("Linked operation")
        j = read_summary(p)
        if not j or j.get("run_id") != identity:
            raise ValueError("Operation identity mismatch")
        if (p.parent / ".active.json").exists() or j.get("state") == "running":
            raise RuntimeError("Test operation still active")
        yield p, j
    for p in (root / "logs/sessions").glob("*/tests/" + identity + "/operation.json"):
        if reparse(p) or reparse(p.parent):
            raise ValueError("Linked operation")
        j = read_summary(p)
        if j and j.get("run_id") == identity:
            if (p.parent / ".active.json").exists() or j.get("state") == "running":
                raise RuntimeError("Test operation still active")
            yield p, j


def retire(root, candidates, *, reason):
    """Stage complete run directories and retain summary/hash receipts before deletion."""
    if not candidates:
        return None
    root = Path(root).resolve()
    tracked, known = git_tracked(root)
    if not known:
        raise RuntimeError("Git inventory unavailable")
    items, operations = {}, {}
    for summary, replacement in candidates.items():
        directory = summary.parent
        relative = directory.relative_to(root).as_posix()
        safe_path(root, relative)
        if any(x.startswith(relative + "/") for x in tracked):
            raise ValueError("Tracked test evidence")
        if not replacement.is_file() or replacement in candidates or replacement == summary:
            raise ValueError("Replacement test evidence unavailable")
        record = read_summary(summary)
        if not record or record.get("run_id") != directory.name or (directory / ".active.json").exists():
            raise ValueError("Unverified test run")
        items[relative] = {"summary": record, "files": inventory(directory),
                           "replacement": replacement.parent.relative_to(root).as_posix()}
        for p, j in linked_operations(root, directory.name):
            operations[p] = (p.read_bytes(), {**j, "results_path": None,
                              "retired_result": {"run_id": directory.name,
                                                 "summary_sha256": file_sha256(summary),
                                                 "reason": reason}})
    out = root / "results/tests/retention" / ("test_retention_" + uuid4().hex)
    out.mkdir(parents=True, exist_ok=False)
    receipt = {"state": "prepared", "reason": reason, "retirement": items}
    write_json(out / "receipt.json", receipt)
    stage = out / "staging"
    stage.mkdir()
    moved, edited = [], []
    try:
        for i, (relative, item) in enumerate(items.items()):
            original = safe_path(root, relative)
            if inventory(original) != item["files"]:
                raise ValueError("Test evidence changed")
            dest = stage / str(i)
            original.rename(dest)
            moved.append((original, dest))
            if inventory(dest) != item["files"]:
                raise ValueError("Test evidence changed during staging")
        for p, (raw, record) in operations.items():
            if p.read_bytes() != raw:
                raise ValueError("Operation changed")
            write_json(p, record)
            edited.append(p)
        receipt["state"] = "retirement_ready"
        write_json(out / "receipt.json", receipt)
    except Exception:
        for p in reversed(edited):
            p.write_bytes(operations[p][0])
        for original, dest in reversed(moved):
            dest.rename(original)
        stage.rmdir()
        receipt["state"] = "rolled_back"
        write_json(out / "receipt.json", receipt)
        raise
    for i, item in enumerate(items.values()):
        dest = stage / str(i)
        if inventory(dest) != item["files"]:
            raise ValueError("Staged evidence changed; retained for recovery")
        shutil.rmtree(dest)
    stage.rmdir()
    receipt.update(state="complete", runs_removed=len(items),
                   files_removed=sum(len(x["files"]) for x in items.values()),
                   bytes_removed=sum(f["bytes"] for x in items.values() for f in x["files"].values()))
    write_json(out / "receipt.json", receipt)
    return out / "receipt.json"


def maintain(root, *, current_run):
    root = Path(root).resolve()
    base = root / "results/tests"
    base.mkdir(parents=True, exist_ok=True)
    lock = base / ".retention.lock"
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        return
    try:
        os.close(fd)
        candidates = plan_retirement(root, summaries(root), current_run)
        if candidates:
            protected = external_references(root, candidates)
            candidates = {p: q for p, q in candidates.items() if p.parent.name not in protected}
            retire(root, candidates, reason="superseded_equivalent_selection")
        rebuild_indexes(root)
    finally:
        lock.unlink(missing_ok=True)
