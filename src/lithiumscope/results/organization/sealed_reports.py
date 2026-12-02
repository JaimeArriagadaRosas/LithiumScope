"""Reversible thematic reports for sealed fine-tuning evidence."""
from __future__ import annotations

import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.atomic_exports import write_json, write_table
from lithiumscope.results.excel_exporter import export_workbook
from lithiumscope.results.organization.eda_tables import _read_source, _write_book, restore_csv
from lithiumscope.results.packaging.cache_policy import safe_path

CATALOG = "report_tables.json"
# Detailed predictions remain machine-readable input, not spreadsheet storage.
TECHNICAL = {"predictions", "baseline_oof", "seed_predictions", "ridge_support"}
MAIN = {"spatial": "fine_tuning_report.xlsx", "academic": "academic_report.xlsx",
        "diagnosis": "diagnosis_report.xlsx"}


def report_group(name, kind, *, historical=False):
    stem = Path(name).stem
    if stem in TECHNICAL:
        return None
    if stem.startswith(("robustness_", "seed_", "physical_", "group_errors", "source_errors", "tail_errors", "worst_rows")):
        return "robustness_analysis.xlsx"
    if stem in {"optimization", "fold_parameters", "parameters", "ridge_trials"}:
        return "parameter_analysis.xlsx"
    if stem in {"ranking", "summary", "folds", "fold_metrics", "baseline_folds", "paired_phase5",
                "reference_checks", "development_decision", "paired_controls", "published_benchmark",
                "feature_shift", "fold_support", "paired_predictions"}:
        if historical:
            return {"spatial": "refinement_results.xlsx", "academic": "academic_results.xlsx",
                    "diagnosis": "diagnostic_results.xlsx"}[kind]
        return MAIN[kind]
    return None


def _catalog(directory):
    directory = Path(directory).resolve()
    path = safe_path(directory, CATALOG)
    value = json.loads(path.read_bytes())
    if value.get("schema_version") != 1 or value["kind"] not in MAIN:
        raise ValueError("Unsupported sealed report catalog")
    if not value["tables"] or not value["workbooks"]:
        raise ValueError("Empty sealed report catalog")
    return value


def _restore(directory, name, record, catalog, outputs):
    if not name.endswith(".csv") or Path(name).name != name or report_group(name, catalog["kind"], historical=catalog["historical"]) != record["workbook"]:
        raise ValueError("Unexpected compacted report table")
    if outputs.get(name) != record["sha256"] or safe_path(directory, name).exists():
        raise ValueError("Compacted report identity differs")
    workbook = safe_path(directory, record["workbook"])
    if file_sha256(workbook) != catalog["workbooks"][record["workbook"]]:
        raise ValueError("Compacted report workbook differs")
    return restore_csv(workbook, record)


def verify_report_catalog(directory, outputs=None):
    directory = Path(directory).resolve()
    catalog = _catalog(directory)
    if outputs is None:
        manifest = json.loads(safe_path(directory, "manifest.json").read_bytes())
        outputs = manifest["outputs"]
        if "table_catalog_sha256" in manifest and file_sha256(directory / CATALOG) != manifest["table_catalog_sha256"]:
            raise ValueError("Sealed report catalog differs")
    if set(catalog["workbooks"]) != {record["workbook"] for record in catalog["tables"].values()}:
        raise ValueError("Unexpected compacted report workbook")
    for name, record in catalog["tables"].items():
        _restore(directory, name, record, catalog, outputs)
    return catalog


def logical_report_csv(path):
    path = Path(path)
    directory = path.parent.resolve()
    catalog = _catalog(directory)
    manifest = json.loads(safe_path(directory, "manifest.json").read_bytes())
    if "table_catalog_sha256" in manifest and file_sha256(directory / CATALOG) != manifest["table_catalog_sha256"]:
        raise ValueError("Sealed report catalog differs")
    if path.name not in catalog["tables"]:
        raise FileNotFoundError(path)
    return _restore(directory, path.name, catalog["tables"][path.name], catalog, manifest["outputs"])


