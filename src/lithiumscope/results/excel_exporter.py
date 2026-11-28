"""Shared atomic writer for human-readable workbooks; source evidence stays separate."""
from __future__ import annotations

from pathlib import Path
import re
from uuid import uuid4

import pandas as pd

EXCEL_ROWS = 1_048_576
EXCEL_COLUMNS = 16_384


def _sheet_name(raw: str) -> str:
    name = re.sub(r"[\[\]:*?/\\]", "_", str(raw)).strip("'")[:31].strip("'")
    return name or "Sheet"


def _prepare(sheets, include_index):
    if not sheets:
        raise ValueError("A workbook requires at least one table")
    normalized = {}
    used = set()
    index = []
    for raw_name, frame in sheets.items():
        name = _sheet_name(raw_name)
        if name.casefold() in used or (include_index and name.casefold() == "index"):
            raise ValueError(f"Duplicate or reserved workbook sheet name: {name}")
        if not isinstance(frame, pd.DataFrame):
            raise TypeError("Workbook sheets must be DataFrames")
        if len(frame) + 1 > EXCEL_ROWS or len(frame.columns) > EXCEL_COLUMNS:
            raise ValueError(f"Excel limits exceeded in {name}; retain the machine-readable source")
        used.add(name.casefold())
        normalized[name] = frame
        index.append({"sheet": name, "table": str(raw_name), "rows": len(frame),
                      "columns": len(frame.columns)})
    if include_index:
        return {"index": pd.DataFrame(index), **normalized}
    return normalized


def export_workbook(path: Path, sheets: dict[str, pd.DataFrame], *, include_index: bool = False) -> Path:
    """Publish complete XLSX atomically; never truncate data or overwrite a prior file on error."""
    path = Path(path)
    normalized = _prepare(sheets, include_index)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.stem}.{uuid4().hex}.xlsx")
    try:
        with pd.ExcelWriter(temporary, engine="openpyxl") as writer:
            for name, frame in normalized.items():
                frame.to_excel(writer, sheet_name=name, index=False)
                worksheet = writer.book[name]
                worksheet.freeze_panes = "A2"
                if len(frame.columns):
                    worksheet.auto_filter.ref = worksheet.dimensions
                for column_cells in worksheet.columns:
                    # Export data, not executable spreadsheet formulas.
                    for cell in column_cells:
                        if cell.data_type == "f":
                            cell.data_type = "s"
                    width = min(max((len(str(cell.value)) if cell.value is not None else 0)
                                    for cell in column_cells) + 2, 45)
                    worksheet.column_dimensions[column_cells[0].column_letter].width = max(width, 10)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path
