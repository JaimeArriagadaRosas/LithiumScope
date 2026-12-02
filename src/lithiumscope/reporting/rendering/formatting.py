from __future__ import annotations

import math
import re
from xml.sax.saxutils import escape


def pdf_text(value) -> str:
    if value is None:
        return "N/D"
    text = str(value)
    replacements = {
        "\u2194": " frente a ", "\u2192": " a ", "\u2014": " - ",
        "\u00ab": '"', "\u00bb": '"', "\u300a": '"', "\u300b": '"',
    }
    for source, target in replacements.items():
        text = text.replace(source, target)
    # Preserve author-date citations and dates in the APA reference list.
    def parenthetical(match):
        content = match.group(1)
        if re.search(r"\b(?:19|20)\d{2}[a-z]?\b", content) or re.search(r"(?:^|,\s*)(?:s\.\s*f\.|n\.\s*d\.)$", content.strip()):
            return match.group(0)
        return ", " + content + ","
    text = re.sub(r"\(([^()]*)\)", parenthetical, text)
    text = re.sub(r",\s*([,.;:])", r"\1", text)
    text = text.rstrip(",")
    return escape(text)


def number(value, digits: int = 3) -> str:
    try:
        numeric = float(value)
        return f"{numeric:.{digits}f}" if math.isfinite(numeric) else "N/D"
    except (TypeError, ValueError):
        return "N/D"


def fraction(value) -> str:
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        return "N/D"
    return f"{numeric:.3f} ({numeric * 100:.1f}%)" if 0 <= numeric <= 1 else "N/D"



def interval_text(low, high, digits: int = 3) -> str:
    if number(low,digits)=="N/D" or number(high,digits)=="N/D":
        return "N/D"
    return f"{number(low,digits)} a {number(high,digits)} ppm"


# Legacy public names; the renderer never invokes these compatibility exports.
from lithiumscope.core.scientific.integration.report_values import nonnegative_interval, operating_classification
