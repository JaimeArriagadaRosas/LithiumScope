import pytest
from types import SimpleNamespace

import lithiumscope.runtime.dependencies as dependencies


@pytest.fixture(autouse=True)
def isolate_dependency_install_policy(monkeypatch):
    # Runner forbids real installations. Unit probes below mock subprocess.run.
    monkeypatch.delenv("LITHIUMSCOPE_DISABLE_AUTO_INSTALL", raising=False)


def _fake_find_spec_factory(
    missing: set[str],
):
    def find_spec(name: str):
        return None if name in missing else object()
    return find_spec


def test_dependency_repair_installs_only_base_for_core_gap(
    monkeypatch,
    tmp_path,
):
    missing = {"reportlab"}
    monkeypatch.setattr(
        dependencies,
        "PROJECT_ROOT",
        tmp_path,
    )
    monkeypatch.setattr(
        dependencies,
        "_virtualenv_active",
        lambda: True,
    )
    monkeypatch.setattr(
        dependencies.importlib.util,
        "find_spec",
        _fake_find_spec_factory(missing),
    )

    commands = []

    def run(command, **kwargs):
        commands.append(command)
        missing.clear()
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(
        dependencies.subprocess,
        "run",
        run,
    )
    monkeypatch.setattr(
        dependencies,
        "_LAST_REPAIR_RESULT",
        None,
    )

    result = dependencies.ensure_runtime_dependencies(
        verbose=False
    )

    assert result.success is True
    assert result.extras == ()
    assert commands
    assert commands[0][-1] == "."
    assert commands[0][-2] == "-e"


def test_dependency_repair_adds_only_missing_extras(
    monkeypatch,
    tmp_path,
):
    missing = {
        "xgboost",
        "rasterio",
    }
    monkeypatch.setattr(
        dependencies,
        "PROJECT_ROOT",
        tmp_path,
    )
    monkeypatch.setattr(
        dependencies,
        "_virtualenv_active",
        lambda: True,
    )
    monkeypatch.setattr(
        dependencies.importlib.util,
        "find_spec",
        _fake_find_spec_factory(missing),
    )

    commands = []

    def run(command, **kwargs):
        commands.append(command)
        missing.clear()
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(
        dependencies.subprocess,
        "run",
        run,
    )
    monkeypatch.setattr(
        dependencies,
        "_LAST_REPAIR_RESULT",
        None,
    )

    result = dependencies.ensure_runtime_dependencies(
        verbose=False
    )

    assert result.success is True
    assert result.extras == (
        "ml",
        "imagery",
    )
    assert commands[0][-1] == ".[ml,imagery]"


def test_dependency_repair_does_not_modify_global_python(
    monkeypatch,
):
    missing = {"reportlab"}
    monkeypatch.setattr(
        dependencies.importlib.util,
        "find_spec",
        _fake_find_spec_factory(missing),
    )
    monkeypatch.setattr(
        dependencies,
        "_virtualenv_active",
        lambda: False,
    )
    monkeypatch.setattr(
        dependencies,
        "_LAST_REPAIR_RESULT",
        None,
    )

    result = dependencies.ensure_runtime_dependencies(
        verbose=False
    )

    assert result.attempted is False
    assert result.success is False
    assert result.skipped_reason == (
        "virtualenv_not_active"
    )



def test_dependency_repair_captures_installer_output(
    monkeypatch,
    tmp_path,
):
    missing = {"reportlab"}
    monkeypatch.setattr(
        dependencies,
        "PROJECT_ROOT",
        tmp_path,
    )
    monkeypatch.setattr(
        dependencies,
        "_virtualenv_active",
        lambda: True,
    )
    monkeypatch.setattr(
        dependencies.importlib.util,
        "find_spec",
        _fake_find_spec_factory(missing),
    )

    def run(command, **kwargs):
        assert kwargs["stdout"] is dependencies.subprocess.PIPE
        assert kwargs["stderr"] is dependencies.subprocess.STDOUT
        assert kwargs["text"] is True
        missing.clear()
        return SimpleNamespace(
            returncode=0,
            stdout="pip detail hidden from normal output",
        )

    monkeypatch.setattr(
        dependencies.subprocess,
        "run",
        run,
    )
    monkeypatch.setattr(
        dependencies,
        "_LAST_REPAIR_RESULT",
        None,
    )

    result = dependencies.ensure_runtime_dependencies(
        verbose=False
    )

    assert result.success is True
    assert (
        result.installer_output_tail[-1]
        == "pip detail hidden from normal output"
    )

def test_core_bootstrap_does_not_install_optional_packages(monkeypatch):
    monkeypatch.setattr(dependencies.importlib.util, "find_spec",
                        _fake_find_spec_factory({"torch", "pytorch_tabnet", "pystac_client"}))
    monkeypatch.setattr(dependencies.subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(AssertionError("No installation expected")))
    result = dependencies.ensure_runtime_dependencies(verbose=False, include_optional=False)
    assert result.success and not result.attempted


def test_training_environment_is_model_specific(monkeypatch):
    from lithiumscope.runtime import preboot
    monkeypatch.setattr(dependencies.importlib.util, "find_spec",
                        _fake_find_spec_factory({"torch", "pytorch_tabnet"}))
    assert preboot.missing_training_dependencies("model_2") == []
    assert set(preboot.missing_training_dependencies("model_1")) == {"PyTorch", "PyTorch TabNet"}


def test_preboot_preserves_placeholders(tmp_path, monkeypatch):
    from lithiumscope.runtime import preboot
    p = tmp_path / ".gitkeep"
    p.touch()
    from lithiumscope.runtime import preboot_checks
    monkeypatch.setattr(preboot_checks, "DATA_DIR", tmp_path)
    assert preboot.cleanup_gitkeep_placeholders() == 0
    assert p.exists()


def test_dependency_inventory_matches_declared_requirements():
    from pathlib import Path
    import re
    import tomllib

    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    project = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))["project"]

    def names(requirements):
        return {re.match(r"^[A-Za-z0-9_.-]+", value).group().lower() for value in requirements}

    def mapped(mapping):
        aliases = {"pytorch": "torch", "pytorch tabnet": "pytorch-tabnet"}
        return {aliases.get(name.lower(), name.lower()) for name in mapping}

    extras = project["optional-dependencies"]
    assert mapped(dependencies.CORE_DEPENDENCIES) == names(project["dependencies"])
    assert mapped(dependencies.ML_DEPENDENCIES) == names(extras["ml"])
    assert mapped(dependencies.IMAGERY_DEPENDENCIES) == names(extras["imagery"])
    assert mapped(dependencies.DEV_DEPENDENCIES) == (
        names(extras["dev"]) - names(extras["ml"]) - names(extras["imagery"]))
