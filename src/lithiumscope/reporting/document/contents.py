"""Automatic indexes, preserving the hierarchy and avoiding orphan groups."""
from reportlab.platypus import PageBreak, Spacer, Table, TableStyle, Paragraph
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from lithiumscope.reporting.rendering.primitives import paragraph
from lithiumscope.reporting.rendering.styles import TAB


class EvidenceIndex(TableOfContents):
    def __init__(self, event):
        super().__init__()
        self.event = event

    def wrap(self, availWidth, availHeight):
        if self._lastEntries:
            return super().wrap(availWidth, availHeight)
        self._table = Table([[Paragraph("No se registran elementos de esta categor\u00eda.", self.levelStyles[0])]],
                            colWidths=[availWidth])
        self.width, self.height = self._table.wrapOn(self.canv, availWidth, availHeight)
        return self.width, self.height

    def notify(self, kind, stuff):
        if kind == self.event:
            self.addEntry(*stuff)


class GroupedContents(TableOfContents):
    def wrap(self, availWidth, availHeight):
        width, height = super().wrap(availWidth, availHeight)
        entries = self._lastEntries
        if not entries:
            return width, height
        starts = [i for i, entry in enumerate(entries) if entry[0] == 0]
        full_frame = A4[1] - 3.15*cm - 12
        rules = []
        for first, end in zip(starts, starts[1:] + [len(entries)]):
            # Keep a complete top-level block together if it fits a fresh page.
            # Oversized groups may continue, but not immediately after the heading.
            last = end-1
            if sum(self._table._rowHeights[first:end]) > full_frame:
                last = min(first+2, last)
            if last > first:
                rules.append(("NOSPLIT", (0,first), (-1,last)))
        self._table.setStyle(TableStyle(rules))
        return width, height


def _styles(styles, prefix, levels):
    return [ParagraphStyle(f"{prefix}{i}", parent=styles["LS_Body"],
                           alignment=TA_LEFT, leftIndent=i*TAB, firstLineIndent=0,
                           spaceBefore=0, rightIndent=28) for i in range(levels)]


def _index(title, index, styles, prefix, levels):
    index.levelStyles = _styles(styles, prefix, levels)
    index.dotsMinLevel = 0
    return [paragraph(title, styles["LS_Contents"]), Spacer(1, 18), index, PageBreak()]


def build_contents(styles):
    return (_index("Índice", GroupedContents(), styles, "TOC", 3)
            + _index("Índice de figuras", EvidenceIndex("FigureEntry"), styles, "FIG", 1)
            + _index("Índice de tablas", EvidenceIndex("TableEntry"), styles, "TAB", 1))
