"""Release-only presentation of sealed preparation summaries."""
import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.organization.eda_tables import _read_source, _write_book, restore_csv
from lithiumscope.results.packaging.cache_policy import safe_path

CATALOG = "preparation_review_catalog.json"
BOOK = "preparation_review.xlsx"
SUMMARIES = frozenset({"acquisition_review.csv", "historical_recovery.csv",
                       "ndre_stability_review.csv", "fold_site_treatment_summary.csv",
                       "outer_spatial_summary.csv"})


def preparation_views(root, sources, required):
    """Return replaced logical paths and generated archive members; no source writes."""
    groups = {}
    for relative, member in sorted(sources.items()):
        p = Path(relative)
        if (len(p.parts) == 6 and p.parts[:4] == ("results", "model_2", "data_preparation", "targeted")
                and p.parent.name.startswith("preparation_") and p.name in SUMMARIES
                and relative not in required):
            groups.setdefault(p.parent.as_posix(), []).append((relative, member))
    removed, generated = set(), []
    for directory, candidates in groups.items():
        manifest_path = directory + "/manifest.json"
        if manifest_path not in sources:
            continue
        manifest = json.loads(safe_path(root, manifest_path).read_bytes())
        tables, selected = [], []
        for relative, member in candidates:
            path = safe_path(root, relative)
            try:
                item = _read_source(path)
            except (UnicodeError, ValueError, csv.Error):
                continue
            if item is None:
                continue
            rows, record = item
            if record["sha256"] != manifest["artifacts"].get(path.name):
                raise ValueError("Preparation summary differs from sealed manifest")
            tables.append((path.name, rows, record))
            selected.append(relative)
        if len(tables) < 3:
            continue
        with TemporaryDirectory(prefix="release-preparation-") as temp:
            book = Path(temp) / BOOK
            try:
                _write_book(book, tables)
            except ValueError:
                _write_book(book, tables, numeric=False)
            catalog = {"schema_version": 1, "scope": "release_preparation_review",
                       "workbook_sha256": file_sha256(book),
                       "tables": {name: record for name, _, record in tables}}
            target = Path(sources[manifest_path]).parent.as_posix()
            for name, data in ((BOOK, book.read_bytes()),
                               (CATALOG, json.dumps(catalog, indent=2).encode("utf-8"))):
                relative = directory + "/" + name
                if relative in sources or safe_path(root, relative).exists():
                    raise ValueError("Conflicting preparation release view")
                generated.append((relative, target + "/" + name, data))
        removed.update(selected)
    return removed, generated


def restore_preparation_review(directory):
    """Recover original CSV bytes, checked against the original preparation inventory."""
    directory = Path(directory).resolve()
    value = json.loads(safe_path(directory, CATALOG).read_bytes())
    if value.get("schema_version") != 1 or value.get("scope") != "release_preparation_review":
        raise ValueError("Invalid preparation review catalog")
    manifest = json.loads(safe_path(directory, "manifest.json").read_bytes())
    book = safe_path(directory, BOOK)
    if file_sha256(book) != value["workbook_sha256"]:
        raise ValueError("Preparation review workbook changed")
    originals = {}
    for name, record in value["tables"].items():
        if name not in SUMMARIES or safe_path(directory, name).exists():
            raise ValueError("Unexpected preparation review source")
        if manifest["artifacts"].get(name) != record["sha256"]:
            raise ValueError("Preparation review source differs from original manifest")
        originals[name] = restore_csv(book, record)
    if len(originals) < 3:
        raise ValueError("Incomplete preparation review")
    return originals
