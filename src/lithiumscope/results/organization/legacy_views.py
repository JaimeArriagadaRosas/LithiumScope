"""Migrate old presentation workbooks without changing scientific source files."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from openpyxl import Workbook, load_workbook

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.excel_exporter import _style_sheet, _sheet_name, EXCEL_ROWS, EXCEL_COLUMNS
from .themes import theme, variant_family

META = {"index", "Diccionario", "Fuentes", "Omisiones"}


def _rows(sheet):
    return list(sheet.values)


def _source_index(workbook):
    if "Fuentes" not in workbook.sheetnames:
        return {}
    rows = _rows(workbook["Fuentes"])
    return {row[0]: (row[1], row[2]) for row in rows[1:] if len(row) >= 3 and row[0]}


def _safe_name(raw, used):
    name = _sheet_name(raw)
    if name.casefold() in used:
        name = _sheet_name(raw[:22] + "_" + sha256(raw.encode()).hexdigest()[:8])
    if name.casefold() in used:
        raise ValueError("Duplicate presentation sheet")
    used.add(name.casefold())
    return name


def _theme_name(name, sources):
    source = sources.get(name, (name, None))[0]
    stem = Path(source).stem
    if stem.startswith("pred_"):
        return "predictions"
    if stem.startswith("folds_"):
        return "competition"
    return theme(stem, "training")


def _append_rows(sheet, rows):
    for row in rows:
        sheet.append(row)
    _style_sheet(sheet)


def _metadata(workbook, book, names):
    for name in ("Fuentes", "Diccionario", "Omisiones"):
        if name not in workbook.sheetnames:
            continue
        rows = _rows(workbook[name])
        if not rows:
            continue
        if name == "Omisiones":
            if "Omissions" not in book.sheetnames:
                _append_rows(book.create_sheet("Omissions"), rows)
        else:
            filtered = [rows[0], *(row for row in rows[1:] if row and row[0] in names)]
            if len(filtered) > 1:
                _append_rows(book.create_sheet("Original " + name), filtered)


def _build_group(workbook, names, sources, directory, group, digest):
    book = Workbook()
    index = book.active
    index.title = "index"
    index.append(["sheet", "original_sheet", "first_row", "rows", "columns", "source_file", "source_sha256"])
    used = {"index", "original fuentes", "original diccionario", "omissions"}
    families = defaultdict(list)
    for name in names:
        source = sources.get(name, (name, None))[0]
        family = variant_family(Path(source).stem)
        rows = _rows(workbook[name])
        if not rows or not rows[0]:
            raise ValueError("Empty legacy worksheet")
        # Group only a known family, using the original complete source schema.
        key = (family[0], tuple(rows[0])) if family else (name, None)
        families[key].append((name, rows, family, source))
    checks = []
    for (prefix, header), items in families.items():
        merge = (header is not None and len(items) > 1 and len(header) + 2 <= EXCEL_COLUMNS
                 and 1 + sum(len(rows)-1 for _, rows, _, _ in items) <= EXCEL_ROWS
                 and "_source_sheet" not in header and "_source_variant" not in header)
        if merge:
            sheet = book.create_sheet(_safe_name(prefix, used))
            sheet.append(["_source_sheet", "_source_variant", *header])
            first = 2
            for name, rows, family, _ in items:
                for row in rows[1:]:
                    sheet.append([name, family[1], *row])
                count = len(rows)-1
                original_file, source_digest = sources.get(name, (None, None))
                index.append([sheet.title, name, first, count, len(header), original_file, source_digest])
                checks.append((sheet.title, first, count, 2, rows))
                first += count
            _style_sheet(sheet)
        else:
            for name, rows, _, _ in items:
                sheet = book.create_sheet(_safe_name(name, used))
                _append_rows(sheet, rows)
                original_file, source_digest = sources.get(name, (None, None))
                index.append([sheet.title, name, 2, len(rows)-1, len(rows[0]), original_file, source_digest])
                checks.append((sheet.title, 2, len(rows)-1, 0, rows))
    _metadata(workbook, book, set(names))
    _style_sheet(index)
    for cell in index["A"][1:]:
        cell.hyperlink = "#'" + cell.value.replace("'", "''") + "'!A1"
    details = book.create_sheet("Migration")
    _append_rows(details, [["field", "value"], ["original_workbook_sha256", digest],
                           ["scope", "presentation_only"], ["original_sheets", len(names)]])
    path = directory / f"{group}.xlsx"
    book.save(path)
    book.close()
    check = load_workbook(path, read_only=True, data_only=False)
    try:
        for name, first, count, offset, rows in checks:
            sheet = check[name]
            header = next(sheet.iter_rows(min_row=1, max_row=1, min_col=offset+1,
                                          max_col=offset+len(rows[0]), values_only=True))
            restored = [header]
            if count:
                restored.extend(sheet.iter_rows(min_row=first, max_row=first+count-1, min_col=offset+1,
                                               max_col=offset+len(header), values_only=True))
            if restored != rows:
                raise ValueError(f"Legacy presentation values changed: {name}")
    finally:
        check.close()
    return path


def migrate_view(source, destination):
    """Stage themed workbooks and check every original data sheet before publishing."""
    source = Path(source)
    destination = Path(destination)
    destination.mkdir(parents=True, exist_ok=True)
    digest = file_sha256(source)
    workbook = load_workbook(source, read_only=True, data_only=False)
    try:
        sources = _source_index(workbook)
        groups = defaultdict(list)
        for name in workbook.sheetnames:
            if name not in META:
                groups[_theme_name(name, sources)].append(name)
        paths = [_build_group(workbook, names, sources, destination, group, digest)
                 for group, names in sorted(groups.items())]
        if file_sha256(source) != digest:
            raise ValueError("Legacy workbook changed")
    finally:
        workbook.close()
    return paths
