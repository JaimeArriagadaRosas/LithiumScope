from pathlib import Path
import subprocess


def _tracked_paths(root: Path) -> set[str]:
    try:
        result = subprocess.run(
            ["git", "ls-files"],
            cwd=root,
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return {
            path.relative_to(root).as_posix()
            for path in root.rglob(".gitkeep")
        }
    return {
        line.strip().replace("\\", "/")
        for line in result.stdout.splitlines()
        if line.strip().endswith("/.gitkeep")
    }


def test_repository_contains_no_notebooks():
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    assert not list(root.rglob("*.ipynb"))


def test_repository_has_no_runtime_placeholders():
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    assert not _tracked_paths(root)


def test_runtime_directory_contract_creates_missing_paths(tmp_path, monkeypatch):
    from lithiumscope.core import paths
    directories = tuple(tmp_path / p.relative_to(paths.PROJECT_ROOT) for p in paths.RUNTIME_DIRECTORIES)
    monkeypatch.setattr(paths, "RUNTIME_DIRECTORIES", directories)
    paths.ensure_runtime_directories()
    assert all(p.is_dir() for p in directories)
    assert not list(tmp_path.rglob(".gitkeep"))


def test_cli_menu_remains_thin():
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    lines = (root / "src/lithiumscope/cli/menu.py").read_text(encoding="utf-8").splitlines()
    assert len(lines) <= 80


def test_trainers_are_thin_entry_points():
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    paths = [
        root / "src/lithiumscope/model_1/pipeline.py",
        root / "src/lithiumscope/model_2/pipeline.py",
    ]
    assert all(len(path.read_text(encoding="utf-8").splitlines()) <= 40 for path in paths)


def test_runtime_lifecycle_is_separated():
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    runtime = root / "src/lithiumscope/runtime"
    assert (runtime / "preboot.py").is_file()
    assert (runtime / "graceful_shutdown.py").is_file()
    assert (runtime / "lifecycle.py").is_file()
    assert (runtime / "console_status.py").is_file()


def test_cli_contains_versioned_model_loader():
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    menu = (
        root
        / "src/lithiumscope/cli/menu.py"
    ).read_text(encoding="utf-8")
    assert "4. Cargar modelo versionado" in menu
    assert "model_release_command.run()" in menu


def test_python_directories_are_focused():
    root=next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    directories=[p for base in (root/"src/lithiumscope",root/"tests")
                 for p in (base,*base.rglob("*")) if p.is_dir() and "__pycache__" not in p.parts]
    oversized={str(p.relative_to(root)):len(list(p.glob("*.py"))) for p in directories
               if len(list(p.glob("*.py")))>20}
    assert not oversized,oversized


def test_canonical_relocation_destinations_exist():
    import json
    root=next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    reloc=json.loads((root/"src/lithiumscope/tools/inspection/catalogs/module-relocation.json").read_text(encoding="utf-8"))
    missing=[]
    for old,new in reloc.items():
        path=root/"src"/new.replace(".","/")
        if not path.with_suffix(".py").is_file() and not (path/"__init__.py").is_file():
            missing.append((old,new))
    assert not missing,missing


def test_testing_relocation_catalog_is_consistent():
    import json
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    catalog = json.loads((root / "tests/catalogs/test-relocation-purpose.json").read_text(encoding="utf-8"))
    categories = ["architecture","functional","integration","performance","regression","reliability","scientific","unit"]
    assert len(set(catalog.values())) == len(catalog)
    for old, new in catalog.items():
        destination = Path(new)
        assert destination.parts[0] == "tests"
        assert destination.parts[1] in categories
        assert len(destination.parts) == 4
        assert Path(old).name == destination.name
        assert (root / new).is_file(), (old, new)
        assert old == new or not (root / old).exists(), (old, new)


def test_cli_root_and_scientific_dependency_boundary():
    import ast
    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    cli = root / "src/lithiumscope/cli"
    assert {p.name for p in cli.glob("*.py")} == {"__init__.py", "menu.py"}
    assert {p.name for p in cli.iterdir() if p.is_dir() and (p / "__init__.py").is_file()} == {
        "shared", "prediction", "training", "results", "distribution", "diagnostics"}
    for folder in ("experiments", "model_1", "model_2", "prediction", "results"):
        for path in (cli.parent / folder).rglob("*.py"):
            tree = ast.parse(path.read_bytes())
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    assert not (node.module or "").startswith("lithiumscope.cli"), path
                if isinstance(node, ast.Import):
                    assert all(not a.name.startswith("lithiumscope.cli") for a in node.names), path
