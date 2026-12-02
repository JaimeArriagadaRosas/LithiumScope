"""Bibliography of the prediction inputs and the project itself."""
import re

from lithiumscope.reporting.rendering.primitives import paragraph


def build_references(context, styles):
    result = [paragraph("Referencias bibliográficas", styles["LS_H1"]),
              paragraph("Se identifican las fuentes de los datos y del software utilizados en la predicción. Las tablas y figuras de elaboración propia indican su procedencia en cada bloque.", styles["LS_Body"])]
    entries = []
    source = (context.input_info or {}).get("demonstration", context.input_info or {})
    repository = source.get("source_repository")
    name = source.get("source_name")
    if isinstance(repository, str) and re.fullmatch(r"[\w.-]+/[\w.-]+", repository):
        owner, project = repository.split("/")
        commit = source.get("source_commit")
        link = f"https://github.com/{repository}"
        if isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit):
            link = f"{link}/tree/{commit}"
        title = "Andes paleoelevation" if repository == "siwill22/andes_paleoelevation" else project
        entry = f"{owner}. (s. f.). {title} [Repositorio de datos]. GitHub. {link}"
        if name:
            entry += f". Fuente identificada en la ejecución: {name}."
        if source.get("source_path"):
            entry += f" Archivo de origen: {source['source_path']}."
        entries.append(entry)
    elif name:
        entries.append(f"{name}. [Fuente de datos identificada en la ejecución; referencia bibliográfica completa no registrada].")
    if context.model_2_identity.get("bands") or "sentinel_scene_id" in context.model_2_predictions.columns:
        entries.append("European Space Agency. (s. f.). Sentinel-2. "
                       "https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-2")
    link = "https://github.com/JaimeArriagadaRosas/LithiumScope"
    commit = context.runtime.get("git_commit")
    if isinstance(commit, str) and re.fullmatch(r"[0-9a-f]{40}", commit):
        link = f"{link}/tree/{commit}"
    entries.append(f"LithiumScope. (s. f.). LithiumScope [Software y repositorio de código]. GitHub. {link}")
    result.extend(paragraph(entry, styles["LS_Reference"]) for entry in sorted(entries, key=str.casefold))
    return result
