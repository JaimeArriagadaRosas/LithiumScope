"""Atomic human-readable workbooks; technical tables and hashes stay unchanged."""
from __future__ import annotations

import csv
from hashlib import sha256
from os.path import commonpath
from pathlib import Path
import re
from uuid import uuid4

import pandas as pd
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from lithiumscope.core.reproducibility.hashing import file_sha256

EXCEL_ROWS = 1_048_576
EXCEL_COLUMNS = 16_384
TEXT_LIMIT = 32_767

# Canonical labels are kept in the data sheets. Definitions belong to the dictionary.
FIELDS = {
    "algorithm": ("Algoritmo utilizado", "—"), "base_algorithm": ("Familia del algoritmo", "—"),
    "variant_id": ("Identificador de la variante evaluada", "—"), "fold": ("Partición de validación", "—"),
    "outer_fold": ("Partición exterior de validación", "—"), "inner_fold": ("Partición interior de validación", "—"),
    "rmse": ("Raíz del error cuadrático medio", "ppm (M1)"), "mae": ("Error absoluto medio", "ppm (M1)"),
    "r2": ("Coeficiente de determinación", "1"), "bias": ("Sesgo medio de predicción", "ppm (M1)"),
    "median_ae": ("Mediana del error absoluto", "ppm (M1)"), "p90_ae": ("Percentil 90 del error absoluto", "ppm (M1)"),
    "roc_auc": ("Área bajo la curva ROC", "1"), "average_precision": ("Precisión promedio de la curva precisión-recall", "1"),
    "balanced_accuracy": ("Promedio de sensibilidad y especificidad", "1"), "accuracy": ("Proporción de clasificaciones correctas", "1"),
    "f1": ("Media armónica de precisión y sensibilidad", "1"), "precision": ("Proporción de positivos predichos que son positivos reales", "1"),
    "recall": ("Proporción de positivos reales detectados", "1"), "brier": ("Error cuadrático de probabilidades de clasificación", "1"),
    "n_train": ("Número de muestras de entrenamiento antes de selección", "muestras"), "n_train_retained": ("Muestras conservadas para el ajuste", "muestras"),
    "train_retained": ("Muestras conservadas para el ajuste", "muestras"), "n_test": ("Número de muestras de evaluación", "muestras"),
    "test_rows": ("Número de muestras de evaluación", "muestras"), "rows": ("Número de filas", "filas"),
    "columns": ("Número de columnas", "columnas"), "row_index": ("Índice original de la observación", "—"),
    "row_position": ("Posición de la observación en la población", "—"), "row_id": ("Identidad de la observación", "—"),
    "sample_id": ("Identificador de muestra", "—"), "source_dataset": ("Dataset de procedencia", "—"),
    "source_sample": ("Identificación de la muestra en la fuente", "—"), "source_publication": ("Referencia bibliográfica de procedencia", "—"),
    "spatial_group": ("Grupo espacial asignado a la muestra", "—"), "group": ("Grupo de observaciones", "—"),
    "rock_type": ("Clasificación litológica", "—"), "li_icpms": ("Concentración de litio medida por ICP-MS", "ppm"),
    "li_ppm": ("Concentración de litio", "ppm"), "li_icpms_real": ("Concentración observada de litio", "ppm"),
    "li_icpms_predicted": ("Concentración estimada de litio", "ppm"), "prospectivity_score": ("Puntuación de prospectividad del clasificador", "1"),
    "y_true": ("Etiqueta de clase observada", "—"), "predicted_class_0_5": ("Clase predicha usando umbral 0,5", "—"),
    "label_threshold_ppm": ("Umbral de concentración para definir la clase positiva", "ppm"), "longitude": ("Longitud geográfica", "grados"),
    "latitude": ("Latitud geográfica", "grados"), "treatment": ("Tratamiento de datos evaluado", "—"),
    "retained": ("Indica si la fila se conservó", "—"), "reason": ("Motivo registrado de la decisión", "—"),
    "stage": ("Etapa del procedimiento", "—"), "status": ("Estado registrado", "—"),
    "state": ("Estado registrado", "—"), "path": ("Ruta del archivo o recurso", "—"),
    "sha256": ("Huella SHA-256 del archivo", "—"), "size_bytes": ("Tamaño del archivo", "bytes"),
    "mtime_ns": ("Fecha de modificación en nanosegundos Unix", "ns"), "hash_state": ("Estado de verificación de la huella", "—"),
    "tracked": ("Indica si Git registra el archivo", "—"), "retention": ("Clasificación de conservación", "—"),
    "privacy_state": ("Estado de revisión de privacidad", "—"), "parameter": ("Nombre del hiperparámetro", "—"),
    "value_json": ("Valor original del hiperparámetro serializado como JSON", "—"), "outcome": ("Resultado de la prueba", "—"),
    "duration_seconds": ("Duración de la operación", "s"), "missing_count": ("Cantidad de valores faltantes", "filas"),
    "missing_fraction": ("Fracción de valores faltantes", "1"), "feature": ("Nombre del predictor", "—"),
    "variable": ("Nombre de la variable", "—"), "row_label": ("Etiqueta original de la fila", "—"),
    "sheet": ("Nombre de la hoja del libro", "—"), "table": ("Nombre lógico de la tabla", "—"),
    "archivo": ("Archivo técnico de origen, ruta relativa", "—"), "hoja": ("Hoja del libro correspondiente", "—"),
    "test": ("Identificador de la prueba", "—"), "module": ("Módulo de la prueba", "—"),
    "phase": ("Fase de recopilación o ejecución", "—"), "seconds": ("Duración medida", "s"),
    "criterion": ("Identificador del criterio evaluado", "—"), "actual": ("Valor observado de la variable objetivo", "según objetivo"),
    "truth": ("Valor observado de la variable objetivo", "según objetivo"), "prediction": ("Predicción de la variable objetivo", "según objetivo"),
}

