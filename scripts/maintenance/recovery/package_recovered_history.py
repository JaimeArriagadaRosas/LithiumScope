"""Temporary historical evidence preparation; the final ZIP is gated on portability."""
from __future__ import annotations

import argparse
import json
from pathlib import Path, PurePosixPath
import re

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.packaging.cache_policy import safe_path, verified_file
from lithiumscope.results.packaging.history.historical_portability import _unique_object

ROOT = Path(__file__).resolve().parents[3]
MAP = "docs/scientific/continuity/2026-11-26/restore_map.json"


def _mapping(root, map_relative):
    path = safe_path(root, map_relative)
    digest = file_sha256(path)
    mapping = json.loads(verified_file(root, map_relative, digest).read_text(encoding="utf-8-sig"),
                         object_pairs_hook=_unique_object)
    if not isinstance(mapping, dict) or not mapping:
        raise ValueError("Empty or invalid recovery map")
    seen_names, seen_paths = set(), set()
    rows = []
    for name, item in sorted(mapping.items()):
        if (not isinstance(name, str) or not name or name != PurePosixPath(name).name
                or name in {".", ".."} or "\\" in name or ":" in name
                or name.casefold() in seen_names or not isinstance(item, dict)):
            raise ValueError("Unsafe or duplicate archive member")
        relative, expected = item.get("destination"), item.get("sha256")
        if (not isinstance(relative, str) or not relative.startswith("results/")
                or relative.startswith(("results/packaging/", "results/model_1/fine_tuning/",
                                        "results/model_2/fine_tuning/"))
                or relative.casefold() in seen_paths or not isinstance(expected, str)
                or not re.fullmatch(r"[0-9a-f]{64}", expected)):
            raise ValueError("Invalid recovery scope or identity")
        source = verified_file(root, relative, expected)
        rows.append({"path": relative,
                     "sha256": expected, "bytes": source.stat().st_size})
        seen_names.add(name.casefold())
        seen_paths.add(relative.casefold())
    verified_file(root, map_relative, digest)
    return mapping, digest, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Materialize the selected phase; ZIP only with --finalize")
    parser.add_argument("--map", default=MAP, help="Explicit reviewed workspace-relative recovery map")
    parser.add_argument("--old-root", action="append", default=[], help="Explicit historical workspace root")
    parser.add_argument("--organize", type=Path, help="Verified portability stage directory")
    parser.add_argument("--finalize", type=Path, help="Organized historical stage: verify, then create ZIP only with --apply")
    parser.add_argument("--stage", type=Path, help="Original portability stage required by --finalize")
    args = parser.parse_args()
    from lithiumscope.results.packaging.history.historical_portability import prepare_history
    if args.stage and not args.finalize:
        parser.error("--stage is only valid with --finalize")
    if args.old_root and (args.organize or args.finalize):
        parser.error("--old-root is only valid during portability preparation")
    if args.finalize and (not args.stage or args.organize):
        parser.error("--finalize requires --stage and cannot be combined with --organize")
    root = ROOT.resolve()
    _, digest, rows = _mapping(root, args.map)
    if args.finalize:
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
