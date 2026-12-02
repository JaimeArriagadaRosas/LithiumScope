# Meixner 2020 - litio e isótopos

**Estado:** descarte formal M1; fuente de contexto geoquímico, no nueva población M2.

## Contexto y decisión

Meixner et al. (2020), concentraciones e isótopos de Li de rocas de arco y retroarco andinos, https://doi.org/10.1007/s00126-019-00915-2. Se revisaron cuatro suplementos: metodología, muestras naturales, estándares/blanco y ensayos de lixiviación. Los ensayos en ng y patrones analíticos no son concentraciones de roca total.

La población de 89 análisis incluye siete repeticiones; el perfil primario conserva 82 filas, 80 Li positivos. Solo SiO2 entre 22 predictores canónicos; no hubo identidad verificada por sitio y sílice. El catálogo de retiro registra cierre de todos los usos considerados. No se atribuyen variables geoquímicas que los suplementos no contienen.
## Registro científico recuperado

[Lithium concentrations and isotope signatures...](https://doi.org/10.1007/s00126-019-00915-2),
Mineralium Deposita; [contexto CONICET](https://www.conicet.gov.ar/el-origen-del-litio/).
Fuente pertinente para origen del Li en Andes centrales.
- Clave meixner_2020. ESM1 DOCX: metodología/referencias; ESM2 XLS A1: muestras
  naturales, isótopos y concentraciones; ESM3 XLS A2: diez estándares y un blanco;
  ESM4 XLS A3: 14 ensayos de lixiviación (ng, no ppm). Cuatro originales
  inspeccionados y verificados por hash; no confundir masa/isótopo/estándar con
  objetivo de regresión. A1: 89 análisis, 7 repeticiones, 82 principales, 80
  Li positivo 5–159 ppm (mediana 24); 19 >40, 18 dentro de la cola académica.
  52 volcánicas, 16 sedimentarias, 12 metamórficas con Li. Solo SiO2 de los
  22 predictores químicos canónicos, 60 con coordenadas y SiO2.
- Uso: búsqueda de identidad no asistida por Li en 4765 filas y nueve
  particiones, cinco coincidencias de nombre, cero sitio+sílice. Tres
  históricas sin Li (32,19,16 ppm) no tienen identidad demostrada.
- Referencias auxiliares mencionadas en A1: Risse 2013; Lindsay 2001; Grocke
  2017; Rosner 2003; Egenhoff/Lucassen 2003; Kasemann 2000. No adquiridas como
  datasets separados ni afirmar que cada valor individual proceda de ellas.
- Calidad científica pertinente; baja suficiencia de predictores para M1.
  No aprobada para expansión directa. Licencia de suplementos por revisar.
- Evidencia model_1_meixner_identity_audit/20261126T202913_8686ac5d, manifiesto
  39b6218e257284b19061eb1ac9c2b65a65a29e555614f932a57d79c1d6fbd193, 4/4 salidas.
  Originales SHA256:
  - 126_2019_915_MOESM1_ESM.docx: 2070c8e531c40ef2816621e3d786e626c43a4c622d69344df50d12ac4a00272e
  - 126_2019_915_MOESM2_ESM.xls: ffb7171170cfb383bc47ccc4f86f6aa7f1197f08c9a4bcdfed9e65a14efffbe1
  - 126_2019_915_MOESM3_ESM.xls: 7e172ef76fb1387aa6a264ed9bce62b9a4f5e8c25a5f725c192e3b6bb195767d
  - 126_2019_915_MOESM4_ESM.xls: 155c7c5a44c090a0a99726c49cc247e60df551ad907296507a861e31ae557286

Procedencia: [M1_FUENTES_Y_CIERRE.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_FUENTES_Y_CIERRE.md). Las rutas del registro son históricas.

## Perfil EDA recuperado

Ejecución eda_20261128T111103_502197Z_24e2c3ae. Perfil persistido, no un nuevo ajuste. Conteos de la vista candidata, no del original completo.

| Variable | Papel | Presentes | Ausentes | Num. finitos | Mín. | Q25 | Mediana | Q75 | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| excel_row | Campo original; semántica según fuente | 82 | 0 | 82 | 13 | 35 | 64.5 | 89.75 | 121 |
| source_sample | Identidad / procedencia / partición | 82 | 0 | 0 | — | — | — | — | — |
| rock_section | Campo original; semántica según fuente | 82 | 0 | 0 | — | — | — | — | — |
| section_reference_hint | Identidad / procedencia / partición | 82 | 0 | 0 | — | — | — | — | — |
| repeat | Campo original; semántica según fuente | 82 | 0 | 82 | 0 | 0 | 0 | 0 | 0 |
| Latitude | Coordenada/intervalo (grados nominales) | 70 | 12 | 70 | -26.707 | -26.022 | -25.2992 | -23.2614 | -21.2869 |
| Longitude | Coordenada/intervalo (grados nominales) | 70 | 12 | 70 | -68.9833 | -67.4343 | -67.3019 | -66.757 | -64.697 |
| Li_icpms | Objetivo/etiqueta Li (ppm) | 80 | 2 | 80 | 5 | 15.75 | 24 | 39.25 | 159 |
| SiO2 | Componente mayor / volátil (% masa; verificar base) | 75 | 7 | 75 | 51 | 55.35 | 61.7 | 68.25 | 94.2 |
| approved_for_training | Campo original; semántica según fuente | 82 | 0 | 82 | 0 | 0 | 0 | 0 | 0 |
| source_dataset | Identidad / procedencia / partición | 82 | 0 | 0 | — | — | — | — | — |

### lithium_bands.csv

| band | rows |
| --- | --- |
| (-inf, 0.0] | 0 |
| (0.0, 5.0] | 1 |
| (5.0, 10.0] | 2 |
| (10.0, 20.0] | 28 |
| (20.0, 40.0] | 30 |
| (40.0, 60.0] | 14 |
| (60.0, 80.0] | 3 |
| (80.0, 100.0] | 0 |
| (100.0, 126.12] | 1 |
| (126.12, 696.0] | 1 |
| (696.0, inf] | 0 |

### sheet_inventory.csv

| file | inspection | sheet | rows | columns | nonempty_cells | li_mentions |
| --- | --- | --- | --- | --- | --- | --- |
| 126_2019_915_MOESM1_ESM.docx | inspected_unmapped | paragraphs | 45 | 1 | 45 | 4 |
| 126_2019_915_MOESM2_ESM.xls | inspected_unmapped | Sheet1 | 133 | 14 | 886 | 4 |
| 126_2019_915_MOESM3_ESM.xls | inspected_unmapped | Final | 54 | 14 | 151 | 11 |
| 126_2019_915_MOESM4_ESM.xls | inspected_unmapped | Sheet1 | 27 | 12 | 115 | 5 |
| 126_2019_915_MOESM4_ESM.xls | inspected_unmapped | Sheet2 | 0 | 0 | 0 | 0 |
| 126_2019_915_MOESM4_ESM.xls | inspected_unmapped | Sheet3 | 0 | 0 | 0 | 0 |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_1/experiments/data_sources/profiles/meixner_2020/eda_20261128T111103_502197Z_24e2c3ae/manifest.json | Presente |
| results/model_1/experiments/data_sources/profiles/meixner_2020/eda_20261128T111103_502197Z_24e2c3ae/tables/analysis_inventory.csv | Presente |
| results/model_1/experiments/data_sources/profiles/meixner_2020/eda_20261128T111103_502197Z_24e2c3ae/tables/feature_profiles.csv | Presente |
| results/model_1/experiments/data_sources/profiles/meixner_2020/eda_20261128T111103_502197Z_24e2c3ae/tables/historical_identity_flags.json | Presente |
| results/model_1/experiments/data_sources/profiles/meixner_2020/eda_20261128T111103_502197Z_24e2c3ae/tables/li_cell_inventory.csv | Presente |
| results/model_1/experiments/data_sources/profiles/meixner_2020/eda_20261128T111103_502197Z_24e2c3ae/tables/lithium_bands.csv | Presente |
| results/model_1/experiments/data_sources/profiles/meixner_2020/eda_20261128T111103_502197Z_24e2c3ae/tables/review_rows.csv | Presente |
| results/model_1/experiments/data_sources/profiles/meixner_2020/eda_20261128T111103_502197Z_24e2c3ae/tables/sheet_inventory.csv | Presente |

## Retiro formal del catálogo

| Campo | Valor |
| --- | --- |
| source | meixner_2020 |
| disposition | rejected |
| all_uses_closed | True |
| reason | Only SiO2 among 22 canonical chemical predictors; unresolved identity, no verified site+silica match. Standards and leaching not suitable labels. |
| decision_reference | M1 final data refinement, 28/11/2026: approved preparation plan; M1_FUENTES_Y_CIERRE.md and M1_CIERRE_DATOS_RESULTADOS.md |
| date_utc | 2026-11-28T12:37:05.212437+00:00 |
| profile_manifest_sha256 | d9e121f3f3962c28b6c1019d2eb4ea813830bcea607f827308836c5cb746b830 |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| results/model_1/experiments/data_sources/catalog/retired/meixner_2020.json | 3900 | 38bc0cc27ae540335ad7c35caa7d708b5b1a18e60cd2fe37cd0597c10b23593d |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| data/raw/model_1/research/directed/meixner_2020/126_2019_915_MOESM1_ESM.docx | 113116 | 2070c8e531c40ef2816621e3d786e626c43a4c622d69344df50d12ac4a00272e |
| data/raw/model_1/research/directed/meixner_2020/126_2019_915_MOESM2_ESM.xls | 52224 | ffb7171170cfb383bc47ccc4f86f6aa7f1197f08c9a4bcdfed9e65a14efffbe1 |
| data/raw/model_1/research/directed/meixner_2020/126_2019_915_MOESM3_ESM.xls | 35840 | 7e172ef76fb1387aa6a264ed9bce62b9a4f5e8c25a5f725c192e3b6bb195767d |
| data/raw/model_1/research/directed/meixner_2020/126_2019_915_MOESM4_ESM.xls | 29184 | 155c7c5a44c090a0a99726c49cc247e60df551ad907296507a861e31ae557286 |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_2/experiments/data_sources/profiles/eda_20261201T173029_764891Z_93f1173b/tables/meixner_2020_site_screen.csv | Presente |

## Diagnóstico descriptivo complementario

Fuente leída: results/model_1/experiments/data_sources/profiles/meixner_2020/eda_20261128T111103_502197Z_24e2c3ae/tables/review_rows.csv. Spearman por pares numéricos finitos, sin imputación, mínimo 10 pares y variabilidad no nula. Se muestran hasta 12 asociaciones por magnitud absoluta entre campos químicos/espectrales reconocidos y Li. Es una descripción de la tabla completa, no selección de predictores ni estimación de generalización. La asociación puede reflejar fuente, composición o dependencia espacial; no demuestra causalidad.

| Variable | Pares finitos | Spearman |
| --- | --- | --- |
| SiO2 | 73 | 0.608168 |

### Distribución por source_dataset

1 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| meixner_2020 | 82 |

## Registros históricos recuperados

- [M1_FUENTES_Y_CIERRE.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_FUENTES_Y_CIERRE.md)
- [M1_CIERRE_DATOS_RESULTADOS.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_CIERRE_DATOS_RESULTADOS.md)
- [M2_EDA_INTEGRAL_20261201.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
