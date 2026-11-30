from __future__ import annotations

from pathlib import Path
import shutil
from typing import Any

import yaml

from lithiumscope.core.configuration.schema import ConfigurationSchemaError, validate_config
from lithiumscope.core.configuration.layout import CONFIG_GROUPS, CONFIG_SECTIONS, DEFAULT_CONFIG_FILES
from lithiumscope.core.paths import CONFIG_DIR


def _ensure_packaged_config_defaults() -> None:
    """Copy bundled defaults only when missing, without overwriting user config.

    Editable/source checkouts continue to read the repository config/ directory;
    installed wheels use the embedded defaults in a writable user workspace.
    """
    packaged = Path(__file__).resolve().parents[2] / "_defaults"
    if not packaged.is_dir():
        return
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    # Do not replace a customized monolithic installed config with new defaults.
    if (CONFIG_DIR / "prediction.yaml").is_file() and not (CONFIG_DIR / "demonstration.yaml").is_file():
        old_prediction = read_config(CONFIG_DIR / "prediction.yaml")
        if "demonstration" in old_prediction:
            raise ConfigurationSchemaError("Old prediction.yaml needs explicit demonstration migration; defaults not copied")
    for name in ("model_1", "model_2", "model_1_fine_tuning"):
        if (CONFIG_DIR / f"{name}.yaml").exists() and not all(
                (CONFIG_DIR / relative).is_file() for relative in CONFIG_GROUPS[name]):
            raise ConfigurationSchemaError(
                f"Old workspace config {name}.yaml needs an explicit migration; defaults not copied")
    for relative in DEFAULT_CONFIG_FILES:
        source, target = packaged / relative, CONFIG_DIR / relative
        if source.is_file() and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)


class UniqueKeyLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep=deep)
        if len(result) != len(node.value):
            raise ConfigurationSchemaError("Duplicate YAML configuration key")
        return result


def read_config(path: Path, *, sections=None) -> dict[str, Any]:
    """Read without provisioning defaults; report malformed or duplicate keys."""
    with path.open("r", encoding="utf-8") as handle:
        try:
            payload = yaml.load(handle, Loader=UniqueKeyLoader)
        except yaml.YAMLError as exc:
            raise ConfigurationSchemaError(f"Invalid YAML: {path.name}") from exc
    payload = validate_config(path.stem, payload)
    if sections is not None:
        expected = {"schema_version", *sections}
        if set(payload) != expected or any(not isinstance(payload[k], dict) for k in sections):
            raise ConfigurationSchemaError(f"Invalid or misplaced sections: {path}")
    return payload


def read_group(name: str, root: Path) -> dict[str, Any]:
    """Read the canonical files and combine disjoint sections without overrides."""
    result = {"schema_version": 1}
    for relative in CONFIG_GROUPS[name]:
        payload = read_config(root / relative, sections=CONFIG_SECTIONS[relative])
        for key, value in payload.items():
            if key != "schema_version":
                if key in result:
                    raise ConfigurationSchemaError(f"Repeated configuration section: {key}")
                result[key] = value
    return validate_config(name, result)


def load_config(name: str) -> dict[str, Any]:
    path = Path(name)
    if (not path.is_absolute() and len(path.parts) == 1 and path.stem in CONFIG_GROUPS
            and path.suffix in {"", ".yaml"}):
        group = path.stem
        if not all((CONFIG_DIR / relative).is_file() for relative in CONFIG_GROUPS[group]):
            _ensure_packaged_config_defaults()
        return read_group(group, CONFIG_DIR)
    if not path.suffix:
        path = path.with_suffix(".yaml")
    if not path.is_absolute():
        relative = path.as_posix()
        path = CONFIG_DIR / path
    else:
        relative = None
    if not path.exists():
        _ensure_packaged_config_defaults()
    if not path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    return read_config(path, sections=CONFIG_SECTIONS.get(relative))
