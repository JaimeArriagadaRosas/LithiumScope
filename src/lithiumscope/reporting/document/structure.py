"""Compose academic sections from existing scientific report builders."""
from __future__ import annotations

import re
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, Spacer, Table

from lithiumscope.reporting.document.numbering import Numbering
from lithiumscope.reporting.document.evidence_pagination import keep_evidence_openings
from lithiumscope.reporting.rendering.primitives import paragraph
from lithiumscope.reporting.rendering.styles import LINE

INTRODUCTIONS = {
    "Análisis espacial y predictivo": "El análisis reúne la distribución geográfica, las estimaciones de concentración y las puntuaciones espaciales para caracterizar los sectores evaluados.",
    "Trazabilidad y procedencia": "Los resultados de la demostraci\u00f3n dependen de las versiones concretas de los modelos y de las entradas disponibles. Los identificadores, hashes y diagn\u00f3sticos permiten separar los resultados de esta ejecuci\u00f3n de los de otros entrenamientos y comprobar qu\u00e9 informaci\u00f3n se utiliz\u00f3 realmente.",
    "Anexos": "La evidencia complementaria permite examinar la selecci\u00f3n cient\u00edfica de los modelos, las representaciones gr\u00e1ficas y los resultados individuales. Las m\u00e9tricas de entrenamiento se mantienen diferenciadas de las predicciones de la demostraci\u00f3n; sus poblaciones y protocolos pueden ser distintos.",

    "Trazabilidad de modelos": "La trazabilidad vincula las salidas evaluadas con los artefactos de entrenamiento y la revisión del software que los ejecutó.",
    "Procedencia y cobertura de datos": "La procedencia y la cobertura de las entradas delimitan las condiciones en las que se obtuvieron las predicciones.",
    "Diagnosticos de aplicabilidad": "Se distinguen las alertas marginales, los diagnósticos finales y los datos ausentes para valorar las limitaciones de las salidas.",
    "Metricas externas": "Los resultados de esta ejecución se examinan por separado para no confundir errores de regresión y métricas de clasificación.",
    "Resultados del Modelo 1": "El Modelo 1 estima la concentración de litio. Los indicadores siguientes describen el error y el desempeño de las estimaciones disponibles.",
    "Resultados del Modelo 2": "El Modelo 2 entrega una puntuación de prioridad exploratoria. Su evaluación distingue la discriminación del comportamiento al umbral operativo.",
    "Correlaciones y concordancia": "Las salidas de los modelos se contrastan exclusivamente en casos comparables para estudiar asociaciones, acuerdos y discrepancias.",
    "Distribucion de concordancia": "La distribución agrupa las salidas según la concordancia de ambos modelos y conserva los desacuerdos como parte de la evidencia.",
    "Auditoria de independencia": "La auditoría examina coincidencias entre las poblaciones conocidas y los casos de evaluación; no sustituye una validación independiente.",
    "Resumen de casos": "El resumen reúne las predicciones disponibles por identidad de caso y permite reconocer diferencias antes de estudiar cada caso.",
    "Interpretacion caso por caso": "El detalle por caso conserva las salidas individuales, su aplicabilidad y la lectura integrada cuando está disponible.",
    "Resultado espacial e interpretacion general": "La interpretación espacial contextualiza las predicciones en los sitios evaluados y distingue los resultados de las condiciones de adquisición.",
    "Interpretación científica integrada": "La interpretación reúne las salidas ya calculadas y sus restricciones sin convertir la prospectividad en una concentración.",
    "Graficas": "Las representaciones visuales complementan las métricas con patrones de asociación, error y aplicabilidad observados en los casos.",
    "Decisión integrada: de candidatos a una prioridad": "La priorización interpreta las salidas disponibles de ambos modelos sin modificar sus estimadores.",
}


def heading_text(value):
    return re.sub(r"^(?:\d+(?:\.\d+)*\.?|[A-E]\.)\s+", "", value).strip()


def flattened(items):
    # Older builders group whole sections; paragraph and evidence blocks are
    # kept together separately, avoiding oversized unsplittable sections.
    for item in items:
        if isinstance(item, KeepTogether):
            yield from flattened(item._content)
        elif not isinstance(item, (Spacer, PageBreak)):
            yield item


def prose(item):
    return isinstance(item, Paragraph) and item.style.name not in {"LS_H1","LS_H2","LS_H3","LS_Title","LS_Subtitle"}


