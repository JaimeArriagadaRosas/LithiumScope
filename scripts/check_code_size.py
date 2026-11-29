"""Enforce the strict 300-line contract for repository-owned code."""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXTENSIONS = {".py", ".ts", ".tsx", ".js", ".jsx", ".ps1", ".bat", ".cmd", ".sql", ".mjs", ".cjs", ".css", ".scss", ".html", ".sh"}
def code_size_audit(
    root: Path,
) -> tuple[list[dict], list[str]]:
    """Audit the Git index: exactly the files that would be included in CI.

    Do not fail because of unrelated untracked work in the local workspace.
    New code is checked as soon as it is staged, and always in clean CI.
    """
    result = subprocess.run(
        ["git", "ls-files", "--cached"], cwd=root,
        capture_output=True, text=True, check=True,
    )
    inventory = []
    violations = []
    for relative in result.stdout.splitlines():
        if not (relative in {"main.py", "setup.py"} or relative.startswith(("src/", "tests/", "scripts/"))):
            continue
        path = root / relative
        if path.suffix.lower() not in EXTENSIONS or not path.is_file():
            continue
        try:
            length = len(path.read_text(encoding="utf-8").splitlines())
        except UnicodeDecodeError:
            continue
        inventory.append({"path": relative, "lines": length})
        if length > 300:
            violations.append(f"{relative}: {length} > 300")
    return sorted(inventory, key=lambda row: row["lines"], reverse=True), violations


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    inventory, errors = code_size_audit(args.root)
    over = [item for item in inventory if item["lines"] > 300]
    print(f"Code files: {len(inventory)}; above 300: {len(over)}")
    for item in over:
        print(f"{item['lines']:4d}  {item['path']}")
    if errors:
        for error in errors:
            print("FAIL", error)
        if args.check:
            raise SystemExit(1)
    elif args.check:
        print("PASS: all audited code files have at most 300 lines")


if __name__ == "__main__":
    main()
