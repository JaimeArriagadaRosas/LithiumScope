"""Render APA 7 references from the recorded input and model identities."""
import re
from urllib.parse import quote

from lithiumscope.reporting.document.source_catalog import CATALOG, Reference, training_references
from lithiumscope.reporting.rendering.primitives import AcademicParagraph, paragraph


def _inputs(context):
    info = context.input_info or {}
    return info.get("demonstration", info)


def _repository_reference(source):
    repository = source.get("source_repository")
    if not isinstance(repository, str) or not re.fullmatch(r"[\w.-]+/[\w.-]+", repository):
        return None
    owner, project = repository.split("/")
    link = f"https://github.com/{repository}"
    commit = source.get("source_commit")
    path = source.get("source_path")
    if isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit):
        link = f"{link}/blob/{commit}/{quote(path, safe='/')}" if isinstance(path, str) and path else f"{link}/tree/{commit}"
    title = path if isinstance(path, str) and path else project
    return Reference(owner, "s. f.", title, link, "Conjunto de datos", "GitHub")


def collect_references(context):
    entries = []
    source = _inputs(context)
    mirror = _repository_reference(source)
    if mirror:
        entries.append(mirror)
    if (source.get("source_repository") == "siwill22/andes_paleoelevation"
            and str(source.get("source_name", "")).startswith("Castro et al. 2021")):
        entries.append(CATALOG["castro_article"])
    for group in ("model_1", "model_2"):
        entries.extend(training_references(group, getattr(context, f"{group}_identity", {})))
    if context.model_2_identity.get("bands") or "sentinel_scene_id" in context.model_2_predictions.columns:
        entries.extend((CATALOG["sentinel2"], CATALOG["earth_search"]))
    link = "https://github.com/JaimeArriagadaRosas/LithiumScope"
    commit = context.runtime.get("git_commit")
    if isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit):
        link = f"{link}/tree/{commit}"
    entries.append(Reference("Arriagada Rosas, J.", "s. f.", "LithiumScope", link, "Software", "GitHub", short_author="Arriagada Rosas"))
    return sorted(set(entries), key=lambda item: (item.author.casefold(), item.year, item.title.casefold()))


def training_source_paragraphs(context):
    for group, label in (("model_1", "M1"), ("model_2", "M2")):
        identity = getattr(context, f"{group}_identity", {})
        if not identity:
            continue
        refs = training_references(group, identity)
        if refs:
            citations = "; ".join(ref.citation() for ref in sorted(refs, key=lambda ref: ref.author.casefold()))
            yield f"El entrenamiento de {label} utiliz\u00f3 las fuentes de datos identificadas ({citations})."
        else:
            yield f"La procedencia bibliográfica del dataset de entrenamiento de {label} no consta en la identidad registrada."
    source = _inputs(context)
    if (source.get("source_repository") == "siwill22/andes_paleoelevation"
            and str(source.get("source_name", "")).startswith("Castro et al. 2021")):
        yield "Los casos de evaluación derivan de Castro et al. (2021), mediante la copia versionada de Andes paleoelevation (siwill22, s. f.)."
    elif (mirror := _repository_reference(source)):
        yield f"Los datos de entrada proceden del repositorio identificado ({mirror.citation()})."
    if context.model_2_identity.get("bands") or "sentinel_scene_id" in context.model_2_predictions.columns:
        yield "La fuente de imágenes es Sentinel-2 (European Space Agency, s. f.), con acceso al catálogo Earth Search (Element 84, s. f.)."
    yield "Las predicciones y el informe se producen con el software LithiumScope (Arriagada Rosas, s. f.)."


def build_references(context, styles):
    result = [
        paragraph("Referencias bibliogr\u00e1ficas", styles["LS_H1"]),
        paragraph(
            "Se presentan las fuentes bibliogr\u00e1ficas de los datos empleados en el entrenamiento "
            "de los modelos y en la evaluaci\u00f3n predictiva, junto con la referencia del software "
            "utilizado. Las referencias distinguen las publicaciones originales de las copias y "
            "los cat\u00e1logos de datos consultados.",
            styles["LS_Body"],
        ),
    ]
    # Reference entries use their own escaped markup; the prose punctuation
    # normalizer must never modify bibliographic titles or author-date syntax.
    result.extend(AcademicParagraph(ref.markup(), styles["LS_Reference"]) for ref in collect_references(context))
    return result
