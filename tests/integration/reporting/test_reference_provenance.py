"""APA provenance and minimum opening-block pagination contracts."""
from types import SimpleNamespace

import pandas as pd
import pytest
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import KeepTogether, Paragraph, Spacer

from lithiumscope.reporting.document.references import collect_references, build_references, training_source_paragraphs
from lithiumscope.reporting.document.source_catalog import CATALOG, VERIFIED_TRAINING, training_references
from lithiumscope.reporting.document.structure import compose
from lithiumscope.reporting.rendering.primitives import paragraph, table
from lithiumscope.reporting.rendering.styles import build_styles


def _context():
    identities = {group: {"dataset_sha256": digest} for group, digest in VERIFIED_TRAINING}
    return SimpleNamespace(
        model_1_identity=identities["model_1"], model_2_identity=identities["model_2"],
        model_2_predictions=pd.DataFrame(),
        input_info={"demonstration": {
            "source_repository": "siwill22/andes_paleoelevation",
            "source_name": "Castro et al. 2021 via andes_paleoelevation",
            "source_commit": "cc00b161ace1be8bd9ed46d306a8ac3b2dc39ecc",
            "source_path": "datafiles/geoch_Castro++2021.csv"}},
        runtime={"git_commit": "b"*40},
    )


def test_apa_entries_are_sorted_deduplicated_and_formatted():
    context = _context()
    refs = collect_references(context)
    authors = [ref.author.casefold() for ref in refs]
    assert authors == sorted(authors)
    assert len(refs) == len(set(refs)) == 8
    assert refs[0].author == "Arriagada Rosas, J."
    assert {CATALOG[key] for key in ("mamani_article", "mamani09_public_mirror", "georoc_andean_arc",
                                    "castro_article", "sentinel2", "earth_search")} <= set(refs)
    assert any("geoch_Castro%2B%2B2021.csv" in ref.url for ref in refs)
    assert not any("OASIS" in ref.title or "GREENPEG" in ref.title for ref in refs)
    block = build_references(context, build_styles())
    assert block[0].style.name == "LS_H1" and block[0].style.alignment == TA_LEFT
    assert block[1].style.name == "LS_Body" and "fuentes" in block[1].getPlainText()
    rendered = block[2:]
    assert len(rendered) == len(refs)
    composed = compose(block, build_styles())
    assert composed[0].style.alignment == TA_LEFT
    assert composed[1].getPlainText() == block[1].getPlainText()
    assert all(p.style.alignment == TA_LEFT and p.style.leading == 24 and p.style.firstLineIndent == -36
               and p.style.leftIndent == 36 for p in rendered)
    assert all("<i>" in ref.markup() and "<link href=" in ref.markup() for ref in refs)
    assert "(13\u00b0S to 18\u00b0S)" in CATALOG["mamani_article"].markup()
    assert "<i>GSA Bulletin, 122</i>(1\u20132)" in CATALOG["mamani_article"].markup()


def test_new_datasets_do_not_inherit_legacy_sources():
    context = _context()
    context.model_1_identity = {"dataset_sha256": "c"*64}
    context.model_2_identity = {"dataset_sha256": "d"*64}
    assert training_references("model_1", context.model_1_identity) == []
    assert CATALOG["mamani_article"] not in collect_references(context)
    assert "no consta" in " ".join(training_source_paragraphs(context))
    context.model_1_identity["training_source_keys"] = ["georoc_andean_arc"]
    assert training_references("model_1", context.model_1_identity) == [CATALOG["georoc_andean_arc"]]
    assert CATALOG["georoc_andean_arc"] in collect_references(context)


def test_subsection_opening_never_strands_case_heading_and_context(tmp_path):
    PdfReader = pytest.importorskip("pypdf").PdfReader
    from lithiumscope.reporting.rendering.pagination import AcademicDocument

    styles = build_styles()
    raw = [paragraph("Casos", styles["LS_H1"]), paragraph("Resultados.", styles["LS_Body"])]
    # Simulate a nearly full page with a long, but atomic, preceding paragraph.
    raw.append(paragraph("\n".join(["Registro previo."] * 33), styles["LS_Body"]))
    for case in ("alpha", "beta", "gamma"):
        raw.extend([
            paragraph(f"Caso {case}", styles["LS_H2"]),
            paragraph(f"Contexto registrado de {case}.", styles["LS_Body"]),
            table([["Dato", "Resultado"]] + [[f"medicion {i}", case] for i in range(6)],
                  widths=[160, 250], title=f"Resultados de {case}", explanation="Mediciones registradas."),
        ])
    story = compose(raw, styles)
    groups = [item for item in story if isinstance(item, KeepTogether)]
    assert len(groups) == 3
    assert all(isinstance(item._content[0], Paragraph) for item in groups)
    destination = tmp_path / "case-pagination.pdf"
    AcademicDocument(str(destination)).multiBuild(story)
    pages = [page.extract_text() for page in PdfReader(str(destination)).pages]
    assert "Caso alpha" not in pages[0]
    for case in ("alpha", "beta", "gamma"):
        page = next(page for page in pages if f"Caso {case}" in page)
        assert f"Contexto registrado de {case}" in page and f"Resultados de {case}" in page
        assert "medicion 0" in page
