"""Local preboot checks and terminal status presentation."""
from __future__ import annotations

import sys
import tempfile

from lithiumscope.core.configuration.layout import CONFIG_GROUPS, DEFAULT_CONFIG_FILES
from lithiumscope.core.logging.session import get_logger
from lithiumscope.core.paths import CONFIG_DIR, DATA_DIR, LOGS_DIR, MODELS_DIR, RESULTS_DIR
from lithiumscope.core.states import DatasetState
from lithiumscope.datasets.management.status import DatasetStatus
from lithiumscope.runtime.dependencies import DependencyStatus, dependency_status, missing_names
from lithiumscope.runtime.preboot_report import REQUIRED_DATASETS

logger = get_logger("runtime.preboot")
REQUIRED_CONFIGS = DEFAULT_CONFIG_FILES


def _dependency_status(
    mapping: dict[str, str],
) -> list[DependencyStatus]:
    return dependency_status(mapping)


def _missing(
    items: list[DependencyStatus],
) -> list[str]:
    return missing_names(items)


def _virtualenv_active() -> bool:
    return sys.prefix != getattr(
        sys,
        "base_prefix",
        sys.prefix,
    )


def cleanup_gitkeep_placeholders() -> int:
    """Compatibility hook: keep versioned directory placeholders intact."""
    return 0


def _configs_available() -> bool:
    missing = [
        name
        for name in REQUIRED_CONFIGS
        if not (CONFIG_DIR / name).is_file()
    ]
    if missing:
        logger.error(
            "Missing configuration files: %s",
            ", ".join(missing),
        )
        return False
    from lithiumscope.core.configuration.loading import read_group
    from lithiumscope.model_1.fine_tuning.configuration.policy import validate_policy
    try:
        for name in CONFIG_GROUPS:
            payload = read_group(name, CONFIG_DIR)
            if name == "model_1_fine_tuning":
                validate_policy(payload)
    except (OSError, ValueError, TypeError) as exc:
        logger.error("Invalid configuration: %s", exc)
        return False
    return True


def _runtime_writable() -> bool:
    targets = (
        DATA_DIR,
        MODELS_DIR,
        RESULTS_DIR,
        LOGS_DIR,
    )
    try:
        for directory in targets:
            directory.mkdir(
                parents=True,
                exist_ok=True,
            )
            with tempfile.NamedTemporaryFile(
                dir=directory,
                prefix=".write_test_",
                delete=True,
            ):
                pass
        return True
    except OSError:
        logger.exception(
            "A runtime directory is not writable"
        )
        return False




def _print_group(
    title: str,
    items: list[DependencyStatus],
) -> None:
    missing = _missing(items)
    mark = "OK" if not missing else "FALTAN"
    print(f"  {title:<18} [{mark}]")
    if missing:
        print("    - " + ", ".join(missing))


def _print_datasets(
    items: list[DatasetStatus],
) -> None:
    by_key = {
        item.key: item
        for item in items
    }
    print("  Datasets")
    for key in sorted(REQUIRED_DATASETS):
        item = by_key.get(key)
        if item is None:
            print(f"    - {key}: NO PREPARADO")
            continue
        state = ("OK" if item.ready else "PENDIENTE" if item.effective_state == DatasetState.MISSING else "ERROR")
        print(
            f"    - {item.key}: {state} — {item.detail}"
        )
