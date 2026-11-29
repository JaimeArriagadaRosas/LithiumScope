"""Read-only static portability screening of Git-tracked workspace files."""
from __future__ import annotations

import ast
from collections import Counter
import io
import os
from pathlib import Path
import re
import subprocess
import tokenize

MAX_BYTES = 16 * 1024 * 1024
TEXT_EXTENSIONS = {
    ".py", ".pyi", ".json", ".jsonl", ".yaml", ".yml", ".toml", ".ini", ".cfg",
    ".md", ".rst", ".txt", ".csv", ".tsv", ".log", ".xml", ".html", ".svg",
    ".css", ".js", ".ts", ".sh", ".bat", ".cmd", ".ps1", ".sql", ".cff",
}
TEXT_NAMES = {"Dockerfile", "Makefile", "MANIFEST.in", "LICENSE", ".gitignore",
              ".gitattributes", ".dockerignore", ".editorconfig"}
URL = re.compile(r"(?:https?|ftp|s3|gs|ssh)://[^\s\"'<>]+", re.I)
RULES = {
    "windows_absolute": re.compile(r"(?<![\w])(?:[A-Za-z]:[\\/]+)[^\s\"'<>]*"),
    "unc": re.compile(r"(?<![\\:/])\\{2,}[\w.-]+\\+[\w.$-]+"),
    "file_uri": re.compile(r"file:/+[^\s\"'<>]+", re.I),
    "posix_absolute": re.compile(r"(?<![\w:/\\])/(?![/*])[\w.~@+-]+(?:/[\w.~@+%-]+)*"),
    "forward_unc_or_url": re.compile(r"(?<![\w:/\\])//[\w.-]+/[\w.$-]+"),
}
LOCAL_ROOTS = {
    "home", "Users", "mnt", "media", "Volumes", "workspace", "workspaces",
    "tmp", "private", "root", "srv", "opt", "data", "models", "results",
    "logs", "config", "project", "projects",
}
SYSTEM_ROOTS = {"dev", "proc", "sys", "usr", "bin", "sbin", "etc", "var", "lib", "lib64"}


def _scope(name):
    first = name.split("/", 1)[0]
    if Path(name).name in {".gitignore", ".dockerignore", ".gitattributes"}:
        return "pattern_review"
    if first == "tests":
        return "test_review"
    if first == "docs":
        return "documentation"
    if first in {"results", "logs", "models", "data"}:
        return "historical_or_data"
    return "operational"


def _matches(value):
    # Mask ordinary remote URLs without changing offsets. file: is local.
    value = URL.sub(lambda m: " " * len(m.group()), value)
    covered = []
    for kind, rule in RULES.items():
        for match in rule.finditer(value):
            if any(match.start() < end and start < match.end() for start, end in covered):
                continue
            category = kind
            if kind == "posix_absolute":
                root = match.group().split("/")[1]
                if root in LOCAL_ROOTS or match.group().startswith("/var/tmp/"):
                    category = "posix_local"
                elif root in SYSTEM_ROOTS:
                    category = "system_path"
                else:
                    category = "posix_review"
            covered.append(match.span())
            yield category, value.count("\n", 0, match.start())


def _severity(kind, scope, context):
    if scope != "operational" or context in {"docstring", "comment", "fstring_fragment", "regex_pattern"}:
        return "warning"
    if kind in {"posix_review", "system_path", "forward_unc_or_url"}:
        # Absolute-looking URI endpoints, OS resources and network URLs
        # need semantic review; do not silently treat them as portable.
        return "warning"
    return "error"


