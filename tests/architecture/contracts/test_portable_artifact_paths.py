"""A checkout's location must not become a persisted dependency."""
from pathlib import Path

import pytest

from lithiumscope.core.paths import project_relative_path, resolve_artifact_path


def test_artifact_references_survive_relocation(tmp_path):
    first = tmp_path / "first clone"
    second = tmp_path / "second clone"
    first.mkdir()
    second.mkdir()
    relative = "results/model_1/runs/run.json"
    assert project_relative_path(first / relative, first) == relative
    assert resolve_artifact_path(relative, second) == second / relative


@pytest.mark.parametrize("reference", ["../private.txt", "D:/Private/a", "C:\\Private\\a", "/home/person/file"])
def test_resolver_rejects_nonportable_references(tmp_path, reference):
    with pytest.raises(ValueError):
        resolve_artifact_path(reference, tmp_path)


def test_source_rejects_external_paths(tmp_path):
    root = tmp_path / "clone"
    root.mkdir()
    with pytest.raises(ValueError):
        project_relative_path(tmp_path / "external.csv", root)


def test_operational_sources_do_not_embed_private_machine_roots():
    import ast
    import re
    root = Path(__file__).resolve().parents[3]
    # Test fixtures and documentation may intentionally contain examples.
    rule = re.compile(r"(?i)^[A-Z]:[\\/]+(?:Users|Documentos|Downloads|Documents|Descargas)(?:[\\/]|$)|^/home/[^/]+/")
    violations = []
    for file in (root / "src/lithiumscope").rglob("*.py"):
        tree = ast.parse(file.read_text(encoding="utf-8-sig"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, str) and rule.search(node.value):
                violations.append((file.relative_to(root).as_posix(), node.lineno))
    assert not violations, violations
