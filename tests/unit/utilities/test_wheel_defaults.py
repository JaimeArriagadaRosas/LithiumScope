from __future__ import annotations

from pathlib import Path

from lithiumscope.core.configuration import loading as config
from lithiumscope.core import paths


def test_explicit_home_override_keeps_installed_data_outside_site_packages(monkeypatch, tmp_path: Path) -> None:
    home = tmp_path / "lithiumscope-user"
    monkeypatch.setenv("LITHIUMSCOPE_HOME", str(home))
    assert paths._project_root() == home.resolve()


def test_packaged_defaults_copy_only_missing_files(monkeypatch, tmp_path: Path) -> None:
    package = tmp_path / "site-packages" / "lithiumscope"
    defaults = package / "_defaults"
    defaults.mkdir(parents=True)
    (defaults / "app.yaml").write_text("schema_version: 1\napp: {}\npaths: {}\nreproducibility: {}\n", encoding="utf-8")
    (defaults / "model_2_frozen_spatial_folds_706.json").write_text('{"status":"new"}\n', encoding="utf-8")

    monkeypatch.setattr(config, "__file__", str(package / "core" / "configuration" / "loading.py"))
    local = tmp_path / "user-config"
    monkeypatch.setattr(config, "CONFIG_DIR", local)

    config._ensure_packaged_config_defaults()
    assert (local / "model_2_frozen_spatial_folds_706.json").read_text(encoding="utf-8") == '{"status":"new"}\n'
    assert config.load_config("app")["schema_version"] == 1

    (local / "app.yaml").write_text("schema_version: 1\napp: {custom: true}\npaths: {}\nreproducibility: {}\n", encoding="utf-8")
    config._ensure_packaged_config_defaults()
    assert config.load_config("app")["app"]["custom"] is True


def test_build_defaults_are_explicit_and_required(monkeypatch, tmp_path):
    import runpy

    import pytest
    import setuptools

    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    monkeypatch.setattr(setuptools, "setup", lambda **_: None)
    module = runpy.run_path(str(root / "setup.py"))
    expected = set(module["DEFAULT_CONFIG_FILES"])
    manifest = {line.removeprefix("include config/") for line in
                (root / "MANIFEST.in").read_text(encoding="utf-8").splitlines()
                if line.startswith("include config/")}
    assert manifest == expected
    assert set(p.relative_to(root / "config").as_posix() for p in module["default_sources"](root / "config")) == expected
    for name in expected:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text("fixture", encoding="utf-8")
    (tmp_path / "private_override.yaml").write_text("not packaged", encoding="utf-8")
    assert set(p.relative_to(tmp_path).as_posix() for p in module["default_sources"](tmp_path)) == expected
    (tmp_path / "app.yaml").unlink()
    with pytest.raises(FileNotFoundError, match="app.yaml"):
        module["default_sources"](tmp_path)
