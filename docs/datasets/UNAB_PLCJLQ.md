# UNAB PLCJLQ - química e isótopos

**Estado:** excluido por ausencia de etiqueta Li, con evidencia local de auditoría.

## Identidad y composición

Dataverse UNAB, DOI https://doi.org/10.60483/UNAB/PLCJLQ. Tabla Table_S01-Chemical&SrNd_Analyses.tab, archivo 592. La revisión del 30/10 inspeccionó la API pública y detectó 23 columnas de muestras con coordenadas y parámetros geoquímicos transpuestos. El Li no está presente como analito. La orientación transpuesta implica que columnas de muestra no equivalen a 23 predictores.

## Utilidad y decisión

Puede aportar información química e isotópica de contexto, pero no objetivo de regresión ni etiqueta de clasificación. Estado EXCLUDED_NO_LITHIUM_LABEL; no se admitió ni se evaluó precisión externa. El original no se localizó en este clon; se conserva el resumen JSON que identifica archivo, esquema, URL y hash histórico.
## Evidencia de auditoría recuperada

| Campo | Valor |
| --- | --- |
| source | https://doi.org/10.60483/UNAB/PLCJLQ |
| accessed_utc | 2026-10-31T00:55:51.422161+00:00 |
| raw_sha256 | 7958158561a32c445ad61c63e5c205713ac48dea314ceac72b3174bb0ba741c2 |
| source_filename | Table_S01-Chemical&SrNd_Analyses.tab |
| shape_as_published | [84, 24] |
| has_coordinates | True |
| has_lithium_analyte | False |
| sample_columns | 23 |
| status | EXCLUDED_NO_LITHIUM_LABEL |
| independent_model_2_labels_accepted | 0 |
| note | External chemistry alone does not validate lithium prediction without measured Li and source-overlap audit. |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| results/packaging/historical/model_2/data_research/scientific_lab/results/scientific_simulations/external_geochemistry_audit/unab_chemistry_review.json | 603 | 1167c802174180d4407a024d0e381cd90442e21ae4e25eb4089418cc4409ad42 |

## Registros históricos recuperados

- [GEOCHEMICAL_EVIDENCE_SOURCES.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOCHEMICAL_EVIDENCE_SOURCES.md)
