"""Automatic multi-pass table of contents."""
from reportlab.platypus import PageBreak, Spacer
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from lithiumscope.reporting.rendering.primitives import paragraph
from lithiumscope.reporting.rendering.styles import TAB


def build_contents(styles):
    toc = TableOfContents()
    toc.levelStyles = [ParagraphStyle(f"TOC{i}", parent=styles["LS_Body"],
                       alignment=TA_LEFT, leftIndent=i*TAB, firstLineIndent=0) for i in range(3)]
    return [paragraph("Índice", styles["LS_Contents"]), Spacer(1, 18), toc, PageBreak()]
