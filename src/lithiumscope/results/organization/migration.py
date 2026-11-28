"""Plan conservative physical relocation of complete historical result groups."""
from __future__ import annotations

from pathlib import Path, PurePosixPath
from uuid import uuid4

from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.organization.inventory import organize_inventory
from lithiumscope.results.packaging.cache_cleanup import _load_audit, _preflight_protection
from lithiumscope.results.packaging.cache_policy import safe_path, verified_file
from lithiumscope.results.packaging.inventory import git_tracked
from lithiumscope.results.packaging.log_migration import _related, _under, _validate_group
from lithiumscope.results.packaging.privacy_audit import inspect_file, LIMIT

_TEXT = {".json", ".csv", ".tsv", ".txt", ".md", ".jsonl"}
_MAINTENANCE = {"tests/reliability/persistence/test_result_relocation.py",
                "tests/reliability/persistence/test_results_organization.py"}


def _producer_text(root, rows):
    texts = []
    for row in rows:
        path = row["path"]
        if path.startswith(("src/lithiumscope/results/organization/", "src/lithiumscope/results/packaging/")) or path in _MAINTENANCE:
            continue
        if not path.startswith(("src/", "scripts/", "config/", "tests/")) or Path(path).suffix not in {".py", ".json", ".yaml", ".yml", ".toml", ".md"}:
            continue
        if row["hash_state"] != "verified" or int(row["size_bytes"]) > LIMIT:
            raise ValueError("Unverified producer or consumer")
        source = verified_file(root, path, row["sha256"])
        text = source.read_text(encoding="utf-8-sig").replace("\\", "/").casefold()
        verified_file(root, path, row["sha256"])
        texts.append((path, text))
    return texts


def _consumer_mentions(source, texts):
    parts = PurePosixPath(source).parts
    # Parent study names catch split path construction as well as complete literals.
    tokens = {source.casefold(), parts[2].casefold()}
    if parts[1] in {"generalization", "scientific_simulations"}:
        tokens.add(parts[1])
    return [path for path, text in texts if any(token in text for token in tokens)]


def build_result_plan(root, rows, graph, *, audit, audit_hash):
    tracked, known = git_tracked(root)
    if not known:
        raise ValueError("Git tracked inventory unavailable")
    protected, critical = _preflight_protection(root, rows)
    numeric_rows = [{**r, "size_bytes": int(r["size_bytes"]),
                     "tracked": r["tracked"] in (True, "True") if r["tracked"] in (True, False, "True", "False") else None}
                    for r in rows]
    layout = organize_inventory(numeric_rows, graph["edges"], graph["issues"])
    groups = [g for g in layout["groups"] if g["layout"] == "historical_contract"]
    try:
        texts = _producer_text(root, rows) if groups else []
        producer_error = False
    except (OSError, ValueError, UnicodeError):
        texts, producer_error = [], True
    result = []
    for group in groups:
        source, destination = group["physical_path"], group["logical_path"]
        members = sorted((r for r in rows if _under(r["path"], source)), key=lambda r: r["path"])
        blockers = [b for b in group["blockers"] if b != "historical_or_unknown_contract"]
        if any(_related(source, p) or _related(destination, p) for p in tracked if p):
            blockers.append("git_tracked")
        if any(_related(source, p) or _related(destination, p) for p in protected):
            blockers.append("preflight_protected")
        if not members or any(Path(r["path"]).name == ".active.json" for r in members):
            blockers.append("empty_or_active_group")
        if any(_under(e["owner"], source) and (not _under(e["target"], source)
               or e["status"] not in {"present", "verified"}) for e in graph["edges"]):
            blockers.append("external_or_unresolved_outbound_reference")
        consumers = _consumer_mentions(source, texts)
        if producer_error or consumers:
            blockers.append("producer_or_consumer_reference")
        if any(Path(r["path"]).suffix.lower() not in _TEXT for r in members):
            blockers.append("opaque_or_unsupported_payload")
        if not blockers:
            try:
                _validate_group(root, source, members)
                target = safe_path(root, destination)
                if not safe_path(root, source).is_dir() or target.exists() or target.is_symlink():
                    raise ValueError("Unexpected source or existing destination")
                for row in members:
                    path = safe_path(root, row["path"])
                    hits, state = inspect_file(path)
                    if hits or state != "screened_text":
                        raise ValueError("Unscreened or private payload")
                    text = path.read_text(encoding="utf-8-sig").replace("\\", "/").casefold()
                    if source.casefold() in text:
                        raise ValueError("Embedded original workspace reference")
                    verified_file(root, row["path"], row["sha256"])
            except (OSError, ValueError, UnicodeError):
                blockers.append("unsafe_changed_or_nonportable_group")
        files = [{"source": r["path"], "destination": destination + r["path"][len(source):],
                  "sha256": r["sha256"], "size_bytes": int(r["size_bytes"]), "mtime_ns": int(r["mtime_ns"])}
                 for r in members]
        result.append({"source": source, "destination": destination, "files": files,
                       "blockers": sorted(set(blockers)), "consumer_files": consumers,
                       "decision": "blocked" if blockers else "review_for_relocation"})
    return {"schema_version": 1, "scope": "self_contained_historical_result_relocation",
            "audit": audit, "audit_manifest_sha256": audit_hash, "critical_inputs": critical,
            "groups": result, "eligible_groups": sum(g["decision"] == "review_for_relocation" for g in result),
            "relocation_authorized": False, "files_moved": 0, "fits": 0,
            "limitations": "Static producer references are conservative; dynamic consumers require operator review."}


def plan_result_migration(audit, root=PROJECT_ROOT):
    root = Path(root).resolve(strict=True)
    rows, graph, digest = _load_audit(root, audit)
    plan = build_result_plan(root, rows, graph, audit=Path(audit).relative_to(root).as_posix(), audit_hash=digest)
    output = safe_path(root, "results/packaging/migrations/result_relocation_" + uuid4().hex)
    output.mkdir(parents=True, exist_ok=False)
    write_json(output / "plan.json", plan)
    return output, plan, canonical_json_hash(plan)
