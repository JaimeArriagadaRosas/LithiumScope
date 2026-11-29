"""Build-time packaging of explicitly supported configuration defaults."""
from pathlib import Path
import shutil

from setuptools import setup
from setuptools.command.build_py import build_py


DEFAULT_CONFIG_FILES = (
    "app.yaml",
    "distribution.yaml",
    "logging.yaml",
    "model_1.yaml",
    "model_1_fine_tuning.yaml",
    "model_2.yaml",
    "model_2_frozen_spatial_folds_706.json",
    "prediction.yaml",
    "resources.yaml",
)


def default_sources(config_dir: Path) -> tuple[Path, ...]:
    sources = tuple(config_dir / name for name in DEFAULT_CONFIG_FILES)
    for source in sources:
        if not source.is_file() or source.is_symlink():
            raise FileNotFoundError(f"Required package default missing or linked: {source}")
    return sources


class BuildPyWithDefaults(build_py):
    def run(self) -> None:
        sources = default_sources(Path(__file__).resolve().parent / "config")
        super().run()
        destination = Path(self.build_lib) / "lithiumscope" / "_defaults"
        destination.mkdir(parents=True, exist_ok=True)
        # Only clean generated defaults in the build tree, never workspace config.
        for path in destination.iterdir():
            if path.suffix.lower() in {".yaml", ".json"} and path.name not in DEFAULT_CONFIG_FILES:
                if path.is_file() or path.is_symlink():
                    path.unlink()
        for source in sources:
            shutil.copy2(source, destination / source.name)

    def get_outputs(self, include_bytecode: int = 1) -> list[str]:
        outputs = super().get_outputs(include_bytecode=include_bytecode)
        destination = Path(self.build_lib) / "lithiumscope" / "_defaults"
        outputs.extend(str(destination / name) for name in DEFAULT_CONFIG_FILES)
        return outputs


setup(cmdclass={"build_py": BuildPyWithDefaults})
