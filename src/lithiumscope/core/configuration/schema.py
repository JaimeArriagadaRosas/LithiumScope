from __future__ import annotations

from typing import Any

CURRENT_SCHEMA_VERSION = 1

_REQUIRED_SECTIONS = {
    "app": {"app", "paths"},
    "resources": {"resources"},
    "logging": {"logging"},
    "distribution": {"github"},
    "prediction": {"interpretation"},
    "demonstration": {"demonstration"},
    "model_1_fine_tuning": {"spatial", "academic", "search_spaces", "objective", "pruning",
                            "treatments", "extrapolation", "robustness", "references"},
    "model_1": {"model", "data", "validation", "optimization", "competition"},
    "model_2": {"model", "imagery", "training", "validation", "competition"},
    "model_2_fine_tuning": {"reference", "refinement", "final_evaluation"},
}


class ConfigurationSchemaError(ValueError):
    pass


def validate_config(name: str, payload: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ConfigurationSchemaError(f"Config {name!r} must be a mapping.")
    version = payload.get("schema_version")
    if type(version) is not int or version != CURRENT_SCHEMA_VERSION:
        raise ConfigurationSchemaError(
            f"Config {name!r} uses schema_version={version!r}; "
            f"expected {CURRENT_SCHEMA_VERSION}."
        )

    required = _REQUIRED_SECTIONS.get(name, set())
    missing = sorted(section for section in required if section not in payload)
    if missing:
        raise ConfigurationSchemaError(
            f"Config {name!r} is missing required sections: {', '.join(missing)}"
        )
    for section in required:
        if not isinstance(payload[section], dict):
            raise ConfigurationSchemaError(f"Config {name!r} section {section!r} must be a mapping.")
    return payload
