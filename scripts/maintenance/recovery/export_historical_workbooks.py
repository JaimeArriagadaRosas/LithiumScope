"""Build an independent XLSX view of an existing result directory, without fits."""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
from uuid import uuid4
import shutil

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src"))

from lithiumscope.core.reproducibility.hashing import file_sha256  # noqa: E402
from lithiumscope.results.atomic_exports import write_json  # noqa: E402
from lithiumscope.results.excel_exporter import export_csv_workbook  # noqa: E402
from lithiumscope.results.packaging.review.inventory import reparse  # noqa: E402


def export_history(source, destination):
    original = Path(source)
    if reparse(original):
        raise ValueError("Linked source directory")
    source = original.resolve(strict=True)
    destination = Path(destination).resolve()
    if not source.is_dir() or destination.is_relative_to(source) or destination.exists():
        raise ValueError("Choose an existing source and new destination outside it")
    paths = []
    for path in sorted(source.rglob("*")):
        if reparse(path):
            raise ValueError(f"Linked historical artifact: {path}")
        if path.is_file() and path.suffix.lower() == ".csv":
            paths.append(path)
    if not paths:
        raise ValueError("No historical CSV tables found")
    def snapshot():
        return {p.relative_to(source).as_posix(): file_sha256(p) for p in paths}
    before = snapshot()
    destination.parent.mkdir(parents=True, exist_ok=True)
    stage = destination.parent / f".excel_{uuid4().hex}"
    stage.mkdir()
    try:
        output = export_csv_workbook(stage / "historical_results.xlsx", paths)
        if before != snapshot():
            raise ValueError("Source changed during export; no workbook published")
        write_json(stage / "manifest.json", {
            "scope": "derived_human_readable_view",
            "source_directory": source.name, "source_tables": before,
            "outputs": {output.name: file_sha256(output)},
            "fits": 0, "originals_modified": False,
        })
        if destination.exists():
            raise FileExistsError(destination)
        stage.rename(destination)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return destination / "historical_results.xlsx"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(export_history(args.source, args.output))


if __name__ == "__main__":
    main()
