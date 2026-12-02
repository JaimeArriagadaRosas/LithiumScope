"""Classify string use before screening for fixed local paths."""
from __future__ import annotations

import ast
import io
from pathlib import Path
import re
import tokenize

REGEX_FUNCTIONS = {"compile", "search", "match", "fullmatch", "findall", "finditer", "split", "sub", "subn"}
STRING_PATTERNS = {"startswith", "endswith", "split", "rsplit", "replace", "partition", "rpartition", "removeprefix", "removesuffix"}
DIRECT_PATH_CALLS = {"Path", "PurePath", "WindowsPath", "PosixPath", "open", "read_csv", "read_parquet", "load", "read_excel"}
MARKUP_TAG = re.compile(r"</?[A-Za-z][A-Za-z0-9:-]*\s*/?>")
GLOB_ROOT = re.compile(r"^(?:[A-Za-z0-9_.-]*\*|\.\.?[/\\])")
PLACEHOLDER = "DYNAMIC_COMPONENT"


def _shape(node):
    # Preserve the actual literal prefix of the full formatted string.
    if isinstance(node, ast.JoinedStr):
        return "".join(v.value if isinstance(v, ast.Constant) else PLACEHOLDER for v in node.values)
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def _is_docstring(node, parents):
    expr = parents.get(node)
    owner = parents.get(expr)
    return (isinstance(expr, ast.Expr)
            and isinstance(owner, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
            and owner.body[0] is expr)


def _pattern_use(node, parents):
    owner = parents.get(node)
    argument = owner if isinstance(owner, (ast.Tuple, ast.List)) else node
    call = parents.get(argument)
    if not isinstance(call, ast.Call) or not isinstance(call.func, ast.Attribute):
        return None
    name = call.func.attr
    if isinstance(call.func.value, ast.Name) and call.func.value.id == "re":
        if name in REGEX_FUNCTIONS and call.args and argument is call.args[0]:
            return "regex_pattern"
    if name in STRING_PATTERNS and call.args and argument is call.args[0]:
        return "string_pattern"
    if name in {"glob", "rglob"} and call.args and argument is call.args[0]:
        return "glob_pattern"
    return None


def _context(node, value, parents):
    owner = parents.get(node)
    if _is_docstring(node, parents):
        return "docstring"
    pattern = _pattern_use(node, parents)
    if pattern:
        return pattern
    if isinstance(owner, ast.BinOp) and isinstance(owner.op, ast.Add) and owner.right is node:
        if (value.startswith("/") and not value.startswith("//")
                and not isinstance(owner.left, ast.Constant)):
            # The left operand is supplied by the caller or workspace.
            return "relative_suffix"
    if isinstance(owner, ast.Compare) and any(isinstance(op, (ast.In, ast.NotIn)) for op in owner.ops):
        if owner.left is node:
            return "string_pattern"
    if isinstance(owner, ast.Call):
        func = owner.func
        name = func.id if isinstance(func, ast.Name) else func.attr if isinstance(func, ast.Attribute) else ""
        if name in DIRECT_PATH_CALLS and owner.args and node is owner.args[0]:
            return "direct_path_io"
    if isinstance(node, ast.JoinedStr):
        return "formatted_string"
    return "literal"


def python_strings(source):
    tree = ast.parse(source)
    parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(parents.get(node), ast.JoinedStr):
            continue
        value = _shape(node)
        if value is None:
            continue
        context = _context(node, value, parents)
        if context not in {"regex_pattern", "string_pattern"}:
            value = MARKUP_TAG.sub(lambda m: " " * len(m.group()), value)
        yield node.lineno, value, context
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        if token.type == tokenize.COMMENT:
            yield token.start[0], token.string, "comment"


def text_context(name, line):
    if line.lstrip().startswith("#"):
        return "comment"
    if Path(name).suffix.lower() in {".yml", ".yaml"} and GLOB_ROOT.match(line.strip()):
        return "glob_pattern"
    return "text"
