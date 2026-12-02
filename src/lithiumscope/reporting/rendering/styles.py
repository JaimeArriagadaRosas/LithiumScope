"""One typography contract for academic reports."""
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm

from .fonts import FAMILY, NAMES, ensure_fonts

LINE = 18
TAB = 1.27 * cm


def build_styles():
    ensure_fonts()
    styles = getSampleStyleSheet()
    body = ParagraphStyle("LS_Body", fontName=FAMILY, fontSize=12, leading=LINE,
                          alignment=TA_JUSTIFY, spaceBefore=0, spaceAfter=0,
                          allowWidows=0, allowOrphans=0, textColor=colors.black)
    styles.add(body)
    for name in ("LS_Small", "LS_Subtitle", "LS_Title", "LS_Contents"):
        styles.add(ParagraphStyle(name, parent=body,
                                  alignment=TA_CENTER if name != "LS_Small" else TA_JUSTIFY))
    styles.add(ParagraphStyle("LS_CoverTitle", parent=body, fontName=NAMES[1], alignment=TA_CENTER))
    for level in (1, 2, 3):
        styles.add(ParagraphStyle(f"LS_H{level}", parent=body, fontName=NAMES[1],
                                  alignment=TA_LEFT, leftIndent=(level-1)*TAB, keepWithNext=True))
    styles.add(ParagraphStyle("LS_Caption", parent=body, fontSize=9, leading=13.5, alignment=TA_CENTER))
    styles.add(ParagraphStyle("LS_Reference", parent=body, leading=24, alignment=TA_LEFT, leftIndent=TAB, firstLineIndent=-TAB))
    return styles


def page_footer(canvas, document):
    if document.page == 1:
        return
    canvas.saveState()
    canvas.setFont(FAMILY, 12)
    canvas.drawCentredString(A4[0]/2, 0.8*cm, str(document.page))
    canvas.restoreState()