def _python_strings(source):
    tree = ast.parse(source)
    docstrings = {
        id(node.body[0].value)
        for node in ast.walk(tree)
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
        and node.body and isinstance(node.body[0], ast.Expr)
        and isinstance(node.body[0].value, ast.Constant)
        and isinstance(node.body[0].value.value, str)
    }
    fragments = {id(value) for node in ast.walk(tree) if isinstance(node, ast.JoinedStr)
                 for value in node.values[1:] if isinstance(value, ast.Constant)}
    # Regex expressions describe patterns rather than operational path values.
    # Keep findings visible for review; do not suppress literal path findings.
    regex_patterns = {id(node.args[0]) for node in ast.walk(tree)
                      if isinstance(node, ast.Call) and node.args
                      and isinstance(node.func, ast.Attribute)
                      and isinstance(node.func.value, ast.Name)
                      and node.func.value.id == "re" and node.func.attr == "compile"
                      and isinstance(node.args[0], ast.Constant)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            context = ("docstring" if id(node) in docstrings else
                       "fstring_fragment" if id(node) in fragments else
                       "regex_pattern" if id(node) in regex_patterns else "literal")
            for kind, _ in _matches(node.value):
                # AST lines locate the literal, including decoded escape sequences.
                yield node.lineno, kind, context
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.COMMENT:
            for kind, offset in _matches(token.string):
                yield token.start[0] + offset, kind, "comment"


def scan_text(name, source):
    """Return file/line/category only; never reproduce a private matched path."""
    scope = _scope(name)
    if Path(name).suffix.lower() in {".py", ".pyi"}:
        hits = _python_strings(source)
    else:
        hits = ((number, kind, "comment" if line.lstrip().startswith("#") else "text")
                for number, line in enumerate(source.splitlines(), 1)
                for kind, _ in _matches(line))
    unique = {(line, kind, context) for line, kind, context in hits}
    return [{"path": name, "line": line, "kind": kind, "scope": scope,
             "context": context, "severity": _severity(kind, scope, context)}
            for line, kind, context in sorted(unique)]


def _tracked(root):
    result = subprocess.run(["git", "ls-files", "--cached", "-z"], cwd=root,
                            capture_output=True, check=True)
    return sorted({os.fsdecode(raw) for raw in result.stdout.split(b"\0") if raw})


def _read(root, name, limit):
    path = root / name
    if not path.is_relative_to(root) or ".." in Path(name).parts:
        return None, "unsafe_path"
    for item in (path, *path.parents):
        if item == root:
            break
        if item.is_symlink() or getattr(item.lstat(), "st_file_attributes", 0) & 0x400:
            return None, "linked_path"
    if not path.is_file():
        return None, "not_regular"
    if path.stat().st_size > limit:
        return None, "size_limit"
    with path.open("rb") as handle:
        raw = handle.read(limit + 1)
    if len(raw) > limit:
        return None, "size_limit"
    utf16 = raw.startswith((b"\xff\xfe", b"\xfe\xff"))
    if b"\0" in raw and not utf16:
        return None, "binary"
    try:
        return raw.decode("utf-16" if utf16 else "utf-8-sig"), "text"
    except UnicodeError:
        if path.suffix.lower() in TEXT_EXTENSIONS or path.name in TEXT_NAMES:
            return None, "decode_error"
        return None, "opaque"


def audit_repository(root, *, limit=MAX_BYTES):
    """Screen tracked working-tree content, not untracked data or binary internals."""
    root = Path(root).resolve()
    findings, coverage, incomplete = [], [], []
    for name in _tracked(root):
        path = Path(name)
        expected_text = path.suffix.lower() in TEXT_EXTENSIONS or path.name in TEXT_NAMES
        scope = _scope(name)
        try:
            source, status = _read(root, name, limit)
            if source is not None:
                try:
                    findings.extend(scan_text(name, source))
                except (SyntaxError, tokenize.TokenError, ValueError, RecursionError):
                    # Report a failed AST scan; still screen the source heuristically.
                    status = "syntax_error"
                    findings.extend({**row, "path": name} for row in scan_text(name + ".txt", source))
        except OSError:
            status = "unreadable"
        coverage.append({"path": name, "state": status})
        if status != "text" and (expected_text or status not in {"binary", "opaque", "size_limit"}):
            incomplete.append({"path": name, "state": status, "scope": scope,
                               "severity": "error" if scope == "operational" else "warning"})
    counts = Counter(row["severity"] for row in findings + incomplete)
    return {"schema_version": 1, "scope": "git_tracked_worktree_static_screen",
            "state": "ERROR" if counts["error"] else "REVIEW" if counts["warning"] else "OK",
            "tracked_files": len(coverage),
            "text_files": sum(row["state"] == "text" for row in coverage),
            "coverage": dict(Counter(row["state"] for row in coverage)),
            "errors": counts["error"], "warnings": counts["warning"],
            "findings": findings, "incomplete": incomplete,
            "skipped": [row for row in coverage if row["state"] != "text"]}
