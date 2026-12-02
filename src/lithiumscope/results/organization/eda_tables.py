"""Lossless consolidation of descriptive EDA CSVs, never fitted inputs."""
from __future__ import annotations

import csv
import io
import json
from hashlib import sha256
from pathlib import Path
import re
from tempfile import TemporaryDirectory

from openpyxl import Workbook, load_workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.excel_exporter import _style_sheet, _sheet_name, TEXT_LIMIT, EXCEL_ROWS, EXCEL_COLUMNS
from lithiumscope.results.packaging.review.privacy_audit import inspect_text
from lithiumscope.results.packaging.cache_policy import safe_path
from .themes import theme

CATALOG = "table_catalog.json"
# Explicit, audited descriptive tables only. Technical consumers keep CSV paths.
DESCRIPTIVE = frozenset({
    "categorical_source_association", "categorical_source_frequencies", "category_frequencies",
    "compositional_readiness", "exclusion_reasons", "missingness_patterns", "outer_band_coverage",
    "outer_chemical_support", "outer_identity_support_summary", "possible_identity_pairs",
    "preparation_stages", "qc_missing_oxide_patterns", "qc_recovery_summary",
    "spatial_buffer_sensitivity", "spearman_by_source", "target_analytical_review",
    "target_analytical_summary", "target_bands_by_group", "target_bands_by_publication",
    "target_bands_by_source", "target_tails", "identity_conflicts", "label_sensitivity",
    "outer_class_support", "outer_train_feature_separation", "patch_recovery_review",
    "qa_sensitivity", "sample_identity", "sample_provenance", "scene_quality",
    "spectral_high_correlation", "spectral_redundancy", "target_bands", "target_strata",
    "temporal_profiles",
})


def _encode(rows, record):
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator=record["line_ending"]).writerows(rows)
    return stream.getvalue().encode(record["encoding"])


def _read_source(path):
    raw = path.read_bytes()
    encoding = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
    text = raw.decode(encoding)
    rows = list(csv.reader(io.StringIO(text, newline=""), strict=True))
    if (not rows or not rows[0] or len(rows) > EXCEL_ROWS or len(rows[0]) > EXCEL_COLUMNS
            or inspect_text(text) or any(not v for v in rows[0])
            or len(set(rows[0])) != len(rows[0])
            or any(len(row) != len(rows[0]) for row in rows)
            or any(len(value) > TEXT_LIMIT or ILLEGAL_CHARACTERS_RE.search(value) for row in rows for value in row)
            or any(re.search(r"(?i)[a-z]:[/\\]|\\\\[^\\\s]+\\", value) for row in rows for value in row)):
        return None
    record = {"sha256": sha256(raw).hexdigest(), "encoding": encoding,
              "line_ending": "\r\n" if text.endswith("\r\n") else "\n",
              "rows": len(rows), "columns": len(rows[0])}
    if _encode(rows, record) != raw:
        return None
    return rows, record


def _typed(value, header, *, numeric=True):
    # Convert only lexical integers and short decimal values whose rendering
    # can be recovered exactly. Identifiers and long precision stay strings.
    if not numeric or re.search(r"(?i)(?:id|index|position|sample|code|source|publication|sha256)", header):
        return value
    if re.fullmatch(r"-?(?:0|[1-9]\d{0,13})", value) and str(int(value)) == value:
        return int(value)
    if re.fullmatch(r"-?(?:0|[1-9]\d*)\.\d+", value) and len(value.replace("-", "").replace(".", "")) <= 14:
        number = float(value)
        if str(number) == value:
            return number
    return value


def restore_csv(book, record):
    workbook = load_workbook(book, read_only=True, data_only=False)
    try:
        sheet = workbook[record["sheet"]]
        values = [["" if v is None else str(v) for v in row]
                  for row in sheet.iter_rows(min_row=1, max_row=record["rows"],
                                             min_col=1, max_col=record["columns"], values_only=True)]
    finally:
        workbook.close()
    raw = _encode(values, record)
    if sha256(raw).hexdigest() != record["sha256"]:
        raise ValueError(f"Descriptive table digest mismatch: {record['sheet']}")
    return raw


def _write_book(path, entries, *, numeric=True):
    workbook = Workbook()
    index = workbook.active
    index.title = "index"
    index.append(["sheet", "source_file", "rows", "columns", "sha256"])
    used = {"index"}
    for relative, rows, record in entries:
        key = Path(relative).stem
        name = _sheet_name(key)
        if name.casefold() in used:
            name = _sheet_name(key[:22] + "_" + sha256(relative.encode()).hexdigest()[:8])
        if name.casefold() in used:
            raise ValueError("Duplicate descriptive sheet")
        used.add(name.casefold())
        record["sheet"] = name
        ws = workbook.create_sheet(name)
        ws.append(rows[0])
        for cell in ws[1]:
            cell.data_type = "s"
        for row in rows[1:]:
            ws.append([_typed(v, h, numeric=numeric) for v, h in zip(row, rows[0], strict=True)])
            for cell in ws[ws.max_row]:
                if isinstance(cell.value, str):
                    cell.data_type = "s"
        _style_sheet(ws)
        index.append([name, relative, len(rows)-1, len(rows[0]), record["sha256"]])
    _style_sheet(index)
    for cell in index["A"][1:]:
        cell.hyperlink = "#'" + cell.value.replace("'", "''") + "'!A1"
    workbook.save(path)
    workbook.close()
    for _, _, record in entries:
        restore_csv(path, record)