def introductory(title, next_item):
    if title in INTRODUCTIONS:
        return INTRODUCTIONS[title]
    if title.startswith("Caso "):
        return "Se examinan las predicciones y las condiciones de aplicabilidad de este caso, sin sustituir los resultados ausentes."
    if title.startswith("Etapa 1"):
        return "La primera etapa ordena las estimaciones del M1 conforme a la regla de preselección y a las condiciones de aplicabilidad."
    if title.startswith("Etapa 2"):
        return "El M2 compara la evidencia espectral de los casos preseleccionados. El score permite establecer una prioridad relativa bajo las condiciones registradas; no mide concentraci\u00f3n de litio ni confirma un yacimiento."
    if isinstance(next_item, Table) and getattr(next_item, "academic_explanation", None):
        return "Se presentan los registros de " + next_item.academic_title.lower() + " para contextualizar las condiciones de evaluaci\u00f3n."
    if title.startswith("Anexo"):
        return "Se reúne la evidencia científica complementaria asociada con las identidades de los modelos utilizados."
    return "Se documentan los resultados disponibles de " + title[:1].lower() + title[1:] + ", distinguiendo las observaciones de sus limitaciones."


def numbered_block(item, counter, styles):
    figure = getattr(item, "academic_figure", None)
    if figure:
        title, explanation, source = figure
        label = counter.item("figure")
    elif isinstance(item, Table):
        title = item.academic_title
        explanation = item.academic_explanation
        source = item.academic_source
        label = counter.item("table")
    else:
        raise ValueError("Unannotated evidence block")
    if not title or not explanation or not source:
        raise ValueError("Evidence requires descriptive title, source and explanation")
    caption = paragraph(f"{label}. {title}", styles["LS_Caption"])
    caption.keepWithNext = True
    caption.academic_index = ("FigureEntry" if figure else "TableEntry", f"{label}. {title}")
    note = paragraph(f"Fuente: {source}", styles["LS_Caption"])
    follow = paragraph(f"La {label} presenta {title[:1].lower() + title[1:]}. {explanation}", styles["LS_Body"])
    if figure:
        if hasattr(item, "hAlign"):
            item.hAlign = "CENTER"
        # Images and notes remain a visual unit; long tables can repeat headers.
        return [Spacer(1,LINE), KeepTogether([caption,item,note]), Spacer(1,LINE),follow]
    return [Spacer(1,LINE), caption, item, note, Spacer(1,LINE), follow]


def compose(items, styles):
    items = list(flattened(items))
    out = []
    counter = Numbering()
    for i, item in enumerate(items):
        if isinstance(item, Paragraph):
            name = item.style.name
            if name in {"LS_Title","LS_Subtitle"}:
                continue  # the cover owns the original title and identifiers
            if name in {"LS_H1","LS_H2","LS_H3"}:
                level = int(name[-1])
                title = heading_text(item.getPlainText())
                nxt = items[i+1] if i+1<len(items) else None
                if level==1 and counter.section:
                    out.append(PageBreak())
                elif level>1:
                    out.append(Spacer(1,LINE))
                identifier = counter.heading(level)
                head = paragraph(f"{identifier}. {title}",item.style)
                intro = None if prose(nxt) else paragraph(introductory(title,nxt),styles["LS_Body"])
                out.append(head)
                if intro is not None:
                    out.append(intro)
                continue
        if isinstance(item,(Table,Image)):
            out.extend(numbered_block(item,counter,styles))
        else:
            out.append(item)
    return keep_evidence_openings(out)


def subsections(items, styles):
    """Nest existing scientific content without changing its values."""
    for item in flattened(items):
        if isinstance(item, Paragraph):
            name = item.style.name
            if name in {"LS_H1", "LS_H2", "LS_H3"}:
                level = int(name[-1]) + 1
                style = styles[f"LS_H{level}"] if level <= 3 else styles["LS_Body"]
                yield paragraph(heading_text(item.getPlainText()), style)
                continue
        yield item


def primary_groups(items):
    groups = []
    for item in flattened(items):
        if isinstance(item, Paragraph) and item.style.name == "LS_H1":
            groups.append([item])
        elif groups:
            groups[-1].append(item)
        else:
            raise ValueError("Performance content must follow a primary heading")
    return groups
