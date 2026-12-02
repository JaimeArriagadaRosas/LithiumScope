"""Reusable synthetic fixtures are declared locally; never production evidence."""
import pytest
from pathlib import Path
from tempfile import TemporaryDirectory
import stat

from scripts.validation.pytest_classification import pytest_collection_modifyitems  # noqa: F401

@pytest.fixture
def synthetic_binary_rows():
    return {"x":[[0.],[1.],[2.],[3.]],"y":[0,0,1,1]}


def pytest_configure(config):
    """Isolate direct pytest invocations from Windows system TEMP permissions."""
    if config.getoption("basetemp", default=None):
        return
    root = Path(config.rootpath).resolve()
    directory = root
    for part in (".cache", "pytest", "temporary"):
        directory = directory / part
        if directory.exists() or directory.is_symlink():
            info = directory.lstat()
            if (directory.is_symlink() or not directory.is_dir()
                    or getattr(info, "st_file_attributes", 0) &
                    getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)):
                raise pytest.UsageError("Unsafe pytest cache directory")
        directory.mkdir(exist_ok=True)
    owned = TemporaryDirectory(prefix="direct-", dir=directory)
    config.add_cleanup(owned.cleanup)
    config.option.basetemp = str(Path(owned.name) / "cases")

@pytest.fixture(scope="session", autouse=True)
def synthetic_report_font_family():
    from lithiumscope.reporting.rendering import fonts
    try:
        fonts.ensure_fonts()
    except RuntimeError:
        import reportlab
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        from unittest.mock import patch
        root = Path(reportlab.__file__).parent / "fonts"
        for name, filename in zip(fonts.NAMES, ("Vera.ttf", "VeraBd.ttf", "VeraIt.ttf", "VeraBI.ttf")):
            pdfmetrics.registerFont(TTFont(name, str(root / filename)))
        pdfmetrics.registerFontFamily(fonts.FAMILY, normal=fonts.NAMES[0],
                                     bold=fonts.NAMES[1], italic=fonts.NAMES[2],
                                     boldItalic=fonts.NAMES[3])
        with patch.object(fonts, "ensure_fonts", lambda: None), \
             patch("lithiumscope.reporting.rendering.styles.ensure_fonts", lambda: None), \
             patch("lithiumscope.reporting.rendering.primitives.ensure_fonts", lambda: None):
            yield
    else:
        yield
