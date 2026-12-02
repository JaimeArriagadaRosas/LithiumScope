"""Lossless candidate diagnostics: one workbook, homogeneous sheets by family."""
import csv
import json
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import Workbook, load_workbook

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_json
from lithiumscope.results.excel_exporter import _style_sheet, EXCEL_ROWS, EXCEL_COLUMNS
from lithiumscope.results.organization.eda_tables import _read_source, _typed, _encode
from lithiumscope.results.packaging.cache_policy import safe_path

CATALOG = "candidate_diagnostics.json"
BOOK = "candidate_diagnostics.xlsx"
FAMILIES = ("high_lithium_confusion", "high_lithium_residuals", "robustness", "reliability")


def family_of(name):
    if not name.endswith(".csv") or Path(name).name != name:
        return None
    for prefix in FAMILIES:
        if name.startswith(prefix + "_"):
            return prefix, name.removesuffix(".csv")[len(prefix)+1:]
    return None


def _restore(sheet, name, record):
    header = next(sheet.iter_rows(min_row=1, max_row=1, min_col=2,
                                  max_col=record["columns"]+1, values_only=True))
    rows = [list(header)]
    start = record["first_row"]
    count = record["rows"] - 1
    if count:
        for row in sheet.iter_rows(min_row=start, max_row=start+count-1,
                                   max_col=record["columns"]+1, values_only=True):
            if row[0] != family_of(name)[1]:
                raise ValueError("Candidate diagnostic variant differs")
            rows.append(["" if value is None else str(value) for value in row[1:]])
    raw = _encode(rows, record)
    if sha256(raw).hexdigest() != record["sha256"]:
        raise ValueError("Candidate diagnostic source hash differs")
    return raw


def verify_candidate_diagnostics(directory, *, restore=False):
    directory = Path(directory).resolve()
    catalog = json.loads(safe_path(directory, CATALOG).read_bytes())
    if catalog.get("schema_version") != 1 or not catalog["tables"]:
        raise ValueError("Invalid candidate diagnostic catalog")
    path = safe_path(directory, BOOK)
    if file_sha256(path) != catalog["workbook_sha256"]:
        raise ValueError("Candidate diagnostic workbook differs")
    workbook = load_workbook(path, read_only=True, data_only=False)
    originals = {}
    try:
        for name, record in catalog["tables"].items():
            family = family_of(name)
            if family is None or family[0] != record["sheet"] or safe_path(directory, name).exists():
                raise ValueError("Unexpected candidate diagnostic identity")
            data = _restore(workbook[record["sheet"]], name, record)
            if restore:
                originals[name] = data
    finally:
        workbook.close()
    return originals if restore else catalog


def _write(path, groups, *, numeric):
    workbook = Workbook()
    index = workbook.active
    index.title = "index"
    index.append(["sheet", "variant", "source_file", "first_row", "data_rows", "sha256"])
    records = {}
    for family, entries in sorted(groups.items()):
        ws = workbook.create_sheet(family)
        header = entries[0][1][0]
        ws.append(["source_variant", *header])
        for name, rows, record in entries:
            variant = family_of(name)[1]
            first = ws.max_row + 1
            for row in rows[1:]:
                ws.append([variant, *[_typed(v, h, numeric=numeric) for v, h in zip(row, header, strict=True)]])
                for cell in ws[ws.max_row]:
                    if isinstance(cell.value, str):
                        cell.data_type = "s"
            records[name] = {**record, "sheet": family, "first_row": first}
            index.append([family, variant, name, first, len(rows)-1, record["sha256"]])
        _style_sheet(ws)
    _style_sheet(index)
    for cell in index["A"][1:]:
        cell.hyperlink = "#'" + cell.value + "'!A1"
    workbook.save(path)
    workbook.close()
    book = load_workbook(path, read_only=True, data_only=False)
    try:
        for name, record in records.items():
            _restore(book[record["sheet"]], name, record)
    finally:
        book.close()
    return records


def compact_candidate_diagnostics(directory, *, protected=()):
    """Consolidate only same-schema, exactly reconstructible candidate tables."""
    directory = Path(directory).resolve()
    if (directory / CATALOG).exists():
        return verify_candidate_diagnostics(directory)
    if (directory / BOOK).exists():
        raise ValueError("Existing candidate diagnostic workbook")
    groups = {}
    for path in sorted(directory.glob("*.csv")):
        family = family_of(path.name)
        if family is None or path.name in protected:
            continue
        try:
            item = _read_source(path)
        except (UnicodeError, ValueError, csv.Error):
            continue
        if item is not None:
            groups.setdefault(family[0], []).append((path.name, *item))
    groups = {key: entries for key, entries in groups.items()
              if len(entries) > 1 and len({tuple(rows[0]) for _, rows, _ in entries}) == 1
              and "source_variant" not in entries[0][1][0]
              and len(entries[0][1][0])+1 <= EXCEL_COLUMNS
              and sum(len(rows)-1 for _, rows, _ in entries)+1 <= EXCEL_ROWS}
    if not groups:
        return None
    with TemporaryDirectory(prefix=".candidate-diagnostics-", dir=directory) as temp:
        stage = Path(temp)
        book = stage / BOOK
        try:
            records = _write(book, groups, numeric=True)
        except ValueError:
            records = _write(book, groups, numeric=False)
        catalog = {"schema_version": 1, "workbook_sha256": file_sha256(book), "tables": records}
        moved = []
        try:
            for name, record in records.items():
                path = safe_path(directory, name)
                if file_sha256(path) != record["sha256"]:
                    raise ValueError("Candidate diagnostic changed during export")
                path.rename(stage / name)
                moved.append(name)
            book.rename(directory / BOOK)
            write_json(directory / CATALOG, catalog)
            verify_candidate_diagnostics(directory)
        except BaseException:
            (directory / CATALOG).unlink(missing_ok=True)
            (directory / BOOK).unlink(missing_ok=True)
            for name in moved:
                (stage / name).rename(directory / name)
            raise
    return catalog
