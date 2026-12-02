"""Run the same portability check in local validation and CI."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess

from lithiumscope.tools.inspection.portability import audit_repository


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    try:
        report = audit_repository(args.root)
    except (OSError, subprocess.CalledProcessError):
        report = {"schema_version": 2, "state": "ERROR", "reason": "inventory_unavailable",
                  "errors": 1, "warnings": 0, "informational": 0, "findings": [], "incomplete": []}
    print("PORTABILITY | Git-tracked text")
    print(f"State: {report['state']} | Errors: {report['errors']} | Warnings: {report['warnings']}")
    print(f"Tracked: {report.get('tracked_files', 'unknown')} | Text: {report.get('text_files', 'unknown')}")
    print("Informational: {} (provenance and recognized patterns)".format(report.get("informational", 0)))
    rows = report["findings"] + report["incomplete"]
    for severity, limit in (("error", 30), ("warning", 10)):
        selected = [row for row in rows if row["severity"] == severity]
        for row in selected[:limit]:
            print(f"{severity.upper()} {row['path']}:{row.get('line', '-')} | {row.get('kind', row.get('state'))}")
        if len(selected) > limit:
            print(f"... {len(selected) - limit} additional {severity} findings in the report")
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")
        print("Structured report saved.")
    return int(report["state"] == "ERROR")


if __name__ == "__main__":
    raise SystemExit(main())
