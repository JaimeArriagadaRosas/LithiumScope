"""H7: archive only verified portable historical derivatives, with a restore rehearsal."""
from __future__ import annotations

from hashlib import sha256
import json
from pathlib import Path
import stat
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.reproducibility import canonical_json_hash
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.packaging.cache_policy import safe_path, verified_file
from lithiumscope.results.packaging.history.history_verification import verify_organization, verify_restored, verify_external
from lithiumscope.results.packaging.review.privacy_audit import inspect_text


def _json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode("utf-8")


def _verify_zip(archive, manifest, report, verification, workdir):
    metadata = {"manifest.json": _json_bytes(manifest), "organization_report.json": _json_bytes(report),
                "verification.json": _json_bytes(verification)}
    expected = {row["archive_path"]: row for row in report["files"]}
    with ZipFile(archive, "r") as bundle:
        names = bundle.namelist()
        if (len(names) != len(set(names)) or len(names) != len({p.casefold() for p in names})
                or set(names) != set(expected) | set(metadata)):
            raise ValueError("ZIP membership differs")
        for info in bundle.infolist():
            mode = info.external_attr >> 16
            if info.is_dir() or stat.S_ISLNK(mode) or info.flag_bits & 1:
                raise ValueError("Unexpected ZIP entry type")
        for name, raw in metadata.items():
            if bundle.getinfo(name).file_size != len(raw) or bundle.read(name) != raw:
                raise ValueError("ZIP metadata differs")
        with TemporaryDirectory(prefix="history-zip-restore-", dir=workdir) as directory:
            restored = Path(directory).resolve()
            for name, row in expected.items():
                if bundle.getinfo(name).file_size != row["bytes"]:
                    raise ValueError("ZIP member size differs")
                raw = bundle.read(name)
                if sha256(raw).hexdigest() != row["portable_sha256"]:
                    raise ValueError("ZIP payload checksum differs")
                path = safe_path(restored, row["source"])
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as stream:
                    stream.write(raw)
            return verify_restored(restored, report, verification["external_dependencies"])


def finalize_history(root, stage, organized, source_rows, *, map_digest, apply=False):
    root = Path(root).resolve(strict=True)
    report, verification, payload = verify_organization(root, stage, organized, source_rows, map_digest=map_digest)
    manifest = {"schema_version": 1, "scope": "portable_recovered_historical_evidence",
                "files": report["files"], "groups": report["groups"],
                "organization_sha256": sha256(_json_bytes(report)).hexdigest(),
                "verification_sha256": sha256(_json_bytes(verification)).hexdigest(),
                "original_recovery_map_sha256": map_digest,
                "file_count": len(payload), "payload_bytes": sum(map(len, payload.values())),
                "restoration_verified": True, "contains_complete_training_runs": False,
                "external_dependencies": verification["external_dependencies"],
                "originals_retained": True, "publication_authorized": False, "fits": 0}
    if inspect_text(_json_bytes(manifest).decode("utf-8")):
        raise ValueError("Archive manifest contains privacy findings")
    identity = canonical_json_hash(manifest)
    if not apply:
        return None, manifest, verification
    directory = safe_path(root, "results/packaging/historical/portable_" + identity[:20])
    if directory.exists():
        archive = safe_path(root, directory.relative_to(root).as_posix() + "/development-history.zip")
        receipt_path = safe_path(root, directory.relative_to(root).as_posix() + "/receipt.json")
        if not receipt_path.is_file() or not archive.is_file():
            raise ValueError("Incomplete historical archive; preserve directory for manual reconciliation")
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        if receipt["state"] != "complete" or receipt["manifest_identity"] != identity or receipt["zip_sha256"] != file_sha256(archive):
            raise ValueError("Existing historical archive receipt differs")
        _verify_zip(archive, manifest, report, verification, directory)
        verified_file(root, archive.relative_to(root).as_posix(), receipt["zip_sha256"], size=receipt["zip_bytes"])
        verify_external(root, verification["external_dependencies"])
        for row in source_rows:
            verified_file(root, row["path"], row["sha256"])
        return archive, manifest, verification
    directory.mkdir(parents=True, exist_ok=False)
    temporary = directory / (".building_" + uuid4().hex + ".zip")
    archive = directory / "development-history.zip"
    try:
        with ZipFile(temporary, "x", compression=ZIP_DEFLATED, compresslevel=6) as bundle:
            for name, raw in sorted(payload.items()):
                bundle.writestr(name, raw)
            bundle.writestr("manifest.json", _json_bytes(manifest))
            bundle.writestr("organization_report.json", _json_bytes(report))
            bundle.writestr("verification.json", _json_bytes(verification))
        zip_restore = _verify_zip(temporary, manifest, report, verification, directory)
        verify_external(root, verification["external_dependencies"])
        for row in source_rows:
            verified_file(root, row["path"], row["sha256"])
        if archive.exists():
            raise FileExistsError("Unexpected historical ZIP")
        temporary.rename(archive)
        write_json(directory / "receipt.json", {
            "state": "complete", "manifest_identity": identity, "zip_sha256": file_sha256(archive),
            "zip_bytes": archive.stat().st_size, "zip_restoration": zip_restore,
            "originals_retained": True, "publication_authorized": False, "files_removed": 0})
    finally:
        temporary.unlink(missing_ok=True)
    return archive, manifest, verification
