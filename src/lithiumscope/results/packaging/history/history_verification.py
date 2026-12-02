"""H6: independently rederive the organization and verify restoration of selected evidence."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import stat
from tempfile import TemporaryDirectory

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.packaging.cache_policy import safe_path, verified_file
from lithiumscope.results.packaging.history.history_reconciliation import reconcile_history, _read_json
from lithiumscope.results.packaging.history.historical_portability import _transform
from lithiumscope.results.packaging.review.inventory import reparse
from lithiumscope.results.packaging.review.privacy_audit import LIMIT, inspect_text


def _stage_path(root, path, prefix):
    path = Path(path)
    path = path if path.is_absolute() else root / path
    relative = path.relative_to(root).as_posix()
    checked = safe_path(root, relative)
    if (checked.parent != root / "results/packaging/migrations"
            or not checked.name.startswith(prefix) or not checked.is_dir()):
        raise ValueError("Unexpected historical staging directory")
    return checked


def _pointer(document, pointer):
    if not pointer.startswith("/"):
        raise ValueError("Invalid hash field pointer")
    for segment in pointer[1:].split("/"):
        key = segment.replace("~1", "/").replace("~0", "~")
        document = document[int(key)] if isinstance(document, list) else document[key]
    return document


def _screen(raw, relative, workspace):
    if len(raw) > LIMIT or inspect_text(relative):
        raise ValueError("Historical text or name outside verification scope")
    rendered, changes, _, findings = _transform(raw, Path(relative).suffix.lower(), (), workspace)
    if changes or findings or rendered != raw:
        raise ValueError("Historical content still requires privacy correction")


def _external_dependencies(root, report):
    dependencies = []
    for relative in sorted(set(report["external_references"])):
        path = safe_path(root, relative)
        if path.is_dir() and not reparse(path):
            dependencies.append({"path": relative, "kind": "directory",
                                 "sha256": None, "included": False})
        else:
            digest = file_sha256(path)
            verified = verified_file(root, relative, digest)
            dependencies.append({"path": relative, "kind": "file",
                                 "sha256": digest, "bytes": verified.stat().st_size, "included": False})
    return dependencies


def verify_external(root, dependencies):
    for item in dependencies:
        if item["kind"] == "file":
            verified_file(root, item["path"], item["sha256"], size=item["bytes"])
        elif item["kind"] == "directory":
            path = safe_path(root, item["path"])
            if not path.is_dir() or reparse(path):
                raise ValueError("External directory unavailable")
        else:
            raise ValueError("Invalid external dependency kind")


def verify_restored(root, report, dependencies):
    """Verify selected payloads and explicit hash contracts in an isolated tree."""
    root = Path(root).resolve(strict=True)
    files = report["files"]
    expected = {r["source"] for r in files}
    if len(expected) != len(files) or len({p.casefold() for p in expected}) != len(expected):
        raise ValueError("Duplicate restoration path")
    actual = set()
    for path in root.rglob("*"):
        if reparse(path):
            raise ValueError("Unsafe restored path")
        if path.is_file():
            actual.add(path.relative_to(root).as_posix())
        elif not path.is_dir():
            raise ValueError("Unexpected restored file type")
    if actual != expected:
        raise ValueError("Restored membership differs")
    for row in files:
        path = verified_file(root, row["source"], row["portable_sha256"], size=row["bytes"])
        _screen(path.read_bytes(), row["source"], root)
    external = {item["path"]: item for item in dependencies}
    internal_links = 0
    for edge in report["hash_links"]:
        owner = safe_path(root, edge["owner"])
        value = _pointer(_read_json(owner.read_bytes()), edge["field"])
        if edge["state"] == "verified_internal":
            digest = edge["portable_sha256"]
            verified_file(root, edge["target"], digest)
            if value != digest:
                raise ValueError("Restored internal hash contract differs")
            internal_links += 1
        elif edge["state"] == "verified_external_not_included":
            item = external.get(edge["target"])
            if (not item or item["kind"] != "file" or item["sha256"] != edge["historical_sha256"].lower()
                    or not isinstance(value, str) or value.lower() != item["sha256"]):
                raise ValueError("External hash contract differs")
        else:
            raise ValueError("Unresolved hash contract")
    return {"restored_files": len(files), "internal_hash_links_verified": internal_links,
            "external_dependencies_declared": len(dependencies),
            "standalone_training_reproduction_verified": False}


def verify_organization(root, stage, organized, source_rows, *, map_digest):
    root = Path(root).resolve(strict=True)
    stage = _stage_path(root, stage, "history_portable_")
    organized = _stage_path(root, organized, "history_organized_")
    relative = organized.relative_to(root).as_posix()
    report_path = safe_path(root, relative + "/organization_report.json")
    report_hash = file_sha256(report_path)
    report = _read_json(verified_file(root, relative + "/organization_report.json", report_hash).read_bytes())
    identity = report.get("report_identity")
    body = {k: v for k, v in report.items() if k != "report_identity"}
    if identity != canonical_json_hash(body):
        raise ValueError("Organization report identity differs")
    # A self-hash alone is not proof: rerun reconciliation from the verified H3 stage.
    _, rebuilt = reconcile_history(root, stage, source_rows, map_digest=map_digest)
    if rebuilt != body:
        raise ValueError("Organization no longer matches verified portability stage")
    if report["blockers"] or not report["internal_hash_contracts_reconciled"]:
        raise ValueError("Historical reconciliation has unresolved blockers")
    if not report["files"]:
        raise ValueError("Empty historical selection")
    if inspect_text(json.dumps(report, ensure_ascii=False)):
        raise ValueError("Organization metadata contains privacy findings")
    dependencies = _external_dependencies(root, report)
    if inspect_text(json.dumps(dependencies, ensure_ascii=False)):
        raise ValueError("External dependency metadata contains privacy findings")
    payload = {}
    with TemporaryDirectory(prefix="history-restore-", dir=organized) as directory:
        isolated = Path(directory).resolve()
        for row in report["files"]:
            if row["archive_path"] != "workspace/" + row["source"]:
                raise ValueError("Unexpected archive mapping")
            path = verified_file(root, relative + "/" + row["archive_path"],
                                 row["portable_sha256"], size=row["bytes"])
            raw = path.read_bytes()
            if sha256(raw).hexdigest() != row["portable_sha256"]:
                raise ValueError("Organized payload changed")
            target = safe_path(isolated, row["source"])
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(raw)
            payload[row["archive_path"]] = raw
        result = verify_restored(isolated, report, dependencies)
    verify_external(root, dependencies)
    for row in source_rows:
        verified_file(root, row["path"], row["sha256"])
    verified_file(root, relative + "/organization_report.json", report_hash)
    verification = {"schema_version": 1, "scope": "isolated_selected_historical_evidence",
                    "organization_sha256": report_hash, "organization_identity": identity,
                    "recovery_map_sha256": map_digest, "restoration_verified": True,
                    "text_privacy_screen_passed": True, "privacy_certification": False,
                    "external_dependencies": dependencies, **result,
                    "publication_authorized": False, "source_deletion_authorized": False,
                    "fits": 0}
    return report, verification, payload
