"""Reusable project branding and an independently composed cover."""
from datetime import datetime
from importlib.resources import files
from pathlib import Path
from xml.etree import ElementTree

from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Circle, Drawing, Line, PolyLine
from reportlab.lib.colors import HexColor
from reportlab.platypus import Flowable, PageBreak

from lithiumscope.reporting.rendering.primitives import paragraph


def _logo_bytes():
    """Read the documentation original in a checkout, or its build-time wheel copy."""
    checkout = Path(__file__).resolve().parents[4]
    if (checkout / "pyproject.toml").is_file() and (checkout / "src/lithiumscope").is_dir():
        return (checkout / "docs/assets/lithiumscope.svg").read_bytes()
    return files("lithiumscope").joinpath("_assets", "lithiumscope.svg").read_bytes()


def cover_mark():
    """Draw the controlled SVG vocabulary without an extra SVG dependency."""
    root = ElementTree.fromstring(_logo_bytes())
    width, height = map(float, root.attrib["viewBox"].split()[2:])
    result = Drawing(width, height)
    for element in root:
        attrs = element.attrib
        tag = element.tag.rsplit("}", 1)[-1]
        fill = None if attrs.get("fill", "none") == "none" else HexColor(attrs["fill"])
        stroke = None if attrs.get("stroke", "none") == "none" else HexColor(attrs["stroke"])
        style = dict(strokeColor=stroke, strokeWidth=float(attrs.get("stroke-width", 1)))
        if tag == "circle":
            shape = Circle(float(attrs["cx"]), height-float(attrs["cy"]),
                           float(attrs["r"]), fillColor=fill, **style)
        elif tag == "line":
            shape = Line(float(attrs["x1"]), height-float(attrs["y1"]),
                         float(attrs["x2"]), height-float(attrs["y2"]), **style)
        elif tag == "polyline":
            points = [float(v) for v in attrs["points"].replace(",", " ").split()]
            coords = [v if i % 2 == 0 else height-v for i,v in enumerate(points)]
            shape = PolyLine(coords, **style)
        else:
            raise ValueError(f"Unsupported branding element: {tag}")
        result.add(shape)
    return result


class Cover(Flowable):
    def __init__(self, context, styles, generated_on):
        super().__init__()
        self.context = context
        self.styles = styles
        self.generated_on = generated_on

    def wrap(self, availWidth, availHeight):
        self.width, self.height = availWidth, availHeight
        return self.width, self.height

    def _center(self, text, style, top):
        item = paragraph(text, self.styles[style])
        _, height = item.wrap(self.width-40, self.height)
        item.drawOn(self.canv, 20, top-height)
        return top-height

    def draw(self):
        canvas = self.canv
        width, height = self.width, self.height
        mark = cover_mark()
        size = 94
        canvas.saveState()
        canvas.translate((width-size)/2, height-56-size)
        canvas.scale(size/mark.width, size/mark.height)
        renderPDF.draw(mark, canvas, 0, 0)
        canvas.restoreState()
        top = self._center("LithiumScope", "LS_CoverTitle", height-170)
        top = self._center(self.context.title, "LS_CoverTitle", top-24)
        self._center("Informe científico de predicción integrada", "LS_Subtitle", top-18)
        top = self._center(f"Ejecución: {self.context.run_id}", "LS_Subtitle", 155)
        self._center(f"Modo: {self.context.mode}", "LS_Subtitle", top-12)
        self._center(f"Fecha de generación: {self.generated_on:%d-%m-%Y}", "LS_Subtitle", 42)


def build_cover(context, styles, generated_on=None):
    return [Cover(context, styles, generated_on or datetime.now().astimezone().date()), PageBreak()]
