"""Temporary migration of explicitly selected historical text evidence.

Never edit originals, rewrite operational manifests, deserialize models, or
authorize a release. Staged copies are publication derivatives, not checkpoints.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path, PureWindowsPath
import re
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import resolve_artifact_path
from lithiumscope.results.packaging.review.inventory import reparse
from lithiumscope.results.packaging.review.privacy_audit import inspect_text, LIMIT
from lithiumscope.results.atomic_exports import write_json

SUPPORTED = {".json", ".jsonl", ".csv", ".tsv", ".log", ".txt", ".md", ".yaml", ".yml"}


def normalize_known_roots(text, roots):
    """Replace only explicitly authorized old workspace prefixes, not arbitrary paths."""
    for raw in sorted(set(map(str, roots)), key=len, reverse=True):
        raw = raw.rstrip("\\/")
        if not raw or raw in {"/", "\\"} or re.fullmatch(r"[A-Za-z]:", raw):
            raise ValueError("Workspace root must not be an entire filesystem")
        if not (Path(raw).is_absolute() or PureWindowsPath(raw).is_absolute()):
            raise ValueError("Old root must be absolute")
        variants = {raw, raw.replace("\\", "/"), raw.replace("/", "\\")}
        variants |= {value.replace("\\", "\\\\") for value in tuple(variants)}
        for variant in sorted(variants, key=len, reverse=True):
            pattern = re.escape(variant) + r"(?=[\\/]|$|[\"'\s])"
            text = re.sub(pattern, "<PROJECT_ROOT>", text,
                          flags=re.IGNORECASE if PureWindowsPath(raw).drive else 0)
    return text


def _safe(root, relative):
    path = resolve_artifact_path(relative, root)
    lexical = root / relative
    for part in (lexical, *lexical.parents):
        if part == root:
            break
        if reparse(part):
            raise ValueError("Linked evidence cannot be migrated")
    if not path.is_file():
        raise ValueError("Missing evidence")
    return path


def migrate(root, inventory, roots, *, apply=False):
    root = Path(root).resolve(strict=True)
    with Path(inventory).open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows or any(not {"path", "sha256", "hash_state"} <= set(row) for row in rows):
        raise ValueError("Invalid inventory")
    out = root / "results/packaging/migrations" / (
        datetime.now(timezone.utc).strftime("migration_%Y%m%dT%H%M%SZ_") + uuid4().hex[:8])
    report = []
    seen = set()
    for row in rows:
        relative = row["path"]
        if relative in seen:
            raise ValueError("Duplicate migration selection")
        seen.add(relative)
        item = {"path": relative, "original_sha256": row["sha256"],
                "copy_sha256": None, "state": "blocked", "remaining_findings": []}
        report.append(item)
        if not relative.startswith(("results/", "logs/", "models/", "docs/")):
            item["state"] = "excluded_scope"
            continue
        if relative.startswith("results/packaging/"):
            item["state"] = "excluded_audit_or_migration"
            continue
        try:
            source = _safe(root, relative)
            if (row["hash_state"] != "verified" or source.suffix.lower() not in SUPPORTED
                    or source.stat().st_size > LIMIT or file_sha256(source) != row["sha256"]):
                item["state"] = "unverified_or_unsupported"
                continue
            original = source.read_bytes()
            encoding = "utf-16" if original.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
            text = original.decode(encoding)
            sanitized = normalize_known_roots(text, roots)
            if source.suffix.lower() == ".json":
                json.loads(sanitized)  # Preserve syntactic validity; do not edit hash contracts.
            remaining = inspect_text(sanitized)
            item["remaining_findings"] = [hit["kind"] for hit in remaining]
            if remaining:
                item["state"] = "manual_review_required"
                continue
            if sanitized == text:
                item["state"] = "unchanged"
                continue
            if file_sha256(source) != row["sha256"]:
                item["state"] = "changed_during_migration"
                continue
            item["state"] = "preview_derivative"
            if apply:
                for directory in (root / "results", root / "results/packaging",
                                  root / "results/packaging/migrations"):
                    if directory.exists() and (reparse(directory) or not directory.is_dir()):
                        raise ValueError("Unsafe migration destination")
                destination = out / "copies" / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                with destination.open("xb") as stream:
                    stream.write(sanitized.encode("utf-8"))
                item.update(state="staged_derivative", copy_sha256=file_sha256(destination))
        except (OSError, ValueError, UnicodeError):
            item["state"] = "blocked"
    result = {"scope": "publication_derivatives_only", "originals_modified": False,
              "publication_authorized": False, "operational_restore_authorized": False,
              "internal_hash_contracts_rewritten": False,
              "note": "Review linked manifests and remaining formats before any public bundle.",
              "files": report}
    if apply:
        out.mkdir(parents=True, exist_ok=True)
        write_json(out / "migration_manifest.json", result)
    return out if apply else None, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path, help="Reviewed CSV selection with original hashes")
    parser.add_argument("--old-root", action="append", default=[], help="Explicit historical workspace root")
    parser.add_argument("--apply", action="store_true", help="Write separate derivative copies only")
    args = parser.parse_args()
    directory, result = migrate(ROOT, args.inventory, [ROOT, *args.old_root], apply=args.apply)
    from collections import Counter
    print(json.dumps(dict(Counter(item["state"] for item in result["files"])), indent=2))
    print("Originales intactos. Publicación y restauración no autorizadas.")
    if directory:
        print(f"Manifest: {directory.relative_to(ROOT).as_posix()}/migration_manifest.json")


if __name__ == "__main__":
    main()
