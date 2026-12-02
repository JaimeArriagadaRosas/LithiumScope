"""Publish a reviewable evidence inventory; never move or remove input files."""
from __future__ import annotations

from collections import Counter
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import PROJECT_ROOT
from lithiumscope.results.atomic_exports import write_json, write_text
from lithiumscope.results.organization.relocations import canonical_reference
from lithiumscope.results.packaging.cache_policy import safe_path, verified_file
from lithiumscope.results.packaging.review.inventory import HASH_LIMIT, scan, reparse
from lithiumscope.results.packaging.review.provenance import discover
from lithiumscope.results.packaging.review.classification import classify, duplicates
from lithiumscope.results.packaging.review.privacy_audit import screen_inventory
from lithiumscope.results.packaging.review.storage_diagnosis import diagnose_storage
from lithiumscope.results.packaging.review.cli_inventory import diagnose_cli_references
from lithiumscope.results.packaging.review.dependency_review import review_dependencies
from lithiumscope.results.packaging.review.duplicate_review import review_duplicates
from lithiumscope.results.organization.inventory import organize_inventory


def _csv(path, rows, fields):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run_audit(root=PROJECT_ROOT, *, max_hash_bytes=HASH_LIMIT, progress=None):
    root = Path(root).resolve(strict=True)
    # Validate the output path before creating anything, including Windows junctions.
    base = root / "results/packaging/audits"
    for path in (root / "results", root / "results/packaging", base):
        if path.exists() or path.is_symlink():
            if reparse(path) or not path.is_dir() or not path.resolve().is_relative_to(root):
                raise ValueError("Unsafe evidence audit destination")
    def stage(name, detail):
        if progress:
            progress(name, None, None, detail)

    stage("inventory", "Exploración, metadatos y hashes")
    rows, scan_errors, tracked_known = scan(root, max_hash_bytes=max_hash_bytes, progress=progress)
    stage("dependencies", "Resolución de dependencias")
    edges, missing, record_issues, records = discover(root, rows)
    issues = scan_errors + record_issues
    stage("retention", "Clasificación y retención")
    retention = classify(rows, edges, records, tracked_known=tracked_known, issues=issues)
    stage("duplicates", "Detección de duplicados exactos")
    dup = duplicates(rows)
    stage("review", "Clasificación de dependencias y duplicados")
    dependency_review = review_dependencies(root, rows, missing)
    duplicate_review = review_duplicates(rows, dup, edges, issues)
    stage("results_layout", "Organización lógica de resultados")
    result_layout = organize_inventory(rows, edges, issues)
    stage("storage", "Diagnóstico de carpetas y sesiones")
    storage = diagnose_storage(root, rows, edges)
    stage("cli", "Referencias de la consola")
    cli = diagnose_cli_references(root, rows)
    stage("privacy", "Análisis de privacidad")
    privacy_findings, privacy_summary = screen_inventory(root, rows)
    stage("export", "Exportación y sellado del inventario")
    audit_id = datetime.now(timezone.utc).strftime("audit_%Y%m%dT%H%M%SZ_") + uuid4().hex[:8]
    destination = base / audit_id
    destination.mkdir(parents=True, exist_ok=False)
    counts = dict(Counter(row["hash_state"] for row in rows))
    root_counts = {name: {"files": sum(row["root"] == name for row in rows),
                          "bytes": sum(row["size_bytes"] for row in rows if row["root"] == name)}
                   for name in sorted({row["root"] for row in rows})}
    proposals = [row for row in retention if row["decision"] == "review_superseded_test"]
    report = {"schema_version": 1, "audit_id": audit_id,
              "created_at_utc": datetime.now(timezone.utc).isoformat(),
              "scope": "local_inventory_no_mutation_of_inputs",
              "state": "partial" if issues or missing or not tracked_known or
              any(row["hash_state"] != "verified" for row in rows) else "complete",
              "files": len(rows), "bytes": sum(row["size_bytes"] for row in rows),
              "hash_states": counts, "max_hash_bytes": max_hash_bytes,
              "tracked_inventory_known": tracked_known, "roots": root_counts,
              "dependency_links": len(edges), "unresolved_dependencies": len(missing),
              "unresolved_by_kind": dict(Counter(row["kind"] for row in missing)),
              "resolved_patterns": sum(row["kind"] == "pattern_match" for row in edges),
              "dependency_review_counts": dependency_review["counts"],
              "duplicate_review_categories": duplicate_review["categories"],
              "duplicate_authorized_delete_bytes": 0,
              "result_groups": result_layout["group_count"],
              "result_layout_counts": result_layout["layout_counts"],
              "scan_or_record_issues": len(issues), "duplicate_groups": len(dup),
              "review_test_runs": len(proposals), "review_bytes": sum(row["bytes"] for row in proposals),
              "cleanup_authorized": False, "files_deleted": 0, "fits": 0,
              "log_sessions": storage["session_count"],
              "cli_reference_findings": len(cli["findings"]),
              "cli_reference_scan_issues": len(cli["issues"]),
              "privacy_files_with_findings": privacy_summary["files_with_findings"],
              "privacy_source_files_with_findings": privacy_summary["source_files_with_findings"],
              "privacy_publication_authorized": False}
    _csv(destination / "inventory.csv", rows, ["path", "root", "size_bytes", "mtime_ns",
                                               "sha256", "hash_state", "tracked", "retention", "privacy_state"])
    _csv(destination / "duplicates.csv", dup, ["sha256", "size_bytes", "copies", "paths"])
    _csv(destination / "missing_artifacts.csv", missing,
         ["owner", "target", "kind", "expected_sha256", "status"])
    _csv(destination / "privacy_findings.csv", privacy_findings,
         ["path", "kind", "count", "first_line", "location"])
    write_json(destination / "privacy_summary.json", privacy_summary)
    write_json(destination / "storage_diagnosis.json", storage)
    write_json(destination / "cli_references.json", cli)
    write_json(destination / "dependencies.json", {"edges": edges, "issues": issues})
    write_json(destination / "dependency_review.json", dependency_review)
    write_json(destination / "duplicate_review.json", duplicate_review)
    write_json(destination / "results_layout.json", result_layout)
    write_json(destination / "retention_plan.json", {"test_runs": retention,
               "policy": "preserve latest and latest valid; protect linked or uncertain evidence"})
    write_json(destination / "cleanup_plan.json", {"authorized": False, "delete": [],
               "review_only": proposals, "note": "No automatic deletion; inspect full inventory first."})
    lines = ["# Diagnóstico de evidencias", "", f"Estado: {report['state']}",
             f"Archivos: {len(rows)} | Bytes: {report['bytes']}",
             f"Vínculos: {len(edges)} | No verificados/ausentes: {len(missing)}",
             f"Grupos duplicados exactos: {len(dup)}",
             f"Tests antiguos para revisión: {len(proposals)}",
             f"Sesiones de log inventariadas: {storage['session_count']}",
             f"Referencias CLI para revisión: {len(cli['findings'])}",
             f"Archivos con posibles datos privados: {privacy_summary['files_with_findings']}",
             "", "No se borraron ni movieron entradas. Hash limitado por tamaño; "
             "un hash ausente no demuestra igualdad. Las referencias detectadas no son un grafo exhaustivo; "
             "las rutas dinámicas, otros clones y archivos externos requieren revisión manual.",
             "No compartir públicamente sin revisar rutas, datos y contenido."]
    lines.extend(f"- {name}: {value['files']} archivos, {value['bytes']} bytes"
                 for name, value in root_counts.items())
    write_text(destination / "audit_report.md", "\n".join(lines) + "\n")
    from lithiumscope.results.excel_exporter import export_csv_workbook
    export_csv_workbook(destination / "packaging_audit.xlsx", destination.glob("*.csv"), strict=False)
    report["outputs"] = {path.name: file_sha256(path) for path in sorted(destination.iterdir())}
    write_json(destination / "manifest.json", report)
    return destination, report


