"""Verify canonical ownership without retired compatibility modules."""
from importlib import import_module
from importlib.util import find_spec
from pathlib import Path

import pytest


@pytest.mark.parametrize(("old", "new"), [
    ("core.config", "core.configuration.loading"),
    ("core.config_schema", "core.configuration.schema"),
    ("core.checkpoints", "core.execution.checkpoints"),
    ("core.run_context", "core.execution.context"),
    ("core.run_resume", "core.execution.resume"),
    ("core.experiment_tracker", "core.execution.tracker"),
    ("core.code_size_audit", "tools.inspection.code_size"),
    ("core.logger", "core.logging.session"),
    ("core.log_retention", "core.logging.retention"),
    ("core.training_logs", "core.logging.training"),
    ("core.resources", "resources.manager"),
    ("core.device", "resources.detection.device"),
    ("core.pipeline_audit", "core.scientific.data.pipeline_audit"),
    ("core.scientific_checks", "core.scientific.evaluation.scientific_checks"),
    ("core.scientific.checkpoint_identity", "core.reproducibility.checkpoint_identity"),
])
def test_canonical_module_ownership(old, new):
    assert find_spec(f"lithiumscope.{old}") is None
    assert import_module(f"lithiumscope.{new}") is not None


def test_packaged_config_resolution_uses_package_root():
    from lithiumscope.core.configuration import loading
    assert Path(loading.__file__).resolve().parents[2].name == "lithiumscope"


def test_scientific_fingerprint_includes_canonical_checkpoints_and_configuration():
    from lithiumscope.core.execution.resume import _scientific_code_files
    names = {p.as_posix() for p in _scientific_code_files("model_1")}
    for suffix in ("core/execution/checkpoints.py", "core/configuration/loading.py",
                   "core/configuration/schema.py"):
        assert any(p.endswith(suffix) for p in names), suffix


def test_core_direct_entries_and_canonical_scientific_layout():
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    core = root / "src/lithiumscope/core"
    assert {p.name for p in core.glob("*.py")} == {"__init__.py", "exceptions.py", "paths.py", "states.py"}
    assert {p.name for p in core.iterdir() if (p / "__init__.py").is_file()} == {
        "configuration", "execution", "logging", "presentation", "reproducibility", "scientific"}
    assert {p.name for p in (core / "scientific").iterdir() if (p / "__init__.py").is_file()} == {
        "data", "evaluation", "optimization", "integration"}
    for directory in (core, *core.rglob("*")):
        if directory.is_dir() and "__pycache__" not in directory.parts:
            assert len([p for p in directory.iterdir() if p.name != "__pycache__"]) <= 20, directory


@pytest.mark.parametrize("group", ["model_1", "model_2"])
def test_scientific_fingerprint_references_current_implementations(group):
    from lithiumscope.core.execution.resume import _scientific_code_files
    paths = _scientific_code_files(group)
    names = {p.as_posix() for p in paths}
    assert all(p.is_file() for p in paths)
    assert all(any(p.endswith(name) for p in names) for name in (
        "core/reproducibility/hashing.py", "core/reproducibility/fingerprint.py",
        "core/reproducibility/seeding.py", "core/reproducibility/checkpoint_identity.py",
        "core/scientific/data/pipeline_audit.py", "core/scientific/evaluation/scientific_checks.py",
        "core/scientific/optimization/optuna_contract.py", "resources/detection/device.py",
        "resources/manager.py"))
    assert not any("/core/presentation/" in p or "/core/logging/" in p for p in names)