def _sheet_name(raw: str) -> str:
    name = re.sub(r"[\[\]:*?/\\]", "_", str(raw)).strip("'")[:31].strip("'")
    return name or "Sheet"

def _definition(column):
    key = str(column).casefold()
    if key in FIELDS:
        return (*FIELDS[key], "documentada")
    for suffix, label in (("_mean", "Promedio"), ("_std", "Desviación estándar"),
                          ("_median", "Mediana"), ("_min", "Mínimo"), ("_max", "Máximo")):
        base = key.removesuffix(suffix)
        if base != key and base in FIELDS:
            description, unit = FIELDS[base]
            return (f"{label}: {description}", unit, "documentada")
    if key.endswith("_ppm"):
        return (str(column).replace("_", " ") + " (concentración)", "ppm", "unidad explícita")
    if key.endswith("_pct"):
        return (str(column).replace("_", " "), "%", "unidad explícita")
    return (str(column).replace("_", " "), "no declarada", "definición específica pendiente")

def _normalize_frame(frame):
    if not isinstance(frame, pd.DataFrame):
        raise TypeError("Workbook sheets must be DataFrames")
    if isinstance(frame.columns, pd.MultiIndex):
        raise ValueError("Flatten multi-level headers in the producer first")
    frame = frame.copy()
    originals = [str(c) for c in frame.columns]
    previous = frame.attrs.get("source_columns", {})
    bases = [c.strip() for c in originals]
    bases = [("row_label" if not c or c.startswith("Unnamed:") else c) for c in bases]
    labels, used = [], set()
    for i, base in enumerate(bases, 1):
        label = base
        if label in used:
            label = f"{base}__col_{i}"
            while label in used or label in bases:
                label += "_"
        labels.append(label)
        used.add(label)
    frame.columns = labels
    frame.attrs["source_columns"] = {label: previous.get(original, original)
                                      for label, original in zip(labels, originals, strict=True)}
    if not labels:
        frame = pd.DataFrame({"estado_tabla": ["Sin columnas en la fuente"]})
    return frame

def _prepare(sheets, include_index, include_dictionary):
    if not sheets:
        raise ValueError("A workbook requires at least one table")
    normalized, used, index, definitions = {}, set(), [], []
    reserved = ({"index"} if include_index else set()) | ({"diccionario"} if include_dictionary else set())
    for raw_name, frame in sheets.items():
        name = _sheet_name(raw_name)
        if name.casefold() in used or name.casefold() in reserved:
            raise ValueError(f"Duplicate or reserved workbook sheet name: {name}")
        original_rows, original_columns = len(frame), len(frame.columns)
        frame = _normalize_frame(frame)
        used.add(name.casefold())
        normalized[name] = frame
        index.append({"sheet": name, "table": str(raw_name), "rows": original_rows,
                      "columns": original_columns})
        for position, (column, dtype) in enumerate(frame.dtypes.items(), 1):
            original = frame.attrs.get("source_columns", {}).get(column, column)
            description, unit, state = _definition(original.strip())
            definitions.append({"hoja": name, "columna": column, "descripcion": description,
                                "unidad": unit, "tipo_origen": str(dtype), "estado_definicion": state,
                                "columna_origen": original, "posicion_origen": position})
    if include_index:
        normalized = {"index": pd.DataFrame(index), **normalized}
    if include_dictionary:
        normalized["Diccionario"] = pd.DataFrame(definitions)
    for name, frame in normalized.items():
        if len(frame) + 1 > EXCEL_ROWS or len(frame.columns) > EXCEL_COLUMNS:
            raise ValueError(f"Excel limits exceeded in {name}; retain machine-readable source")
    return normalized


def _excel_value(value):
    # Excel cannot exactly store long integers or text above its cell limit.
    from numbers import Integral
    if isinstance(value, Integral) and not isinstance(value, bool) and abs(value) >= 10**15:
        return str(value)
    if isinstance(value, (list, tuple, dict, set)):
        value = str(value)
    if isinstance(value, str) and (len(value) > TEXT_LIMIT or ILLEGAL_CHARACTERS_RE.search(value)):
        raise ValueError("Excel text limit or illegal control character; original table retained")
    return value


