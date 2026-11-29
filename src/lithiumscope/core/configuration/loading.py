from __future__ import annotations

from pathlib import Path
import shutil
from typing import Any

import yaml

from lithiumscope.core.configuration.schema import ConfigurationSchemaError, validate_config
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
    for source in sorted(packaged.iterdir()):
        if source.is_file() and source.suffix.lower() in {".yaml", ".json"}:
            target = CONFIG_DIR / source.name
            if not target.exists():
                shutil.copyfile(source, target)


class UniqueKeyLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep=deep)
        if len(result) != len(node.value):
            raise ConfigurationSchemaError("Duplicate YAML configuration key")
        return result


def read_config(path: Path) -> dict[str, Any]:
    """Read without provisioning defaults; report malformed or duplicate keys."""
    with path.open("r", encoding="utf-8") as handle:
        try:
            payload = yaml.load(handle, Loader=UniqueKeyLoader)
        except yaml.YAMLError as exc:
            raise ConfigurationSchemaError(f"Invalid YAML: {path.name}") from exc
    return validate_config(path.stem, payload)


def load_config(name: str) -> dict[str, Any]:
    path = Path(name)
    if not path.suffix:
        path = CONFIG_DIR / f"{name}.yaml"
    elif not path.is_absolute():
        path = CONFIG_DIR / path
    if not path.exists():
        _ensure_packaged_config_defaults()
    if not path.exists():
        raise FileNotFoundError(f"Configuration file not found: {path}")
    return read_config(path)
