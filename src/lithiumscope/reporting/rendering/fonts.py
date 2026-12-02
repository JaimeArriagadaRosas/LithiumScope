"""Resolve the installed Times New Roman family; never silently substitute it."""
from __future__ import annotations

from functools import lru_cache
import os
from pathlib import Path
import subprocess

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

FAMILY = "LS-TimesNewRoman"
NAMES = (FAMILY, FAMILY + "-Bold", FAMILY + "-Italic", FAMILY + "-BoldItalic")


def font_paths():
    override = os.environ.get("LITHIUMSCOPE_FONT_DIR")
    roots = [Path(override).expanduser()] if override else []
    if os.environ.get("WINDIR"):
        roots.append(Path(os.environ["WINDIR"]) / "Fonts")
    roots.extend((Path.home() / "Library" / "Fonts", Path.home() / ".local" / "share" / "fonts"))
    for root in roots:
        paths = tuple(root / name for name in ("times.ttf", "timesbd.ttf", "timesi.ttf", "timesbi.ttf"))
        if all(p.is_file() for p in paths):
            return paths
    try:
        paths = []
        for style in ("Regular", "Bold", "Italic", "Bold Italic"):
            result = subprocess.check_output(
                ["fc-match", "-f", "%{family}\n%{file}", f"Times New Roman:style={style}"],
                text=True, timeout=5,
            ).splitlines()
            if len(result) != 2 or "Times New Roman" not in result[0].split(","):
                raise ValueError("Times New Roman is not installed")
            paths.append(Path(result[1]))
        if len(set(paths)) == 4 and all(p.is_file() for p in paths):
            return tuple(paths)
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    raise RuntimeError("Times New Roman (regular, bold, italic and bold italic) is required. "
                       "Install the font family or configure LITHIUMSCOPE_FONT_DIR.")


@lru_cache(maxsize=1)
def ensure_fonts():
    paths = font_paths()
    for name, path in zip(NAMES, paths):
        font = TTFont(name, str(path))
        family = font.face.familyName
        if isinstance(family, bytes):
            family = family.decode("utf-8", errors="replace")
        if "times new roman" not in family.lower():
            raise ValueError(f"Unexpected font family: {family}")
        pdfmetrics.registerFont(font)
    pdfmetrics.registerFontFamily(FAMILY, normal=NAMES[0], bold=NAMES[1],
                                  italic=NAMES[2], boldItalic=NAMES[3])
