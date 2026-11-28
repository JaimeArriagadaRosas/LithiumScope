"""Temporary historical evidence preparation; the final ZIP is gated on portability."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile

from lithiumscope.core.hashing import file_sha256
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.packaging.cache_policy import safe_path, verified_file
from lithiumscope.results.atomic_exports import write_json

ROOT = Path(__file__).resolve().parents[1]
MAP = "docs/scientific/continuity/2026-11-26/restore_map.json"


def _mapping(root, map_relative):
    path = safe_path(root, map_relative)
    digest = file_sha256(path)
    mapping = json.loads(verified_file(root, map_relative, digest).read_text(encoding="utf-8-sig"))
    if not isinstance(mapping, dict) or not mapping:
        raise ValueError("Empty or invalid recovery map")
    seen_names, seen_paths = set(), set()
    rows = []
    for name, item in sorted(mapping.items()):
        if (not isinstance(name, str) or not name or name != PurePosixPath(name).name
                or name in {".", ".."} or "\\" in name or ":" in name
                or name.casefold() in seen_names or not isinstance(item, dict)):
            raise ValueError("Unsafe or duplicate archive member")
        relative, expected = item["destination"], item["sha256"]
        if (not isinstance(relative, str) or not relative.startswith("results/")
                or relative.startswith(("results/packaging/", "results/model_1/fine_tuning/",
                                        "results/model_2/fine_tuning/"))
                or relative.casefold() in seen_paths or not re.fullmatch(r"[0-9a-f]{64}", expected)):
            raise ValueError("Invalid recovery scope or identity")
        source = verified_file(root, relative, expected)
        rows.append({"archive_member": "originales/" + name, "path": relative,
                     "sha256": expected, "bytes": source.stat().st_size})
        seen_names.add(name.casefold())
        seen_paths.add(relative.casefold())
    verified_file(root, map_relative, digest)
    return mapping, digest, rows


def verify_archive(archive, mapping, plan):
    expected = {row["archive_member"]: row for row in plan["files"]}
    with ZipFile(archive, "r") as bundle:
        names = bundle.namelist()
        if (len(names) != len(set(names)) or set(names) != set(expected) | {"restore_map.json", "manifest.json"}
                or json.loads(bundle.read("restore_map.json")) != mapping
                or json.loads(bundle.read("manifest.json")) != plan):
            raise ValueError("Archive membership or provenance differs")
        for name, row in expected.items():
            if bundle.getinfo(name).file_size != row["bytes"]:
                raise ValueError("Archive size mismatch: " + name)
            digest = sha256()
            with bundle.open(name) as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                    digest.update(chunk)
            if digest.hexdigest() != row["sha256"]:
                raise ValueError("Archive checksum mismatch: " + name)


def package(root=ROOT, *, map_relative=MAP, apply=False, private_backup=False):
    if apply and not private_backup:
        raise ValueError("Historical packaging blocked pending portability and hash reconciliation")
    root = Path(root).resolve(strict=True)
    mapping, map_digest, rows = _mapping(root, map_relative)
    plan = {"schema_version": 1, "scope": "explicit_recovered_history_private_backup",
            "recovery_map": map_relative, "recovery_map_sha256": map_digest, "files": rows,
            "file_count": len(rows), "source_bytes": sum(row["bytes"] for row in rows),
            "public_release_authorized": False, "source_deletion_authorized": False,
            "original_bytes_preserved": True, "fits": 0}
    identity = canonical_json_hash(plan)
    if not apply:
        return None, plan
    base = safe_path(root, "results/packaging/historical")
    base.mkdir(parents=True, exist_ok=True)
    directory = safe_path(root, f"results/packaging/historical/recovered_{identity[:20]}")
    archive = directory / "recovered-history.zip"
    if directory.exists():
        if not directory.is_dir():
            raise ValueError("Unexpected archive destination")
        receipt_path = safe_path(root, directory.relative_to(root).as_posix() + "/receipt.json")
        archive = safe_path(root, archive.relative_to(root).as_posix())
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        verify_archive(archive, mapping, plan)
        if receipt["plan_sha256"] != identity or receipt["zip_sha256"] != file_sha256(archive):
            raise ValueError("Existing archive receipt differs")
        return archive, plan
    directory.mkdir(exist_ok=False)
    temporary = directory / (".building-" + uuid4().hex + ".zip")
    try:
        with ZipFile(temporary, "x", compression=ZIP_DEFLATED, compresslevel=6) as bundle:
            for row in rows:
                source = verified_file(root, row["path"], row["sha256"], size=row["bytes"])
                bundle.write(source, row["archive_member"])
                verified_file(root, row["path"], row["sha256"], size=row["bytes"])
            bundle.writestr("restore_map.json", json.dumps(mapping, ensure_ascii=False, indent=2))
            bundle.writestr("manifest.json", json.dumps(plan, ensure_ascii=False, indent=2))
        verify_archive(temporary, mapping, plan)
        for row in rows:
            verified_file(root, row["path"], row["sha256"], size=row["bytes"])
        verified_file(root, map_relative, map_digest)
        # Unique directory is owned by this invocation. Never overwrite a ZIP.
        if archive.exists():
            raise FileExistsError("Unexpected archive already exists")
        temporary.rename(archive)
        write_json(directory / "receipt.json", {
            "state": "complete", "plan_sha256": identity, "zip_sha256": file_sha256(archive),
            "zip_bytes": archive.stat().st_size, "file_count": len(rows), "verified": True,
            "originals_retained": True, "publication_authorized": False})
    finally:
        temporary.unlink(missing_ok=True)
    return archive, plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Stage portable derivatives only, not a ZIP")
    parser.add_argument("--map", default=MAP, help="Explicit reviewed workspace-relative recovery map")
    parser.add_argument("--old-root", action="append", default=[], help="Explicit historical workspace root")
    parser.add_argument("--organize", type=Path, help="Verified portability stage directory")
    parser.add_argument("--finalize", type=Path, help="Organized historical stage: verify, then create ZIP only with --apply")
    parser.add_argument("--stage", type=Path, help="Original portability stage required by --finalize")
    args = parser.parse_args()
    from lithiumscope.results.packaging.history.historical_portability import prepare_history
    root = ROOT.resolve()
    _, digest, rows = _mapping(root, args.map)
    if args.finalize:
        if not args.stage or args.organize:
            parser.error("--finalize requires --stage and cannot be combined with --organize")
        from lithiumscope.results.packaging.history.history_archive import finalize_history
        archive, manifest, verification = finalize_history(root, args.stage, args.finalize, rows,
                                                          map_digest=digest, apply=args.apply)
        verified_file(root, args.map, digest)
        print(f"Restauración aislada: OK ({verification['restored_files']} archivos)")
        print(f"Contratos internos: {verification['internal_hash_links_verified']}")
        print(f"Dependencias externas no incluidas: {len(manifest['external_dependencies'])}")
        if archive:
            print("ZIP histórico portable verificado:", archive)
        else:
            print("Vista previa validada; añada --apply para crear el ZIP histórico.")
        print("No equivale a reproducción integral del entrenamiento. Originales intactos.")
        return
    if args.organize:
        from lithiumscope.results.packaging.history.history_reconciliation import reconcile_history
        directory, report = reconcile_history(root, args.organize, rows, map_digest=digest, apply=args.apply)
        print(f"Archivos organizados: {len(report['files'])} | Grupos: {len(report['groups'])}")
        print(f"Contratos hash revisados: {len(report['hash_links'])} | Actualizados: {len(report['hash_changes'])}")
        print(f"Bloqueos: {report['blocker_counts']}")
        if directory:
            print("Informe:", directory / "organization_report.json")
        print("ZIP definitivo bloqueado hasta verificar restauración.")
        return
    directory, report = prepare_history(root, rows, map_digest=digest, old_roots=args.old_root,
                                        apply=args.apply)
    verified_file(root, args.map, digest)
    print(f"Archivos recuperados verificados: {report['source_count']}")
    for state, count in sorted(report["counts"].items()):
        print(f"  {state}: {count}")
    for row in report["files"]:
        if row["state"] in {"blocked", "manual_privacy_review"}:
            print("  [REVISAR]", row["source"], ", ".join(row["findings"]))
    if directory:
        print("Informe:", directory / "portability_report.json")
    else:
        print("Vista previa; añada --apply para preparar copias corregidas.")
    print("ZIP definitivo bloqueado hasta reconciliar hashes y verificar restauración.")
    print("Originales conservados. Publicación y borrado no autorizados.")


if __name__ == "__main__":
    main()