def _style_sheet(worksheet):
    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    header_fill = PatternFill("solid", fgColor="285F48")
    stripe_fill = PatternFill("solid", fgColor="EDF5EF")
    header_font = Font(bold=True, color="FFFFFF")
    widths = {}
    for row in worksheet.iter_rows():
        for cell in row:
            # Treat formula-like and error-like source strings as data.
            if cell.data_type in {"f", "e"}:
                cell.data_type = "s"
            if cell.row == 1:
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = Alignment(vertical="center", wrap_text=True)
            elif cell.row % 2 == 0:
                cell.fill = stripe_fill
            if cell.data_type == "n" and isinstance(cell.value, float):
                cell.number_format = "0.000000E+00" if 0 < abs(cell.value) < 1e-6 else "0.######"
            size = len(str(cell.value)) if cell.value is not None else 0
            widths[cell.column] = min(45, max(widths.get(cell.column, 10), size + 2))
    worksheet.row_dimensions[1].height = 30
    for i, width in widths.items():
        worksheet.column_dimensions[get_column_letter(i)].width = width


def export_workbook(path: Path, sheets: dict[str, pd.DataFrame], *, include_index: bool = False,
                    include_dictionary: bool = True) -> Path:
    """Publish complete XLSX atomically; no partial overwrite or silent truncation."""
    path = Path(path)
    normalized = _prepare(sheets, include_index, include_dictionary)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.stem}.{uuid4().hex}.xlsx")
    try:
        with pd.ExcelWriter(temporary, engine="openpyxl") as writer:
            for name, frame in normalized.items():
                data = frame.apply(lambda column: column.map(_excel_value))
                data.to_excel(writer, sheet_name=name, index=False)
                _style_sheet(writer.book[name])
            if include_index:
                index_sheet = writer.book["index"]
                for cell in index_sheet["A"][1:]:
                    if cell.value in writer.book.sheetnames:
                        cell.hyperlink = "#'" + cell.value.replace("'", "''") + "'!A1"
                        cell.font = Font(color="285F48", underline="single", bold=True)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return path


def _csv_frame(path):
    """Read CSV with literal identifiers and validate the physical column count."""
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        header = next(reader, [])
        if not header:
            return pd.DataFrame()
        records = []
        for record in reader:
            if len(record) != len(header):
                raise ValueError(f"Malformed CSV row in {path}: {reader.line_num}")
            records.append(record)
    frame = _normalize_frame(pd.DataFrame(records, columns=header))
    for name in frame:
        key = name.casefold()
        if (key.startswith("row_label") or key in {"sample", "group", "mtime_ns"} or
                re.search(r"(^id$|_id$|^id_|index|sha256|sample|code|path|source|publication)", key)):
            continue
        values = frame[name]
        present = values[values.ne("")]
        # Preserve leading zeros, long integers, literal NA, mixed text and identifiers.
        if len(present) and present.str.fullmatch(r"[+-]?(?:0|[1-9]\d*)(?:\.\d+)?(?:[eE][+-]?\d+)?").all():
            if not present.str.fullmatch(r"[+-]?\d{16,}").any():
                numeric = pd.to_numeric(values.where(values.ne("")), errors="coerce")
                if numeric.loc[present.index].notna().all() and not numeric.isin([float("inf"), -float("inf")]).any():
                    frame[name] = numeric
    return frame


def csv_sheets(paths, *, existing=None, strict=True):
    """Collect tables with deterministic, collision-safe sheet names."""
    sheets = dict(existing or {})
    used = {_sheet_name(k).casefold() for k in sheets} | {"index", "diccionario", "fuentes", "omisiones"}
    paths = sorted(map(Path, paths))
    source_root = Path(commonpath([p.resolve().parent for p in paths])) if paths else None
    sources, omitted = [], []
    for path in paths:
        relative = path.resolve().relative_to(source_root).as_posix()
        raw = path.stem
        name = _sheet_name(raw)
        if name.casefold() in used:
            token = sha256(relative.encode("utf-8")).hexdigest()[:8]
            name = _sheet_name(raw[:22] + "_" + token)
        if name.casefold() in used:
            raise ValueError(f"Repeated spreadsheet source: {path}")
        try:
            digest = file_sha256(path)
            frame = _csv_frame(path)
            if len(frame) + 1 > EXCEL_ROWS or len(frame.columns) > EXCEL_COLUMNS:
                raise ValueError("Excel dimensions exceeded")
            for column in frame:
                frame[column].map(_excel_value)
            if file_sha256(path) != digest:
                raise ValueError(f"Source changed during export: {path}")
        except (OSError, ValueError, TypeError, csv.Error) as exc:
            if strict:
                raise
            omitted.append({"archivo": relative, "reason": str(exc)})
            continue
        sheets[name] = frame
        sources.append({"hoja": name, "archivo": relative, "sha256": digest})
        used.add(name.casefold())
    if sources:
        sheets["Fuentes"] = pd.DataFrame(sources)
    if omitted:
        sheets["Omisiones"] = pd.DataFrame(omitted)
    return sheets


def export_csv_workbook(path, sources, *, existing=None, strict=True):
    return export_workbook(path, csv_sheets(sources, existing=existing, strict=strict), include_index=True)