def verify_catalog(directory):
    directory = Path(directory).resolve()
    catalog_path = directory / CATALOG
    if not catalog_path.is_file():
        return {}, {}
    data = json.loads(catalog_path.read_bytes())
    if data.get("schema_version") != 1:
        raise ValueError("Unsupported descriptive table catalog")
    tables, books = data["tables"], data["workbooks"]
    for name, digest in books.items():
        if file_sha256(safe_path(directory, name)) != digest:
            raise ValueError("Descriptive workbook hash differs")
    for name, record in tables.items():
        path = safe_path(directory, name)
        if path.parent != directory / "tables" or path.suffix != ".csv" or path.stem not in DESCRIPTIVE:
            raise ValueError("Unexpected descriptive table")
        if record["workbook"] not in books or path.exists():
            raise ValueError("Duplicate or missing descriptive evidence")
        restore_csv(safe_path(directory, record["workbook"]), record)
    return tables, books


def compact_eda_tables(directory):
    """Create verified workbooks, then remove only the represented CSVs."""
    directory = Path(directory).resolve()
    if (directory / CATALOG).exists():
        verify_catalog(directory)
        return json.loads((directory / CATALOG).read_bytes())
    groups = {}
    for path in sorted((directory / "tables").glob("*.csv")):
        if path.stem not in DESCRIPTIVE:
            continue
        try:
            item = _read_source(path)
        except (UnicodeError, csv.Error, ValueError):
            continue
        if item is not None:
            groups.setdefault(theme(path.stem, "eda"), []).append((path.relative_to(directory).as_posix(), *item))
    if not groups:
        return {"tables": {}, "workbooks": {}}
    catalog = {"schema_version": 1, "tables": {}, "workbooks": {}}
    with TemporaryDirectory(prefix=".compact-", dir=directory) as temp:
        stage = Path(temp)
        for group, entries in sorted(groups.items()):
            name = f"{group}.xlsx"
            path = stage / name
            try:
                _write_book(path, entries)
            except ValueError:
                _write_book(path, entries, numeric=False)
            rel = "tables/" + name
            if (directory / rel).exists():
                raise ValueError("Existing descriptive workbook")
            catalog["workbooks"][rel] = file_sha256(path)
            for relative, _, record in entries:
                catalog["tables"][relative] = {**record, "workbook": rel}
        moved, published = [], []
        try:
            for relative, record in catalog["tables"].items():
                source = directory / relative
                if file_sha256(source) != record["sha256"]:
                    raise ValueError("Descriptive CSV changed")
                backup = stage / source.name
                source.rename(backup)
                moved.append((backup, source))
            for rel in catalog["workbooks"]:
                source = stage / Path(rel).name
                destination = directory / rel
                source.rename(destination)
                published.append(destination)
            write_json(directory / CATALOG, catalog)
            verify_catalog(directory)
        except BaseException:
            (directory / CATALOG).unlink(missing_ok=True)
            for path in published:
                path.unlink(missing_ok=True)
            for source, destination in moved:
                source.rename(destination)
            raise
    return catalog



def logical_csv_bytes(path):
    """Resolve a descriptive CSV from its verified workbook when compacted."""
    path = Path(path)
    directory = path.parent.parent.resolve()
    relative = path.relative_to(path.parent.parent).as_posix()
    safe_path(directory, relative)
    if path.is_file():
        return path.read_bytes()
    if path.parent.name != "tables" or path.stem not in DESCRIPTIVE or path.suffix != ".csv":
        raise FileNotFoundError(path)
    catalog_path = safe_path(directory, CATALOG)
    if not catalog_path.is_file():
        raise FileNotFoundError(path)
    data = json.loads(catalog_path.read_bytes())
    if data.get("schema_version") != 1 or relative not in data["tables"]:
        raise FileNotFoundError(path)
    record = data["tables"][relative]
    manifest = json.loads(safe_path(directory, "manifest.json").read_bytes())
    artifacts = manifest["artifacts"]
    book = safe_path(directory, record["workbook"])
    digest = data["workbooks"][record["workbook"]]
    if file_sha256(book) != digest:
        raise ValueError("Descriptive workbook hash differs")
    if relative in artifacts:
        if artifacts[relative] != record["sha256"]:
            raise ValueError("Original EDA table identity differs")
    elif (artifacts.get(CATALOG) != file_sha256(catalog_path)
          or artifacts.get(record["workbook"]) != digest):
        raise ValueError("Descriptive catalog is not sealed")
    return restore_csv(book, record)


def read_eda_csv(path, **kwargs):
    import pandas as pd
    return pd.read_csv(io.BytesIO(logical_csv_bytes(path)), **kwargs)
