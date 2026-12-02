"""Independent, section-scoped counters for the report."""
from dataclasses import dataclass


@dataclass
class Numbering:
    section: int = 0
    subsection: int = 0
    detail: int = 0
    figures: int = 0
    tables: int = 0

    def heading(self, level):
        if level == 1:
            self.section += 1
            self.subsection = self.detail = self.figures = self.tables = 0
            return str(self.section)
        if level == 2:
            self.subsection += 1
            self.detail = 0
            return f"{self.section}.{self.subsection}"
        if level == 3 and self.subsection:
            self.detail += 1
            return f"{self.section}.{self.subsection}.{self.detail}"
        raise ValueError("Invalid heading hierarchy")

    def item(self, kind):
        if kind == "figure":
            self.figures += 1
            return f"Figura {self.section}.{self.figures}"
        if kind == "table":
            self.tables += 1
            return f"Tabla {self.section}.{self.tables}"
        raise ValueError("Unknown evidence block")
