"""Temporary reversible compaction of explicitly eligible operational evidence."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import shutil
from uuid import uuid4
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED

import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json, write_table
from lithiumscope.results.packaging.review.audit import _load_audit, _preflight_protection
from lithiumscope.results.packaging.cache_policy import assert_idle, safe_path, verified_file
from lithiumscope.results.packaging.review.inventory import git_tracked
from lithiumscope.results.validation_retention import external_references, plan_retirement, inventory, linked_operations

DIAGNOSTICS = ("high_lithium_confusion", "high_lithium_residuals", "robustness", "preprocessing")
TEST_ROOT = "results/tests/validation/runs/"
ARCHIVE = "retired_operational.zip"


def _under(path, prefix):
    return path == prefix or path.startswith(prefix + "/")


def _allowed(path, kind):
    if kind == "test":
        parts = PurePosixPath(path).parts
        return len(parts) >= 6 and path.startswith(TEST_ROOT) and "historical" not in parts
    return kind == "diagnostic" and re.fullmatch(
        r"results/model_1/runs/training_[A-Za-z0-9_]+/tables/(?:high_lithium_confusion|high_lithium_residuals|robustness)_[A-Za-z0-9_]+\.csv|"
        r"results/model_1/runs/training_[A-Za-z0-9_]+/tables/preprocessing_[A-Za-z0-9_]+\.json", path) is not None


def _file(root, row):
    return verified_file(root, row["path"], row["sha256"], size=int(row["size_bytes"]),
                         mtime=int(row["mtime_ns"]), single_link=True)


def _entry(row, kind):
    if not _allowed(row["path"], kind) or row["hash_state"] != "verified" or row["tracked"] != "False":
        raise ValueError("Unsafe operational retirement candidate")
    return {**{k: row[k] for k in ("path", "sha256")}, "size_bytes": int(row["size_bytes"]),
            "mtime_ns": int(row["mtime_ns"]), "kind": kind}


def _test_candidates(root, rows, selected):
    protected = {item["source"] for item in selected.values()}
    records = [safe_path(root, row["path"]) for row in rows if row["path"].startswith(TEST_ROOT)
               and row["path"].endswith("/summary.json") and row["hash_state"] == "verified"
               and len(PurePosixPath(row["path"]).parts) == 6]
    if not records:
        return []
    candidates = {}
    for replacement in records:
        candidates.update(plan_retirement(root, records, replacement.parent.name))
    possible = {}
    for summary, replacement in candidates.items():
        relative = summary.parent.relative_to(root).as_posix()
        members = [row for row in rows if _under(row["path"], relative)]
        if (relative not in protected and replacement.parent.relative_to(root).as_posix() in protected
                and members and all(row["retention"] == "review_superseded_test" for row in members)):
            expected = {PurePosixPath(row["path"]).relative_to(relative).as_posix():
                        {"sha256": row["sha256"], "bytes": int(row["size_bytes"])} for row in members}
            if inventory(summary.parent) == expected:
                possible[summary] = members
    if not possible:
        return []
    references = external_references(root, possible)
    indexes = [safe_path(root, f"results/tests/{scope}/index.json") for scope in ("validation", "focused")]
    index_bytes = [path.read_bytes() for path in indexes if path.is_file()]
    return [_entry(row, "test") for summary, members in possible.items()
            if summary.parent.name not in references
            and not any(summary.parent.name.encode() in raw for raw in index_bytes)
            and not list(linked_operations(root, summary.parent.name)) for row in members]


def _diagnostic_candidates(root, rows, graph, stage):
    # Scope is the explicitly reviewed M1 source, not a generic old training or experiment.
    from lithiumscope.core.configuration.loading import read_group
    try:
        policy = read_group("model_1_fine_tuning", root / "config")["candidate"]
        run = policy["source_run"]
        folder = f"results/model_1/runs/{run}"
        index = {row["path"]: row for row in rows}
        record = json.loads(_file(root, index[folder + "/run.json"]).read_text(encoding="utf-8-sig"))
        if (record["state"] != "completed" or record.get("active_process") or
                record["summary"]["training_signature"] != policy["source_signature"] or
                record["summary"]["reduced_training"]["selected_treatment"] != "trim_only"):
            return [], []
    except (OSError, KeyError, ValueError, TypeError):
        return [], []
    tables = folder + "/tables"
    protected, _ = _preflight_protection(root, rows, verify_live=False)
    protected |= set(tables + "/" + name for name in policy["evidence"])
    protected |= {edge["target"] for edge in graph["edges"]
                  if edge["target"].startswith(tables + "/") or edge["target"] == tables}
    protected |= {issue["path"] for issue in graph["issues"]}
    entries, generated = [], []
    for name in DIAGNOSTICS:
        suffix = ".json" if name == "preprocessing" else ".csv"
        target = tables + "/" + name + suffix
        if safe_path(root, target).exists():
            continue  # Never overwrite an existing scientific table.
        candidates = [row for row in rows if row["path"].startswith(tables + "/" + name + "_")
                      and row["path"].endswith(suffix) and _allowed(row["path"], "diagnostic")]
        if len(candidates) < 2 or any(row["tracked"] != "False" or row["hash_state"] != "verified"
                or any(_under(row["path"], key) or _under(key, row["path"]) for key in protected)
                for row in candidates):
            continue
        frames, records = [], {}
        for row in candidates:
            path = _file(root, row)
            variant = path.stem.removeprefix(name + "_")
            if suffix == ".json":
                records[variant] = json.loads(path.read_text(encoding="utf-8-sig"))
            else:
                frame = pd.read_csv(path, float_precision="round_trip")
                for key, value in (("variant_id", variant), ("base_algorithm", variant.split("__")[0])):
                    if key in frame:
                        if not frame[key].eq(value).all():
                            raise ValueError("Inconsistent diagnostic variant")
                    else:
                        frame.insert(0, key, value)
                frames.append(frame)
            _file(root, row)
        new = stage / "new" / target
        if suffix == ".json":
            write_json(new, records)
        else:
            write_table(new, pd.concat(frames, ignore_index=True, sort=False))
        generated.append({"path": target, "sha256": file_sha256(new), "size_bytes": new.stat().st_size})
        entries.extend(_entry(row, "diagnostic") for row in candidates)
    return entries, generated


def _archive_check(path, entries):
    expected = {row["path"]: row for row in entries}
    if len(expected) != len(entries):
        raise ValueError("Duplicate operational archive member")
    try:
        archive = ZipFile(path)
    except BadZipFile as exc:
        raise ValueError("Invalid operational ZIP") from exc
    with archive:
        if sorted(archive.namelist()) != sorted(expected):
            raise ValueError("Operational archive member set differs")
        for name, row in expected.items():
            digest = sha256()
            with archive.open(name) as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(block)
            if archive.getinfo(name).file_size != row["size_bytes"] or digest.hexdigest() != row["sha256"]:
                raise ValueError("Operational archive member hash differs")


def verify_retention_receipt(root, directory, plan, receipt):
    if plan.get("scope") != "temporary_operational_compaction":
        raise ValueError("Invalid operational compaction scope")
    entries = plan["entries"]
    if any(not _allowed(row["path"], row["kind"]) for row in entries):
        raise ValueError("Unauthorized operational compaction path")
    archive = verified_file(root, (directory / ARCHIVE).relative_to(root).as_posix(), receipt["archive_sha256"])
    _archive_check(archive, entries)
    if receipt["state"] != "complete" or receipt["removed"] != len(entries):
        raise ValueError("Incomplete operational compaction")
    for item in plan["generated"]:
        path = item["path"]
        if not re.fullmatch(r"results/model_1/runs/training_[A-Za-z0-9_]+/tables/(?:high_lithium_confusion|high_lithium_residuals|robustness)\.csv|results/model_1/runs/training_[A-Za-z0-9_]+/tables/preprocessing\.json", path):
            raise ValueError("Unauthorized generated table")
        verified_file(root, path, item["sha256"], size=item["size_bytes"])
    return {row["path"]: {"source": row["path"], "destination": archive.relative_to(root).as_posix(),
                          "sha256": row["sha256"], "size_bytes": row["size_bytes"], "archived": True,
                          "kind": row["kind"], "generated": plan["generated"]} for row in entries}


def compact_operational(audit, selected, root=PROJECT_ROOT, *, reports=None):
    root = Path(root).resolve(strict=True)
    rows, graph, audit_hash = _load_audit(root, audit)
    assert_idle(root)
    tracked, known = git_tracked(root)
    if not known:
        raise ValueError("Git inventory unavailable")
    directory = safe_path(root, "results/packaging/migrations/operational_compact_" + uuid4().hex)
    directory.mkdir(parents=True, exist_ok=False)
    stage = directory / "staging"
    stage.mkdir()
    entries = _test_candidates(root, rows, selected)
    eligible = reports is None or any(
        item["source"].startswith("results/model_1/runs/") and reports.get(key, {}).get("state") == "complete"
        for key, item in selected.items())
    diagnostics, generated = _diagnostic_candidates(root, rows, graph, stage) if eligible else ([], [])
    entries.extend(diagnostics)
    if not entries:
        shutil.rmtree(directory)
        return None, {"state": "complete", "removed": 0, "generated": 0}
    if any(row["path"].casefold() in {p.casefold() for p in tracked} for row in entries):
        raise ValueError("Tracked operational artifact")
    if any(item["path"].casefold() in {p.casefold() for p in tracked} for item in generated):
        raise ValueError("Tracked compact destination")
    plan = {"scope": "temporary_operational_compaction", "audit_manifest_sha256": audit_hash,
            "entries": entries, "generated": generated}
    write_json(directory / "plan.json", plan)
    archive = directory / ARCHIVE
    with ZipFile(archive, "x", compression=ZIP_DEFLATED, compresslevel=6) as zipfile:
        for row in entries:
            zipfile.write(_file(root, {**row, "hash_state": "verified"}), row["path"])
    _archive_check(archive, entries)
    receipt = {"state": "prepared", "plan_sha256": canonical_json_hash(plan),
               "archive_sha256": file_sha256(archive), "removed": 0, "generated": 0}
    write_json(directory / "receipt.json", receipt)
    moved, published = [], []
    try:
        for row in entries:
            assert_idle(root)
            source = _file(root, {**row, "hash_state": "verified"})
            target = stage / "original" / row["path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            source.rename(target)
            moved.append((source, target))
            if file_sha256(target) != row["sha256"]:
                raise ValueError("Staged evidence differs")
        for item in generated:
            source = stage / "new" / item["path"]
            target = safe_path(root, item["path"])
            if target.exists() or file_sha256(source) != item["sha256"]:
                raise ValueError("Compact destination changed")
            source.rename(target)
            published.append((target, source))
        _archive_check(archive, entries)
        receipt.update(state="complete", removed=len(entries), generated=len(generated))
        verify_retention_receipt(root, directory, plan, receipt)
        write_json(directory / "receipt.json", receipt)
    except BaseException:
        for target, source in reversed(published):
            target.rename(source)
        for source, target in reversed(moved):
            if source.exists():
                raise RuntimeError("Original reappeared; retain staging and archive for recovery")
            target.rename(source)
        receipt.update(state="rolled_back", removed=0, generated=0)
        write_json(directory / "receipt.json", receipt)
        raise
    # Original bytes remain in the verified ZIP, not in historical development folders.
    shutil.rmtree(stage)
    for row in entries:
        if row["kind"] == "test":
            parent = (root / row["path"]).parent
            boundary = root.joinpath(*PurePosixPath(row["path"]).parts[:5])
            while parent.is_relative_to(boundary):
                try:
                    parent.rmdir()
                except OSError:
                    break
                parent = parent.parent
    return directory, receipt
