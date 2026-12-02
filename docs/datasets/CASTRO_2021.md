# Castro 2021 - demostración integrada

**Estado:** demostración integrada conocida durante desarrollo; no holdout ciego.

## Identificación

Castro et al. (2021), *Secular variations of magma source compositions in the North Patagonian batholith from the Jurassic to Tertiary: Was mélange melting involved?*, https://doi.org/10.1130/GES02338.1. Fuente https://github.com/siwill22/andes_paleoelevation, commit cc00b161ace1be8bd9ed46d306a8ac3b2dc39ecc, datafiles/geoch_Castro++2021.csv. MIT registrado para el repositorio; verificar derechos del dataset subyacente antes de redistribuir.

## Composición y uso

Diez casos con case_id, muestra, química, coordenadas, contexto y Li observado. Parches asociados dinámicamente a coordenadas. El Li observado solo se emplea retrospectivamente, no como predictor. Se empareja por case_id, no por orden de archivo.

Se utilizó para comprobación de inferencia, reporte, ranking y regresión. La auditoría de coincidencias no convierte estos casos en prueba independiente. Diez casos no permiten estimar generalización; mantener su linaje y su condición de referencia conocida.
Lectura: examples/integrated_demo/cases.csv; codificación utf-8-sig.

## Distribución descriptiva de litio

| Estadístico | Valor |
| --- | --- |
| Campo | Li_icpms |
| Filas | 10 |
| Numéricos finitos | 10 |
| Positivos | 10 |
| Cero | 0 |
| Negativos | 0 |
| Media | 14.1518 |
| SD muestral | 7.75928 |
| Mínimo | 2.29 |
| Q25 | 8.75025 |
| Mediana | 14.511 |
| Q75 | 18.5732 |
| Q95 | 25.531 |
| Máximo | 28.191 |

| Intervalo (ppm) | Filas |
| --- | --- |
| (-inf, 0.0] | 0 |
| (0.0, 5.0] | 1 |
| (5.0, 10.0] | 3 |
| (10.0, 20.0] | 4 |
| (20.0, 40.0] | 2 |
| (40.0, 60.0] | 0 |
| (60.0, 80.0] | 0 |
| (80.0, 100.0] | 0 |
| (100.0, 696.0] | 0 |
| (696.0, inf] | 0 |

Se resume el campo leído; no es una población admitida por ese solo hecho.

## Diccionario y perfil de variables — casos versionados

Lectura descriptiva local: 10 filas y 37 columnas. Presentes/ausentes según lector; numéricos finitos por coerción estricta, sin imputación ni sustitución de censura. Un texto censurado puede estar presente pero no ser numérico. Las unidades nominales no certifican el método de cada fila.

| Variable | Papel / unidad | Tipo leído | Presentes | Ausentes | Num. finitos | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| case_id | Identidad / procedencia / partición | str | 10 | 0 | 0 | — | — | — |
| Sample | Identidad / procedencia / partición | str | 10 | 0 | 0 | — | — | — |
| Rock_type | Contexto categórico geológico | str | 10 | 0 | 0 | — | — | — |
| SiO2 | Componente mayor / volátil (% masa; verificar base) | float64 | 10 | 0 | 10 | 47.8 | 57.735 | 72.12 |
| TiO2 | Componente mayor / volátil (% masa; verificar base) | float64 | 10 | 0 | 10 | 0.29 | 0.87 | 1.29 |
| Al2O3 | Componente mayor / volátil (% masa; verificar base) | float64 | 10 | 0 | 10 | 14.63 | 17.35 | 20.5 |
| Fe2O3 | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 10 | 0 | — | — | — |
| MnO | Componente mayor / volátil (% masa; verificar base) | float64 | 10 | 0 | 10 | 0.04 | 0.135 | 0.21 |
| MgO | Componente mayor / volátil (% masa; verificar base) | float64 | 10 | 0 | 10 | 0.61 | 3.26 | 5.96 |
| CaO | Componente mayor / volátil (% masa; verificar base) | float64 | 10 | 0 | 10 | 2.41 | 6.38 | 10.58 |
| Na2O | Componente mayor / volátil (% masa; verificar base) | float64 | 10 | 0 | 10 | 2.49 | 3.515 | 4.31 |
| K2O | Componente mayor / volátil (% masa; verificar base) | float64 | 10 | 0 | 10 | 0.04 | 1.555 | 3.63 |
| P2O5 | Componente mayor / volátil (% masa; verificar base) | float64 | 10 | 0 | 10 | 0.07 | 0.185 | 0.29 |
| Th_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 10 | 0 | 10 | 0.117 | 3.3075 | 13.656 |
| U_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 10 | 0 | 10 | 0.036 | 0.715 | 2.686 |
| Rb_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 10 | 0 | 10 | 3.557 | 44.3245 | 130.445 |
| Cs_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 10 | 0 | 10 | 0.246 | 1.6935 | 7.317 |
| Nb_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 10 | 0 | 10 | 3.03 | 5.155 | 8.006 |
| Ta_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 10 | 0 | 10 | 0.239 | 0.9765 | 1.93 |
| Pb_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 10 | 0 | 10 | 2.583 | 7.0735 | 25.276 |
| Ba_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 10 | 0 | 10 | 48.357 | 309.076 | 512.345 |
| Sr_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 10 | 0 | 10 | 183.587 | 373.371 | 502.141 |
| Zr_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 10 | 0 | 10 | 7.3 | 157.95 | 313.1 |
| V_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 10 | 0 | 10 | 104.223 | 197.999 | 325.384 |
| Hf_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 10 | 0 | 10 | 0.05 | 0.7825 | 1.836 |
| Longitude (X) | Coordenada/intervalo (grados nominales) | float64 | 10 | 0 | 10 | -72.9488 | -72.3889 | -70.9013 |
| Latitude (Y) | Coordenada/intervalo (grados nominales) | float64 | 10 | 0 | 10 | -44.0199 | -43.7256 | -43.3314 |
| Longitude | Coordenada/intervalo (grados nominales) | float64 | 10 | 0 | 10 | -72.9488 | -72.3889 | -70.9013 |
| Latitude | Coordenada/intervalo (grados nominales) | float64 | 10 | 0 | 10 | -44.0199 | -43.7256 | -43.3314 |
| Age (Ma) | Edad/contexto; unidad según encabezado | float64 | 10 | 0 | 10 | 8 | 97.2 | 142.8 |
| Geologycal_age | Contexto categórico geológico | float64 | 0 | 10 | 0 | — | — | — |
| Sample_type | Contexto categórico geológico | float64 | 0 | 10 | 0 | — | — | — |
| Arc | Contexto categórico geológico | float64 | 0 | 10 | 0 | — | — | — |
| Domain | Contexto categórico geológico | float64 | 0 | 10 | 0 | — | — | — |
| Li_icpms | Objetivo/etiqueta Li (ppm) | float64 | 10 | 0 | 10 | 2.29 | 14.511 | 28.191 |
| source_dataset | Identidad / procedencia / partición | str | 10 | 0 | 0 | — | — | — |
| source_sample | Identidad / procedencia / partición | str | 10 | 0 | 0 | — | — | — |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| examples/integrated_demo/cases.csv | 3297 | 51b41d1f643ad7c0a05e64df6726a8f301169f4f03fdd9cad92604559842188a |

## Registros históricos recuperados

- [DATASETS_AND_FEATURES.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/data/DATASETS_AND_FEATURES.md)
- [M1_M2_DEMO_CANDIDATES_10_CASES_2026.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/integrated/M1_M2_DEMO_CANDIDATES_10_CASES_2026.md)
