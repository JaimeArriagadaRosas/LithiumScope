"""One-time migration of the sealed M1 phase-6 output layout (2026-11-29).

Dry-run by default. Apply only after the matching storage-layout and reader
changes have been pulled, and while the project and all writers are stopped.
No fits, no deletions of evidence, no manifest/checkpoint rewrites.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import runpy

BASE = "results/model_1/fine_tuning"
PLAN = {'academic_887354853c592391bf3f': {'destination': 'runs/academic/academic_887354853c592391bf3f',
                                   'files': 96,
                                   'tree_sha256': '1b46a0855dc00c1fbc7dec9d83ef52e642b8b8bfb75105be945e73fcdff26e8a'},
 'diagnosis_20261128T181658Z_b30f7f5e': {'destination': 'diagnostics/diagnosis_20261128T181658Z_b30f7f5e',
                                         'files': 12,
                                         'tree_sha256': 'e934f228a9245a2977d980145e793100dc027aeda93aad498893a1586f6916b6'},
 'preflight_02c2a7d8d05463dd': {'destination': 'preflights/preflight_02c2a7d8d05463dd',
                                'files': 1,
                                'tree_sha256': 'bf3e15de266a04716ab33ff7cf3cf943b7c99bf4af2ddf4b9b4d6b37a467c891'},
 'preflight_d34a12ecef829f21': {'destination': 'preflights/preflight_d34a12ecef829f21',
                                'files': 1,
                                'tree_sha256': 'ce1766fbc2d257e71ccb7bf077194b9d07ca47b82c62abaf7f61912f5727dae2'},
 'preflight_ef79235640c5a09e': {'destination': 'preflights/preflight_ef79235640c5a09e',
                                'files': 1,
                                'tree_sha256': '7372320f36867eb2e285ac1533ee0b5e677336d6c8aeec79c09e99b04ed1760e'},
 'spatial_37cbd70d2459084cb71c': {'destination': 'runs/spatial/spatial_37cbd70d2459084cb71c',
                                  'files': 245,
                                  'tree_sha256': 'b36f21d16b89a0522465b5fb064a5ab7bb7eedfa9a4aec745b2543160ec5bba3'},
 'summary_a88d9481e442af0ebd79': {'destination': 'summaries/summary_a88d9481e442af0ebd79',
                                  'files': 4,
                                  'tree_sha256': 'f4baa4525bf0019054b82d059561dc0faed0e5831a08260681c7e531fec0e27a'}}

RECEIPT = "migration_phase6_20261129.json"


def fail(message):
    raise RuntimeError(message)


def linked(path):
    return path.is_symlink() or (
        path.exists() and bool(getattr(path.lstat(), "st_file_attributes", 0) & 0x400)
    )


def safe(path, root):
    current = root
    for part in path.relative_to(root).parts:
        current /= part
        if linked(current):
            fail(f"Linked path refused: {current}")
    return path


def digest_file(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def inventory(directory):
    if not directory.is_dir() or linked(directory):
        fail(f"Not a safe directory: {directory}")
    hashes = {}
    for item in directory.rglob("*"):
        if linked(item):
            fail(f"Linked artifact: {item}")
        if item.is_dir():
            continue
        if not item.is_file():
            fail(f"Unsupported artifact: {item}")
        if item.name.endswith((".lock", "-wal", "-shm", "-journal")):
            fail(f"Open or unresolved writer/SQLite journal: {item}")
        hashes[item.relative_to(directory).as_posix()] = digest_file(item)
    payload = json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode()
    return len(hashes), hashlib.sha256(payload).hexdigest()


def verify(directory, spec):
    count, digest = inventory(directory)
    if (count, digest) != (spec["files"], spec["tree_sha256"]):
        fail(f"Archive bytes differ for {directory}: {count} files, SHA={digest}. "
             "Do not overwrite or force migration; compare with the submitted ZIP.")
    if directory.name.startswith(("spatial_", "academic_")):
        run = json.loads((directory / "run.json").read_text(encoding="utf-8"))
        if run.get("state") != "completed" or run.get("active_process") is not None:
            fail(f"Run is not sealed: {directory}")
    return count


def check_layout(root):
    """Require the companion producer/consumer changes, not an old checkout."""
    layout = root / "src/lithiumscope/model_1/fine_tuning/storage_layout.py"
    resolver = root / "src/lithiumscope/results/organization/relocations.py"
    if not layout.is_file() or not resolver.is_file():
        fail("Layout v2 is not installed. Pull the companion code first.")
    # Execute only these known, trusted repository modules; no scientific entrypoints.
    if runpy.run_path(str(layout)).get("LAYOUT_VERSION") != 2:
        fail("Expected LAYOUT_VERSION = 2.")
    canonical = runpy.run_path(str(resolver)).get("canonical_reference")
    if not callable(canonical):
        fail("Historical evidence resolver is unavailable.")
    for old, spec in PLAN.items():
        logical = f"{BASE}/{old}/test-artifact"
        expected = f"{BASE}/{spec['destination']}/test-artifact"
        if canonical(logical) != expected:
            fail(f"Reader relocation missing: {logical} -> {expected}")


@contextmanager
def campaign_mutex(base):
    """Use the existing stable campaign mutex; refuse unresolved owner markers."""
    mutex = base / "campaign.mutex"
    marker = base / "campaign.lock"
    if linked(mutex) or linked(marker) or marker.exists():
        fail("Campaign lock exists or is unsafe. Resolve it before migrating.")
    fd = os.open(mutex, os.O_RDWR | os.O_CREAT, 0o600)
    try:
        if os.name == "nt":
            import msvcrt
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if marker.exists():
            fail("Campaign owner marker exists.")
        yield
    finally:
        os.close(fd)  # releases OS lock; the stable mutex file remains


def plan_moves(root, base):
    moves = []
    known = set(PLAN) | {s["destination"].split("/")[0] for s in PLAN.values()}
    known |= {"campaign.mutex", RECEIPT, RECEIPT + ".tmp"}
    unknown = [p.name for p in base.iterdir() if p.name not in known]
    if unknown:
        fail(f"Unrecognized root artifacts: {unknown}. Review; nothing is removed.")
    for old, spec in PLAN.items():
        source = safe(base / old, root)
        target = safe(base / spec["destination"], root)
        if source.exists() == target.exists():
            fail(f"Expected exactly one of {source} or {target}.")
        current = source if source.exists() else target
        count = verify(current, spec)
        moves.append((source, target, source.exists(), count))
    return moves


def migrate(root, apply=False, confirm_idle=False):
    root = root.resolve(strict=True)
    if not (root / "pyproject.toml").is_file():
        fail("Run from LithiumScope root or pass --root.")
    base = safe(root / BASE, root)
    if not base.is_dir():
        fail(f"Missing {base}")
    if not apply:
        moves = plan_moves(root, base)
        for source, target, pending, count in moves:
            print(f"{'MOVE' if pending else 'VERIFIED'} {source.name} -> "
                  f"{target.relative_to(base)} ({count} files)")
        print("DRY RUN: no files modified. Apply requires code layout v2 and --confirm-idle.")
        return
    if not confirm_idle:
        fail("Stop all LithiumScope/Optuna writers and pass --confirm-idle.")
    check_layout(root)
    with campaign_mutex(base):
        moves = plan_moves(root, base)
        receipt = safe(base / RECEIPT, root)
        if receipt.exists():
            prior = json.loads(receipt.read_text(encoding="utf-8"))
            if prior.get("plan") != PLAN or prior.get("state") != "complete":
                fail("Unexpected migration receipt; manual review required.")
            if any(pending for _, _, pending, _ in moves):
                fail("Receipt conflicts with actual layout.")
            print("Already migrated and verified.")
            return
        moved = []
        try:
            for source, target, pending, _ in moves:
                if pending:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if target.exists():
                        fail(f"Destination already exists: {target}")
                    source.rename(target)  # same filesystem; preserves exact file bytes
                    moved.append((source, target))
                    verify(target, PLAN[source.name])
            for source, target, _, _ in moves:
                if source.exists():
                    fail(f"Old directory still exists: {source}")
                verify(target, PLAN[source.name])
            record = {"schema_version": 1, "state": "complete",
                      "completed_at_utc": datetime.now(timezone.utc).isoformat(),
                      "files_verified": sum(m[3] for m in moves),
                      "plan": PLAN, "scientific_payloads_changed": False}
            temporary = safe(base / (RECEIPT + ".tmp"), root)
            if temporary.exists():
                fail("Previous temporary receipt exists; inspect before retrying.")
            with temporary.open("x", encoding="utf-8") as stream:
                json.dump(record, stream, indent=2, ensure_ascii=False)
                stream.flush()
                os.fsync(stream.fileno())
            temporary.replace(receipt)
        except BaseException:
            if not receipt.exists():
                for source, target in reversed(moved):
                    if not source.exists() and target.exists():
                        target.rename(source)
            raise
        print(f"Migration complete: {receipt}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--confirm-idle", action="store_true")
    args = parser.parse_args()
    migrate(args.root, args.apply, args.confirm_idle)


if __name__ == "__main__":
    main()
