"""Build-time packaging of configuration defaults and documentation branding."""
from pathlib import Path
import shutil
from runpy import run_path

from setuptools import setup
from setuptools.command.build_py import build_py


DEFAULT_CONFIG_FILES = run_path(str(Path(__file__).resolve().parent /
    "src/lithiumscope/core/configuration/layout.py"))["DEFAULT_CONFIG_FILES"]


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
        for path in destination.rglob("*"):
            if path.suffix.lower() in {".yaml", ".json"} and path.relative_to(destination).as_posix() not in DEFAULT_CONFIG_FILES:
                if path.is_file() or path.is_symlink():
                    path.unlink()
        for source, relative in zip(sources, DEFAULT_CONFIG_FILES, strict=True):
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)

        logo = Path(__file__).resolve().parent / "docs/assets/lithiumscope.svg"
        if not logo.is_file() or logo.is_symlink():
            raise FileNotFoundError(f"Required branding asset missing or linked: {logo}")
        asset = Path(self.build_lib) / "lithiumscope/_assets/lithiumscope.svg"
        asset.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(logo, asset)

    def get_outputs(self, include_bytecode: int = 1) -> list[str]:
        outputs = super().get_outputs(include_bytecode=include_bytecode)
        destination = Path(self.build_lib) / "lithiumscope" / "_defaults"
        outputs.extend(str(destination / name) for name in DEFAULT_CONFIG_FILES)
        outputs.append(str(Path(self.build_lib) / "lithiumscope/_assets/lithiumscope.svg"))
        return outputs


setup(cmdclass={"build_py": BuildPyWithDefaults})
