"""Documentation is human-readable, not an operational data source."""
from pathlib import Path
import re

from lithiumscope.experiments.data_lab.source_studies.georoc.provenance.bibliography import (
    TRAINING_SOURCE_DOIS,
)
from lithiumscope.tools.inspection.development.snapshot import _implementation
from scripts.maintenance.recovery import package_recovered_history, restore_scientific_evidence

ROOT = Path(__file__).resolve().parents[3]


def test_documentation_is_markdown_except_assets():
    docs = ROOT / "docs"
    assert {p.name for p in docs.iterdir()} == {
        "architecture", "theory", "operations", "datasets", "assets",
    }
    for path in docs.rglob("*"):
        if not path.is_file() or path.is_relative_to(docs / "assets"):
            continue
        assert path.suffix == ".md", path
        assert not re.fullmatch(r"readme(?:\..*)?", path.name, re.IGNORECASE), path
        assert "\ufffd" not in path.read_text(encoding="utf-8")


def test_source_packages_have_architecture_documentation():
    source = ROOT / "src/lithiumscope"
    packages = {p.name.upper() for p in source.iterdir() if (p / "__init__.py").is_file()}
    expected = packages | {"ARCHITECTURE", "SCRIPTS", "TESTS", "CONFIG", "STORAGE"}
    assert {p.stem for p in (ROOT / "docs/architecture").glob("*.md")} == expected


def test_internal_documentation_links_resolve():
    for path in [ROOT / "README.md", *(ROOT / "docs").rglob("*.md")]:
        for target in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            assert (path.parent / target.split("#", 1)[0]).exists(), (path, target)


def test_root_readme_is_documentation_entry_point():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for section in ("architecture", "datasets", "operations", "theory"):
        target = f"docs/{section}/{section.upper()}.md"
        assert f"]({target})" in readme, target
    logo = "docs/assets/lithiumscope.svg"
    assert f'src="{logo}"' in readme
    assert (ROOT / logo).is_file()


def test_operational_consumers_use_structured_inputs():
    assert TRAINING_SOURCE_DOIS == {"10.5281/zenodo.4575375", "10.5281/zenodo.6518319"}
    assert (ROOT / package_recovered_history.MAP).is_file()
    assert restore_scientific_evidence.MAP == ROOT / package_recovered_history.MAP
    result = _implementation(ROOT)
    assert result["state"] == "OK", result
    assert sum(group["total"] for group in result["groups"].values()) == 166
    assert result["scope"] == "criterion/test associations; not functional acceptance"
