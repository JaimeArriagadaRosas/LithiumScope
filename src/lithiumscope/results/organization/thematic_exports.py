"""Thematic human-readable exports with explicit source traceability."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import csv

import pandas as pd

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.excel_exporter import _csv_frame, _sheet_name, _excel_value, export_workbook, EXCEL_ROWS, EXCEL_COLUMNS
from .themes import theme, variant_family


def _insert(group, key, frame, *, salt=""):
    used = {name.casefold() for name in group} | {"index", "diccionario", "sources", "omissions"}
    name = _sheet_name(key)
    if name.casefold() in used:
        token = sha256(f"{key}:{salt}".encode()).hexdigest()[:8]
        name = _sheet_name(key[:22] + "_" + token)
    if name.casefold() in used:
        raise ValueError(f"Repeated thematic sheet: {key}")
    group[name] = frame
    return name


def grouped_sheets(sources, *, scope, existing=None, strict=True):
    groups = defaultdict(dict)
    provenance = defaultdict(list)
    variants = defaultdict(list)
    omissions = defaultdict(list)
    for key, frame in (existing or {}).items():
        _insert(groups[theme(key, scope)], key, frame)
    for path in sorted(map(Path, sources)):
        group = theme(path.stem, scope)
        try:
            digest = file_sha256(path)
            frame = _csv_frame(path)
            if len(frame) + 1 > EXCEL_ROWS or len(frame.columns) > EXCEL_COLUMNS:
                raise ValueError("Excel dimensions exceeded")
            for column in frame:
                frame[column].map(_excel_value)
            if file_sha256(path) != digest:
                raise ValueError(f"Source changed during export: {path.name}")
        except (OSError, ValueError, TypeError, csv.Error) as exc:
            if strict:
                raise
            omissions[group].append({"source_file": path.name, "reason": str(exc)})
            continue
        family = variant_family(path.stem) if scope == "training" else None
        if family:
            prefix, variant = family
            variants[(group, prefix)].append((path, variant, frame, digest))
        else:
            name = _insert(groups[group], path.stem, frame, salt=path.name)
            provenance[group].append({"sheet": name, "source_file": path.name,
                                      "sha256": digest, "rows": len(frame)})
    for (group, prefix), records in variants.items():
        schemas = {tuple(frame.columns) for _, _, frame, _ in records}
        if (len(schemas) == 1 and "_source_variant" not in next(iter(schemas))
                and "_source_file" not in next(iter(schemas))
                and sum(len(frame) for _, _, frame, _ in records) + 1 <= EXCEL_ROWS
                and len(next(iter(schemas))) + 2 <= EXCEL_COLUMNS):
            frames = []
            for path, variant, frame, _ in records:
                block = frame.copy()
                block.insert(0, "_source_file", path.name)
                block.insert(0, "_source_variant", variant)
                frames.append(block)
            name = _insert(groups[group], prefix, pd.concat(frames, ignore_index=True))
            start = 2
            for path, _, frame, digest in records:
                provenance[group].append({"sheet": name, "source_file": path.name,
                                          "sha256": digest, "rows": len(frame),
                                          "first_row": start, "last_row": start + len(frame) - 1})
                start += len(frame)
        else:
            for path, _, frame, digest in records:
                name = _insert(groups[group], path.stem, frame, salt=path.name)
                provenance[group].append({"sheet": name, "source_file": path.name,
                                          "sha256": digest, "rows": len(frame)})
    for group, rows in provenance.items():
        groups[group]["Sources"] = pd.DataFrame(rows)
    for group, rows in omissions.items():
        groups[group]["Omissions"] = pd.DataFrame(rows)
    return dict(groups)


def export_thematic(directory, sources, *, scope, existing=None, strict=True):
    """Prepare all views before publication; the source evidence stays intact."""
    directory = Path(directory)
    groups = grouped_sheets(sources, scope=scope, existing=existing, strict=strict)
    if not groups:
        return []
    directory.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".thematic-", dir=directory) as temp:
        stage = Path(temp)
        paths = [export_workbook(stage / f"{name}.xlsx", sheets, include_index=True)
                 for name, sheets in sorted(groups.items()) if sheets]
        published = []
        backups = []
        try:
            for path in paths:
                destination = directory / path.name
                if destination.exists():
                    backup = stage / (path.stem + ".previous")
                    destination.replace(backup)
                    backups.append((backup, destination))
                path.replace(destination)
                published.append(destination)
        except BaseException:
            for path in published:
                path.unlink(missing_ok=True)
            for backup, destination in backups:
                backup.replace(destination)
            raise
    return published