def compact_report(directory, outputs, kind, *, historical=False):
    """Consolidate only allowlisted exact-roundtrip CSVs; never overwrite sealed files."""
    directory = Path(directory).resolve()
    if (directory / CATALOG).exists():
        return verify_report_catalog(directory, outputs)
    groups = {}
    for name, digest in sorted(outputs.items()):
        if not name.endswith(".csv") or Path(name).name != name:
            continue
        group = report_group(name, kind, historical=historical)
        if group is None:
            continue
        path = safe_path(directory, name)
        if file_sha256(path) != digest:
            raise ValueError("Report source digest differs")
        try:
            item = _read_source(path)
        except (UnicodeError, ValueError, csv.Error):
            continue
        if item is not None:
            groups.setdefault(group, []).append((name, *item))
    if not groups:
        return None
    catalog = {"schema_version": 1, "kind": kind, "historical": historical, "tables": {}, "workbooks": {}}
    with TemporaryDirectory(prefix=".report-", dir=directory) as temp:
        stage = Path(temp)
        for group, entries in groups.items():
            if (directory / group).exists():
                raise ValueError("Refusing to replace an existing report")
            path = stage / group
            try:
                _write_book(path, entries)
            except ValueError:
                _write_book(path, entries, numeric=False)
            catalog["workbooks"][group] = file_sha256(path)
            for name, _, record in entries:
                catalog["tables"][name] = {**record, "workbook": group}
        moved, published = [], []
        try:
            for name, record in catalog["tables"].items():
                source = directory / name
                if file_sha256(source) != record["sha256"]:
                    raise ValueError("Report source changed")
                backup = stage / name
                source.rename(backup)
                moved.append((backup, source))
            for name in catalog["workbooks"]:
                target = directory / name
                (stage / name).rename(target)
                published.append(target)
            write_json(directory / CATALOG, catalog)
            verify_report_catalog(directory, outputs)
        except BaseException:
            (directory / CATALOG).unlink(missing_ok=True)
            for path in published:
                path.unlink(missing_ok=True)
            for source, target in moved:
                source.rename(target)
            raise
    return catalog


def _build_report_tables(directory, sheets, kind):
    """Keep the original logical output contract without duplicate descriptive CSVs."""
    directory = Path(directory)
    paths = [write_table(directory / f"{name}.csv", table) for name, table in sheets.items()]
    outputs = {path.name: file_sha256(path) for path in paths}
    catalog = compact_report(directory, outputs, kind)
    main = directory / MAIN[kind]
    if not main.exists():
        # Incompatible CSVs stay physical; only produce the required overview.
        fallback = {name: table for name, table in sheets.items()
                    if report_group(name + ".csv", kind) == MAIN[kind]}
        export_workbook(main, fallback, include_index=True)
    outputs[main.name] = file_sha256(main)
    extra = {"table_catalog_sha256": file_sha256(directory / CATALOG)} if catalog else {}
    return outputs, extra


def publish_report_tables(directory, sheets, kind):
    """Stage all tables before replacing an incomplete publication."""
    directory = Path(directory).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    if (directory / "manifest.json").exists():
        raise ValueError("Cannot overwrite sealed refinement evidence")
    with TemporaryDirectory(prefix=".publish-report-", dir=directory) as temp:
        stage = Path(temp) / "new"
        stage.mkdir()
        outputs, storage = _build_report_tables(stage, sheets, kind)
        names = set(outputs) | {CATALOG, "robustness_analysis.xlsx", "parameter_analysis.xlsx"}
        backups, published = [], []
        try:
            for name in sorted(names):
                target = safe_path(directory, name)
                if target.exists():
                    backup = Path(temp) / name
                    target.rename(backup)
                    backups.append((backup, target))
            for path in stage.iterdir():
                target = safe_path(directory, path.name)
                path.rename(target)
                published.append(target)
        except BaseException:
            for target in published:
                target.unlink(missing_ok=True)
            for backup, target in backups:
                backup.rename(target)
            raise
    return outputs, storage
