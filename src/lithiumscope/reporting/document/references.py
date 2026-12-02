"""References for sources actually used by the report."""
from lithiumscope.reporting.rendering.primitives import paragraph


def build_references(context, styles):
    result = [paragraph("Referencias bibliogr\u00e1ficas", styles["LS_H1"]),
              paragraph("Esta secci\u00f3n re\u00fane las fuentes identificadas en la ejecuci\u00f3n. "
                        "Las tablas de elaboraci\u00f3n propia declaran su procedencia en cada bloque.",
                        styles["LS_Body"])]
    entries = []
    source = (context.input_info or {}).get("demonstration", {})
    if source.get("source_repository") == "siwill22/andes_paleoelevation":
        commit = source.get("source_commit")
        if commit and len(commit) == 40 and all(c in "0123456789abcdef" for c in commit):
            entries.append("siwill22. (s. f.). Andes paleoelevation [Repositorio de datos]. "
                           f"GitHub. https://github.com/siwill22/andes_paleoelevation/tree/{commit}")
    if context.mode == "demonstration" or context.model_2_identity.get("bands"):
        entries.append("European Space Agency. (s. f.). Sentinel-2. "
                       "https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-2")
    evidence = context.runtime.get("model_selection_evidence", {})
    if evidence.get("oasis_m1"):
        entries.append("Alarc\u00f3n Arias, M. M., & Saud Rauld, S. N. (2026). "
                       "Predicci\u00f3n de concentraciones de litio mediante modelos de aprendizaje autom\u00e1tico "
                       "aplicados a datos geoqu\u00edmicos y geoespaciales [Memoria acad\u00e9mica].")
    if not entries:
        result.append(paragraph("No se identificaron fuentes bibliogr\u00e1ficas adicionales en los artefactos proporcionados.", styles["LS_Body"]))
    result.extend(paragraph(entry, styles["LS_Reference"]) for entry in sorted(entries, key=str.casefold))
    return result