def _read(root, relative, digest=None):
    path = safe_path(root, relative) if digest is None else verified_file(root, relative, digest)
    return json.loads(path.read_text(encoding="utf-8-sig"))


def _relative(root, path):
    return Path(path).relative_to(root).as_posix()


def _load_audit(root, directory):
    relative = _relative(root, directory)
    if Path(relative).parent.as_posix() != "results/packaging/audits":
        raise ValueError("Expected a local audit directory")
    manifest_path = relative + "/manifest.json"
    manifest = _read(root, manifest_path)
    if (manifest["scope"] != "local_inventory_no_mutation_of_inputs"
            or manifest["tracked_inventory_known"] is not True or manifest["files_deleted"] != 0):
        raise ValueError("Audit cannot authorize a cleanup preview")
    for name in ("inventory.csv", "dependencies.json", "missing_artifacts.csv"):
        verified_file(root, relative + "/" + name, manifest["outputs"][name])
    with verified_file(root, relative + "/inventory.csv", manifest["outputs"]["inventory.csv"]).open(
            encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != manifest["files"] or len({row["path"] for row in rows}) != len(rows):
        raise ValueError("Incomplete inventory")
    dependencies = _read(root, relative + "/dependencies.json", manifest["outputs"]["dependencies.json"])
    return rows, dependencies, file_sha256(safe_path(root, manifest_path))


def _preflight_protection(root, rows, *, verify_live=True):
    prefixes = ("results/model_1/fine_tuning/preflight_", "results/model_1/fine_tuning/preflights/preflight_")
    reports = [r for r in rows if r["path"].startswith(prefixes) and r["path"].endswith("/preflight.json")]
    protected = set()
    latest = {}
    if not reports:
        # Other workspaces may not have reached M1 fine-tuning.
        return protected, latest
    reports.sort(key=lambda row: (int(row["mtime_ns"]), row["path"]))
    for row in reports:
        if row["hash_state"] != "verified":
            raise ValueError("Unverified preflight")
        report = _read(root, row["path"], row["sha256"])
        if report["state"] != "complete" or report["fits"] != 0 or not report["inputs"]:
            raise ValueError("Invalid preflight")
        protected.add(row["path"])
        # Preserve frozen logical identities, but verify/protect their current physical paths.
        current = {}
        for logical, digest in report["inputs"].items():
            physical = canonical_reference(logical)
            if physical in current and current[physical] != digest:
                raise ValueError("Conflicting digests for relocated preflight input")
            current[physical] = digest
            protected.update((logical, physical))
        if row["path"] in current and current[row["path"]] != row["sha256"]:
            raise ValueError("Conflicting preflight report identity")
        latest = {**current, row["path"]: row["sha256"]}
    if verify_live:
        for path, digest in latest.items():
            verified_file(root, path, digest)
    return protected, latest
