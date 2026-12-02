"""Document template with automatic navigation and page-count enforcement."""
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from .styles import page_footer


class AcademicDocument(BaseDocTemplate):
    def __init__(self, path, **kwargs):
        super().__init__(path, pagesize=A4, leftMargin=1.55*cm, rightMargin=1.55*cm,
                         topMargin=1.55*cm, bottomMargin=1.6*cm, **kwargs)
        frame = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="body")
        self.addPageTemplates(PageTemplate(id="academic", frames=[frame], onPage=page_footer))

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name in {"LS_H1","LS_H2","LS_H3"}:
            level = int(flowable.style.name[-1])-1
            label = flowable.getPlainText()
            key = "heading_" + label.split(" ", 1)[0].replace(".", "_")
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(label, key, level=level, closed=False)
            self.notify("TOCEntry", (level, label, self.page, key))

    def afterPage(self):
        if self.page > 350:
            raise ValueError("Academic report exceeds 350 pages; split responsibilities without reducing typography.")
