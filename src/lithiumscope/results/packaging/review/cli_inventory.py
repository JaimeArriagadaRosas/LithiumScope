"""Temporary relocation evidence: static CLI references, never import application code."""
from __future__ import annotations

import ast
from importlib.util import resolve_name
from pathlib import Path, PurePosixPath
import re

from lithiumscope.core.reproducibility.hashing import file_sha256
from lithiumscope.results.packaging.review.inventory import reparse

_PREFIX = "lithiumscope.cli"
_ROOT = "src/lithiumscope/cli/"
_SUFFIXES = {".py", ".md", ".toml", ".json", ".yaml", ".yml", ".cfg", ".ini", ".cmd", ".bat", ".ps1", ".sh", ".rst"}
_LIMIT = 8 * 1024 * 1024


def _references(text, relative, names):
    hits = set()

    def record(line, qualified, kind):
        if qualified.startswith(_PREFIX + "."):
            relative_name = qualified[len(_PREFIX) + 1:]
            for name in names:
                if relative_name == name or relative_name.startswith(name + "."):
                    hits.add((line, name, kind))

    if relative.endswith(".py"):
        parsed = ast.parse(text)
        parts = PurePosixPath(relative).with_suffix("").parts
        package = ".".join(parts[1:-1]) if parts[0] == "src" else ""
        for node in ast.walk(parsed):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    record(node.lineno, alias.name, "import")
            elif isinstance(node, ast.ImportFrom):
                base = node.module or ""
                if node.level:
                    if not package:
                        continue
                    try:
                        base = resolve_name("." * node.level + base, package)
                    except ImportError:
                        continue
                record(node.lineno, base, "import_from")
                if base == _PREFIX or base.startswith(_PREFIX + "."):
                    for alias in node.names:
                        record(node.lineno, base + "." + alias.name, "import_from")
                        if alias.name == "*":
                            hits.add((node.lineno, "*", "wildcard_review"))
    pattern = re.compile(r"(?:lithiumscope\.cli\.|(?:src/)?lithiumscope/cli/|(?<![\w.])cli\.)([A-Za-z_]\w*(?:[./][A-Za-z_]\w*)*)")
    for number, line in enumerate(text.splitlines(), 1):
        for match in pattern.finditer(line):
            record(number, _PREFIX + "." + match.group(1).replace("/", "."), "literal_or_qualified_review")
    return sorted(hits)


def diagnose_cli_references(root, rows):
    root = Path(root).resolve()
    names = {".".join(PurePosixPath(row["path"][len(_ROOT):]).with_suffix("").parts)
             for row in rows if row["path"].startswith(_ROOT) and row["path"].endswith(".py")
             and PurePosixPath(row["path"]).stem != "__init__"}
    candidates = [row for row in rows if row["path"].startswith(("src/", "scripts/", "tests/", "docs/", "config/", ".github/"))
                  and PurePosixPath(row["path"]).suffix.lower() in _SUFFIXES]
    for name in ("main.py", "pyproject.toml", "README.md"):
        path = root / name
        try:
            if not reparse(path) and path.is_file() and path.stat().st_size <= _LIMIT:
                candidates.append({"path": name, "sha256": file_sha256(path), "hash_state": "verified",
                                   "size_bytes": path.stat().st_size})
        except OSError:
            continue
    findings, issues = [], []
    screened = 0
    for row in candidates:
        name = row["path"]
        path = root / name
        try:
            if (row["hash_state"] != "verified" or row["size_bytes"] > _LIMIT
                    or reparse(path) or not path.resolve().is_relative_to(root)
                    or file_sha256(path) != row["sha256"]):
                raise ValueError("unverified")
            content = path.read_text(encoding="utf-8-sig")
            hits = _references(content, name, names)
            if file_sha256(path) != row["sha256"]:
                raise ValueError("changed")
            screened += 1
        except (OSError, ValueError, SyntaxError, UnicodeError):
            issues.append({"path": name, "reason": "unverified_or_unparseable"})
            continue
        findings.extend({"path": name, "line": line, "module": module, "kind": kind}
                        for line, module, kind in hits)
    return {"schema_version": 1, "scope": "static_checkout_reference_inventory",
            "modules": sorted(names), "screened_files": screened, "findings": findings,
            "issues": issues, "relocation_authorized": False,
            "limitations": "Dynamic imports and aliases can require further manual review; not an exhaustive call graph."}
