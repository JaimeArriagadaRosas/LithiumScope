"""Academic document contracts using synthetic evidence only."""
from reportlab.platypus import PageBreak, Paragraph
from lithiumscope.reporting.document.structure import compose
from lithiumscope.reporting.document.numbering import Numbering
from lithiumscope.reporting.rendering.fonts import FAMILY
from lithiumscope.reporting.rendering.styles import build_styles
from lithiumscope.reporting.rendering.primitives import paragraph, table


def test_academic_typography_and_paper_table():
    styles=build_styles()
    for key in ("LS_Body","LS_H1","LS_H2","LS_H3","LS_Small"):
        assert styles[key].fontSize==12 and styles[key].leading==18
    assert styles["LS_Caption"].fontSize==9
    assert styles["LS_Reference"].leading==24
    grid=table([["A","B"],["1","2"]], title="Observaciones", explanation="Compara dos valores.")
    assert grid.repeatRows==1
    assert all(c.style.fontName==FAMILY and c.style.fontSize==12 and c.style.leading==18
               for row in grid._cellvalues for c in row)
    assert len(grid._linecmds)==3
    assert {c[0] for c in grid._linecmds}=={"LINEABOVE","LINEBELOW"}
    assert grid._bkgrndcmds==[]


def test_section_counters_reset_and_are_independent():
    n=Numbering()
    assert n.heading(1)=="1"
    assert n.item("table")=="Tabla 1.1"
    assert n.item("figure")=="Figura 1.1"
    assert n.heading(2)=="1.1"
    assert n.heading(3)=="1.1.1"
    assert n.heading(1)=="2"
    assert n.item("table")=="Tabla 2.1"
    assert n.item("figure")=="Figura 2.1"


def test_heading_intro_and_table_metadata_are_composed():
    styles=build_styles()
    story=compose([paragraph("1. Trazabilidad de modelos",styles["LS_H1"]),
        table([["A","B"],["1","2"]],title="Identidades",explanation="Distingue los artefactos."),
        paragraph("Subsecci\u00f3n",styles["LS_H2"]),paragraph("Contenido.",styles["LS_Body"]),
        paragraph("Resultados",styles["LS_H1"]),paragraph("Contenido.",styles["LS_Body"])],styles)
    assert story[0].getPlainText()=="1. Trazabilidad de modelos"
    assert story[1].style.name=="LS_Body"
    texts=[f.getPlainText() for f in story if isinstance(f,Paragraph)]
    assert "Tabla 1.1. Identidades" in texts
    assert any(t.startswith("Fuente:") for t in texts)
    assert any(t.startswith("La Tabla 1.1") for t in texts)
    assert "1.1. Subsecci\u00f3n" in texts
    assert sum(isinstance(f,PageBreak) for f in story)==1


def test_toc_is_generated_from_headings_and_cover_is_separate(tmp_path):
    from types import SimpleNamespace
    import pytest
    PdfReader = pytest.importorskip("pypdf").PdfReader
    from lithiumscope.reporting.document.cover import build_cover
    from lithiumscope.reporting.document.contents import build_contents
    from lithiumscope.reporting.rendering.pagination import AcademicDocument
    styles=build_styles()
    context=SimpleNamespace(title="Synthetic academic report",run_id="fixture",mode="complete")
    path=tmp_path/"academic.pdf"
    story=build_cover(context,styles)+build_contents(styles)+compose([
        paragraph("Introducci\u00f3n",styles["LS_H1"]),paragraph("Contenido de prueba.",styles["LS_Body"]),
        paragraph("Evaluaci\u00f3n",styles["LS_H1"]),paragraph("Resultados sint\u00e9ticos.",styles["LS_Body"])
    ],styles)
    AcademicDocument(str(path),title=context.title).multiBuild(story)
    pages=[p.extract_text() for p in PdfReader(str(path)).pages]
    assert len(pages)==6
    assert "Synthetic academic report" in pages[0] and "Introducci\u00f3n" not in pages[0]
    assert "\u00cdndice" in pages[1] and "1. Introducci\u00f3n" in pages[1] and "2. Evaluaci\u00f3n" in pages[1]
    assert "\u00cdndice de figuras" in pages[2] and "\u00cdndice de tablas" in pages[3]
    assert "1. Introducci\u00f3n" in pages[4] and "2. Evaluaci\u00f3n" in pages[5]

def test_contents_keep_annex_heading_with_group(tmp_path):
    import pytest
    from lithiumscope.reporting.document.cover import build_cover
    from lithiumscope.reporting.document.contents import build_contents
    from lithiumscope.reporting.rendering.pagination import AcademicDocument
    from types import SimpleNamespace
    PdfReader = pytest.importorskip("pypdf").PdfReader
    styles = build_styles()
    context = SimpleNamespace(title="Synthetic", run_id="fixture", mode="demonstration")
    raw = []
    # Force a page boundary in the main index while preserving all entries.
    for i in range(8):
        raw.extend([paragraph(f"Seccion {i+1}", styles["LS_H1"]), paragraph("Texto.", styles["LS_Body"])])
        for j in range(2):
            raw.extend([paragraph(f"Apartado {i+1}-{j+1}", styles["LS_H2"]), paragraph("Texto.", styles["LS_Body"])])
    raw.extend([paragraph("Anexos", styles["LS_H1"]), paragraph("Texto.", styles["LS_Body"])])
    for j in range(8):
        raw.extend([paragraph(f"Anexo {j+1}", styles["LS_H2"]), paragraph("Texto.", styles["LS_Body"])])
    path=tmp_path/"index.pdf"
    AcademicDocument(str(path)).multiBuild(build_cover(context,styles)+build_contents(styles)+compose(raw,styles))
    pages=[p.extract_text() for p in PdfReader(str(path)).pages]
    end=next(i for i,p in enumerate(pages) if "\u00cdndice de figuras" in p)
    toc=pages[1:end]
    annex=next(p for p in toc if "9. Anexos" in p)
    assert "9.1. Anexo 1" in annex and "9.8. Anexo 8" in annex
    assert all(f"9.{j+1}. Anexo {j+1}" in "\n".join(toc) for j in range(8))


def test_cover_uses_documentation_logo_and_packaged_copy(monkeypatch, tmp_path):
    from pathlib import Path
    from lithiumscope.reporting.document import cover

    root = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").is_file())
    original = (root / "docs/assets/lithiumscope.svg").read_bytes()
    assert cover._logo_bytes() == original
    assert not (root / "src/lithiumscope/reporting/assets").exists()
    mark = cover.cover_mark()
    package = tmp_path / "site-packages/lithiumscope"
    asset = package / "_assets/lithiumscope.svg"
    asset.parent.mkdir(parents=True)
    asset.write_bytes(original)
    monkeypatch.setattr(cover, "__file__", str(package / "reporting/document/cover.py"))
    monkeypatch.setattr(cover, "files", lambda name: package)
    assert cover._logo_bytes() == original
    assert (cover.cover_mark().width, cover.cover_mark().height) == (mark.width, mark.height)
