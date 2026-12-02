"""Atomic paragraphs and restrained publication-style tables."""
from reportlab.lib import colors
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import LongTable, Paragraph, TableStyle

from .fonts import FAMILY, ensure_fonts
from .formatting import pdf_text


class AcademicParagraph(Paragraph):
    def split(self, availWidth, availHeight):
        # Never split a prose paragraph across pages.
        if self.wrap(availWidth, availHeight)[1] > availHeight:
            return []
        return [self]


def paragraph(text, style):
    return AcademicParagraph(pdf_text(text).replace("\n", "<br/>"), style)


def table(rows, *, widths=None, header=True, font_size=None, title=None, explanation=None,
          source="Elaboración propia a partir de los resultados de la ejecución."):
    # Legacy size arguments are deliberately ignored: all academic cells use 12/18.
    ensure_fonts()
    style = ParagraphStyle("LS_Cell", fontName=FAMILY, fontSize=12, leading=18,
                           alignment=TA_JUSTIFY, spaceBefore=0, spaceAfter=0)
    normalized = [[Paragraph(pdf_text(cell.getPlainText() if isinstance(cell, Paragraph) else cell), style)
                   if not hasattr(cell, "wrapOn") or isinstance(cell, Paragraph) else cell
                   for cell in row] for row in rows]
    if widths and sum(widths) > 16.8 * 72 / 2.54:
        total = sum(widths)
        widths = [value / total * 16.8 * 72 / 2.54 for value in widths]
    result = LongTable(normalized, colWidths=widths, repeatRows=1 if header else 0,
                       hAlign="CENTER", splitByRow=1, splitInRow=0)
    commands = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LINEABOVE", (0, 0), (-1, 0), .75, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), .75, colors.black),
    ]
    if header and rows:
        commands.append(("LINEBELOW", (0, 0), (-1, 0), .5, colors.black))
    result.setStyle(TableStyle(commands))
    result.academic_title = title
    result.academic_explanation = explanation
    result.academic_source = source
    return result
