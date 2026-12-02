"""Compact, reversible historical inference evidence."""
from __future__ import annotations

import csv
import io
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import contextmanager

from openpyxl import Workbook, load_workbook
from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.core.paths import resolve_artifact_path

RELATIVE = Path("results/diagnostics/inference/historical_parity")
TABLES = {
    "comparisons.xlsx": {
        "Model 1": "model_1_comparison.csv",
        "Model 2": "model_2_comparison.csv",
        "Paired cases": "paired_cases.csv",
        "Integrated decision": "decision_ranked.csv",
    },
    "frozen_evidence/inputs.xlsx": {
        "Cases": "frozen_evidence/cases.csv",
        "Source cases": "frozen_evidence/source_cases.csv",
    },
    "frozen_evidence/predictions.xlsx": {
        "Model 1": "frozen_evidence/model_1/predictions.csv",
        "Model 2": "frozen_evidence/model_2/predictions.csv",
    },
}


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\r\n").writerows(
        ["" if value is None else value for value in row] for row in rows)
    return stream.getvalue().encode("utf-8")


def restore_table(path, sheet, expected):
    workbook = load_workbook(path, read_only=True, data_only=False)
    try:
        rows = list(workbook[sheet].values)
        # Cells are deliberately strings to avoid Excel's 15-digit limit.
        if any(value is not None and not isinstance(value, str) for row in rows for value in row):
            raise ValueError("Historical workbook cell type changed")
        raw = csv_bytes(rows)
    finally:
        workbook.close()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"Historical table digest mismatch: {sheet}")
    return raw


def _write_workbook(source, destination, sheets):
    book = Workbook()
    book.remove(book.active)
    hashes = {}
    for sheet, relative in sheets.items():
        raw = (source / relative).read_bytes()
        rows = list(csv.reader(io.StringIO(raw.decode("utf-8"), newline="")))
        if csv_bytes(rows) != raw:
            raise ValueError(f"CSV is not exactly reversible: {relative}")
        ws = book.create_sheet(sheet)
        for row in rows:
            ws.append(row)
            for cell in ws[ws.max_row]:
                cell.data_type = "s"
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        hashes[relative] = sha256(raw).hexdigest()
    destination.parent.mkdir(parents=True, exist_ok=True)
    book.save(destination)
    for sheet, relative in sheets.items():
        restore_table(destination, sheet, hashes[relative])
    return hashes


def consolidate(root, destination):
    """Build a separate verified tree; caller publishes only after success."""
    root = Path(root).resolve()
    source = root / RELATIVE
    frozen = source / "frozen_evidence"
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=False)
    (destination / "frozen_evidence").mkdir()
    manifest = {"schema_version": 1, "tables": {}, "references": {}, "files": {}}
    for name, sheets in TABLES.items():
        manifest["tables"].update(_write_workbook(source, destination / name, sheets))
    for name in ("summary.json", "frozen_evidence/prediction_manifest.json"):
        (destination / name).write_bytes((source / name).read_bytes())
    sidecars = {}
    for q in sorted((frozen / "imagery").glob("*.json")):
        # Keep exact UTF-8 sidecar bytes as text, not a normalized replacement.
        sidecars[q.stem] = {"text": q.read_bytes().decode("utf-8"), "sha256": file_sha256(q)}
        patch = q.with_suffix(".npy")
        ref = root / "data/interim/model_2/integrated_demo" / patch.name
        digest = file_sha256(patch)
        if file_sha256(ref) != digest:
            raise ValueError("Historical imagery is not duplicated")
        manifest["references"][patch.relative_to(source).as_posix()] = {
            "path": ref.relative_to(root).as_posix(), "sha256": digest}
    (destination / "frozen_evidence/imagery_manifest.json").write_text(
        json.dumps(sidecars, indent=2, ensure_ascii=False), encoding="utf-8")
    for group in ("model_1", "model_2"):
        metadata = json.loads((frozen / group / "metadata.json").read_bytes())
        for name in ("metadata.json", "model.joblib"):
            q = frozen / group / name
            ref = root / "models" / group / "trained" / metadata["run_id"] / name
            digest = file_sha256(q)
            if file_sha256(ref) != digest:
                raise ValueError("Historical model is not duplicated")
            manifest["references"][q.relative_to(source).as_posix()] = {
                "path": ref.relative_to(root).as_posix(), "sha256": digest}
    for q in destination.rglob("*"):
        if q.is_file():
            manifest["files"][q.relative_to(destination).as_posix()] = file_sha256(q)
    (destination / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest


def load_manifest(root):
    base = Path(root) / RELATIVE
    manifest = json.loads((base / "manifest.json").read_bytes())
    if manifest.get("schema_version") != 1:
        raise ValueError("Unknown historical evidence schema")
    for name, digest in manifest["files"].items():
        if file_sha256(resolve_artifact_path(name, base)) != digest:
            raise ValueError(f"Historical evidence digest mismatch: {name}")
    for record in manifest["references"].values():
        if file_sha256(resolve_artifact_path(record["path"], root)) != record["sha256"]:
            raise ValueError("Historical reference digest mismatch")
    return manifest


@contextmanager
def restored_evidence(root):
    """Restore the exact CSV and sidecar bytes only in an ephemeral workspace."""
    root = Path(root)
    base = root / RELATIVE
    manifest = load_manifest(root)
    with TemporaryDirectory(prefix="historical-parity-") as tmp:
        target = Path(tmp)
        for name, sheets in TABLES.items():
            for sheet, relative in sheets.items():
                out = target / relative
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(restore_table(base / name, sheet, manifest["tables"][relative]))
        (target / "frozen_evidence/prediction_manifest.json").write_bytes(
            (base / "frozen_evidence/prediction_manifest.json").read_bytes())
        sidecars = json.loads((base / "frozen_evidence/imagery_manifest.json").read_bytes())
        for case_id, record in sidecars.items():
            if Path(case_id).name != case_id or case_id in {".", ".."}:
                raise ValueError("Invalid historical case identifier")
            raw = record["text"].encode("utf-8")
            if sha256(raw).hexdigest() != record["sha256"]:
                raise ValueError("Historical sidecar digest mismatch")
            key = f"frozen_evidence/imagery/{case_id}.npy"
            reference = manifest["references"][key]
            image = target / key
            image.parent.mkdir(parents=True, exist_ok=True)
            image.write_bytes(resolve_artifact_path(reference["path"], root).read_bytes())
            if file_sha256(image) != reference["sha256"]:
                raise ValueError("Historical imagery changed during restoration")
            image.with_suffix(".json").write_bytes(raw)
        yield target / "frozen_evidence"
