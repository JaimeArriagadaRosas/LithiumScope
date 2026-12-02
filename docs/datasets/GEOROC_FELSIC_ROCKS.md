# GEOROC Felsic Rocks - granitos y riolitas

**Estado:** evaluado para transferencia; no admitido como nueva fuente operativa.

## Identificación y composición

GEOROC Rock Types, https://doi.org/10.25625/2JETOA. Compilaciones GRANITE y RHYOLITE, seis particiones locales. Incluyen ambientes intraplaca y condiciones ajenas al soporte de M1. No representan toda la base.

## Evaluación y decisión

Perfil inicial: 59.790 filas, 8.234 candidatas, 7.576 QC; 221 claves históricas exactas y 205 preparadas. Perfil posterior: 54.409 filas, 7.996 candidatas, 7.379 QC, 7.841 Li positivo y 2.287 >40 ppm. Se registran 117 valores >696 ppm, 69 con QC sin flag de identidad, 53 >1000 ppm. Los conteos corresponden a distintos perfiles.

Mayor cobertura de cola no equivale a soporte compatible. La expansión académica sin ponderar empeoró RF, CatBoost y HGB; una transferencia espacial atenuada mejoró parcialmente con degradación en folds e intervalos. El efecto aislado de granito frente a riolita no fue demostrado. M2 revisó 28 filas de esta fuente, pero seleccionó para adquisición exclusivamente Andean Arc. No se atribuyen a Felsic Rocks los 53 nuevos registros.
## Perfil EDA recuperado

Ejecución eda_20261128T113205_764251Z_75f1db3e. Perfil persistido, no un nuevo ajuste. Conteos de la vista candidata, no del original completo.

| Variable | Papel | Presentes | Ausentes | Num. finitos | Mín. | Q25 | Mediana | Q75 | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| source_unique_id | Identidad / procedencia / partición | 7996 | 0 | 7996 | 7087 | 1.34103e+06 | 1.98879e+06 | 2.49529e+06 | 3.14202e+06 |
| source_publication | Identidad / procedencia / partición | 7996 | 0 | 0 | — | — | — | — | — |
| source_tectonic_setting | Identidad / procedencia / partición | 7996 | 0 | 0 | — | — | — | — | — |
| source_location | Identidad / procedencia / partición | 7994 | 2 | 0 | — | — | — | — | — |
| source_sample | Identidad / procedencia / partición | 7996 | 0 | 0 | — | — | — | — | — |
| Sample_type | Contexto categórico geológico | 7996 | 0 | 0 | — | — | — | — | — |
| Rock_type | Contexto categórico geológico | 7996 | 0 | 0 | — | — | — | — | — |
| Longitude_min | Coordenada/intervalo (grados nominales) | 7996 | 0 | 7996 | -178.6 | 71.7819 | 99 | 115.273 | 178 |
| Longitude_max | Coordenada/intervalo (grados nominales) | 7996 | 0 | 7996 | -178.6 | 71.7889 | 99 | 115.273 | 178 |
| Latitude_min | Coordenada/intervalo (grados nominales) | 7996 | 0 | 7996 | -72.1 | 25.5 | 33.562 | 42.32 | 83 |
| Latitude_max | Coordenada/intervalo (grados nominales) | 7996 | 0 | 7996 | -72.1 | 25.58 | 33.6 | 42.5 | 83 |
| Age (Ma) | Edad/contexto; unidad según encabezado | 0 | 7996 | 0 | — | — | — | — | — |
| SiO2 | Componente mayor / volátil (% masa; verificar base) | 7729 | 267 | 7729 | 0.07 | 70.99 | 73.38 | 75.42 | 91.12 |
| TiO2 | Componente mayor / volátil (% masa; verificar base) | 7659 | 337 | 7659 | 0 | 0.11 | 0.21 | 0.3355 | 73.71 |
| Al2O3 | Componente mayor / volátil (% masa; verificar base) | 7802 | 194 | 7802 | 0.36 | 12.67 | 13.7084 | 14.7 | 25.7 |
| Fe2O3 | Componente mayor / volátil (% masa; verificar base) | 7788 | 208 | 7788 | 0 | 1.02244 | 1.71148 | 2.70058 | 32.1958 |
| MnO | Componente mayor / volátil (% masa; verificar base) | 7622 | 374 | 7622 | 0 | 0.02 | 0.04 | 0.06 | 5.39 |
| MgO | Componente mayor / volátil (% masa; verificar base) | 7759 | 237 | 7759 | 0 | 0.13 | 0.3 | 0.634 | 17.0043 |
| CaO | Componente mayor / volátil (% masa; verificar base) | 7804 | 192 | 7804 | 0 | 0.43 | 0.876241 | 1.64 | 24.46 |
| Na2O | Componente mayor / volátil (% masa; verificar base) | 7808 | 188 | 7808 | 0 | 3.02 | 3.59 | 4.20543 | 24.46 |
| K2O | Componente mayor / volátil (% masa; verificar base) | 7811 | 185 | 7811 | 0.01 | 3.55012 | 4.43 | 5.079 | 16.05 |
| P2O5 | Componente mayor / volátil (% masa; verificar base) | 7659 | 337 | 7659 | 0 | 0.024 | 0.06 | 0.12 | 6.81 |
| Li_icpms | Objetivo/etiqueta Li (ppm) | 7996 | 0 | 7996 | 0 | 8 | 19.07 | 48.985 | 9643 |
| Th_icpms | Traza canónica M1 (ppm; método según fuente) | 7707 | 289 | 7707 | 0 | 8.7547 | 15.25 | 25.8 | 746 |
| U_icpms | Traza canónica M1 (ppm; método según fuente) | 7584 | 412 | 7584 | 0 | 2 | 3.4655 | 6.7925 | 326 |
| Rb_icpms | Traza canónica M1 (ppm; método según fuente) | 7799 | 197 | 7799 | 0 | 103.98 | 174.7 | 272 | 5537 |
| Cs_icpms | Traza canónica M1 (ppm; método según fuente) | 7093 | 903 | 7093 | 0 | 1.52 | 4.0261 | 10.31 | 2194.79 |
| Nb_icpms | Traza canónica M1 (ppm; método según fuente) | 7800 | 196 | 7800 | 0 | 8.63025 | 14.5232 | 27.5814 | 1925 |
| Ta_icpms | Traza canónica M1 (ppm; método según fuente) | 7464 | 532 | 7464 | 0 | 0.77 | 1.39004 | 2.83 | 512 |
| Pb_icpms | Traza canónica M1 (ppm; método según fuente) | 7474 | 522 | 7474 | 0 | 12.7378 | 21.8 | 34.6 | 23972 |
| Ba_icpms | Traza canónica M1 (ppm; método según fuente) | 7846 | 150 | 7846 | 0 | 135.023 | 422.63 | 783 | 35289 |
| Sr_icpms | Traza canónica M1 (ppm; método según fuente) | 7896 | 100 | 7896 | 0 | 30.3141 | 88.4 | 199.139 | 14798 |
| Zr_icpms | Traza canónica M1 (ppm; método según fuente) | 7765 | 231 | 7765 | 0 | 90 | 147.8 | 242 | 22876 |
| V_icpms | Traza canónica M1 (ppm; método según fuente) | 7035 | 961 | 7035 | 0 | 3.68 | 10.5 | 25.4195 | 422 |
| Hf_icpms | Traza canónica M1 (ppm; método según fuente) | 7349 | 647 | 7349 | 0 | 3.18509 | 4.848 | 7.69 | 1172.88 |
| Longitude | Coordenada/intervalo (grados nominales) | 7996 | 0 | 7996 | -178.6 | 71.7854 | 99 | 115.273 | 178 |
| Latitude | Coordenada/intervalo (grados nominales) | 7996 | 0 | 7996 | -72.1 | 25.5 | 33.6 | 42.5 | 83 |
| Fe_total_provenance | Campo original; semántica según fuente | 7996 | 0 | 0 | — | — | — | — | — |
| Sample_type_raw | Campo original; semántica según fuente | 7996 | 0 | 0 | — | — | — | — | — |
| Sample_material_code | Campo original; semántica según fuente | 7996 | 0 | 0 | — | — | — | — | — |
| Sample_material_batch_id | Campo original; semántica según fuente | 7996 | 0 | 7996 | 609 | 22104 | 24709 | 26774 | 30079 |
| SUM (no water) | Componente mayor / volátil (% masa; verificar base) | 7498 | 498 | 7498 | 22.8322 | 98.1707 | 98.8252 | 99.35 | 172.76 |
| source_dataset | Identidad / procedencia / partición | 7996 | 0 | 0 | — | — | — | — | — |
| source_file | Identidad / procedencia / partición | 7996 | 0 | 0 | — | — | — | — | — |
| source_row_position | Identidad / procedencia / partición | 7996 | 0 | 7996 | 1 | 2875 | 5542.5 | 8500.25 | 13275 |
| source_li_unit | Identidad / procedencia / partición | 7996 | 0 | 0 | — | — | — | — | — |
| source_li_method | Identidad / procedencia / partición | 7996 | 0 | 0 | — | — | — | — | — |
| source_coordinate_crs | Identidad / procedencia / partición | 7996 | 0 | 0 | — | — | — | — | — |
| source_li_raw | Identidad / procedencia / partición | 7996 | 0 | 7996 | 0 | 8 | 19.07 | 48.985 | 9643 |
| source_feot_raw | Identidad / procedencia / partición | 6765 | 1231 | 6765 | 0 | 1.02 | 1.65 | 2.56443 | 28.97 |
| source_fe2o3_raw | Identidad / procedencia / partición | 1399 | 6597 | 1399 | 0 | 0.42 | 0.88 | 1.545 | 7.64 |

### lithium_bands.csv

| Li_icpms | base_raw | candidate | candidate_qc_no_identity_flag |
| --- | --- | --- | --- |
| (-inf, 0.0] | 8 | 155 | 15 |
| (0.0, 5.0] | 177 | 1195 | 1018 |
| (5.0, 10.0] | 731 | 1165 | 995 |
| (10.0, 20.0] | 1629 | 1622 | 1369 |
| (20.0, 40.0] | 889 | 1572 | 1284 |
| (40.0, 60.0] | 118 | 635 | 566 |
| (60.0, 80.0] | 21 | 386 | 353 |
| (80.0, 100.0] | 15 | 275 | 256 |
| (100.0, 126.12] | 11 | 209 | 195 |
| (126.12, 696.0] | 79 | 665 | 574 |
| (696.0, 1000.0] | 2 | 19 | 16 |
| (1000.0, inf] | 12 | 98 | 53 |

### cohort_summary.csv

| source | rows | finite_target | target_min | target_median | target_q75 | target_max |
| --- | --- | --- | --- | --- | --- | --- |
| georoc_felsic_rocks | 7996 | 7996 | 0 | 19.07 | 48.985 | 9643 |

Tabla spatial_coverage.csv: 807 filas y 5 columnas; consultar evidencia completa.

Tabla overlap_audit.csv: 7996 filas y 10 columnas; consultar evidencia completa.

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/manifest.json | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/tables/candidate_view.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/tables/cohort_summary.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/tables/feature_profiles.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/tables/ingestion_audit.json | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/tables/lithium_bands.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/tables/lithology.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/tables/missingness.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/tables/overlap_audit.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/tables/raw_source_identity.json | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/tables/raw_structure_audit.json | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/tables/spatial_coverage.csv | Presente |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| data/raw/model_1/research/georoc_felsic_rocks/2026-09-2JETOA_GRANITE_part1.csv | 9850641 | 235a6976bc67966745a264fc511581d254de647c3bb03cfb4befdc185b05f84b |
| data/raw/model_1/research/georoc_felsic_rocks/2026-09-2JETOA_GRANITE_part2.csv | 13048837 | bbeb3015076fc4f5a8f874ace0be96815f7249594b51b989012c0462a0fe24ac |
| data/raw/model_1/research/georoc_felsic_rocks/2026-09-2JETOA_GRANITE_part3.csv | 2147965 | dc8a1dc1dbdceea44e7e463280aee3b86a14421db18f27a3a1b0728f05834db2 |
| data/raw/model_1/research/georoc_felsic_rocks/2026-09-2JETOA_RHYOLITE_part1.csv | 7067537 | 62bfb8179d49313c3b6250b1836bc22bba7a16423f8ae768b9e39b1972e61db5 |
| data/raw/model_1/research/georoc_felsic_rocks/2026-09-2JETOA_RHYOLITE_part2.csv | 8245063 | 9d4336b2bd5f7329aa4cc7432f6dc5f20ce16fd1dfc2f30b79954f535714e67a |
| data/raw/model_1/research/georoc_felsic_rocks/2026-09-2JETOA_RHYOLITE_part3.csv | 10123161 | 947ae9ddea5e671c8e079b799b8fa07d0373693085c29ab3643e88097fb76635 |
| data/raw/model_1/research/georoc_felsic_rocks/acquisition.json | 1570 | 10fe63181c26d0f3b53576b9b96f37f7cb6e6a37216a12f0ba086d753434f640 |
| data/raw/model_1/research/georoc_felsic_rocks/partition_plan.json | 647 | ae0b6c958a54693047377fd33c7da9e15ab65256d5a75cfd099e1adc816f3638 |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_1/experiments/expansion/runs/20261126T145129_ee7f5431 | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/source_provenance.csv | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/acquisition_review.csv | Presente |

## Diagnóstico descriptivo complementario

Fuente leída: results/model_1/experiments/data_sources/profiles/georoc_felsic_rocks/eda_20261128T113205_764251Z_75f1db3e/tables/candidate_view.csv. Spearman por pares numéricos finitos, sin imputación, mínimo 10 pares y variabilidad no nula. Se muestran hasta 12 asociaciones por magnitud absoluta entre campos químicos/espectrales reconocidos y Li. Es una descripción de la tabla completa, no selección de predictores ni estimación de generalización. La asociación puede reflejar fuente, composición o dependencia espacial; no demuestra causalidad.

| Variable | Pares finitos | Spearman |
| --- | --- | --- |
| Cs_icpms | 7093 | 0.659293 |
| Rb_icpms | 7799 | 0.47638 |
| Ta_icpms | 7464 | 0.332474 |
| Pb_icpms | 7474 | 0.328305 |
| P2O5 | 7659 | 0.306167 |
| U_icpms | 7584 | 0.301693 |
| Al2O3 | 7802 | 0.285083 |
| Nb_icpms | 7800 | 0.2158 |
| MnO | 7622 | 0.21499 |
| Zr_icpms | 7765 | -0.20743 |
| Ba_icpms | 7846 | -0.207378 |
| SiO2 | 7729 | -0.14354 |

### Distribución por Rock_type

1087 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| RHYOLITE [12939] | 89 |
| GRANITE [27000] | 74 |
| RHYOLITE [24709] | 65 |
| GRANITE [24041] | 62 |
| GRANITE [23794] | 59 |
| RHYOLITE [29998] | 56 |
| RHYOLITE [23774] | 53 |
| RHYOLITE [16007] | 50 |
| GRANITE [3901] | 49 |
| GRANITE [21937] | 43 |
| RHYOLITE [21732] | 42 |
| GRANITE [24277] | 40 |
| Otras categorías | 7314 |

### Distribución por source_publication

853 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| [12939] | 89 |
| [27000] | 74 |
| [24709] | 65 |
| [23794] | 63 |
| [24041] | 62 |
| [21732] | 57 |
| [29998] | 57 |
| [30037] | 56 |
| [23774] | 53 |
| [16007] | 50 |
| [26073] | 44 |
| [29523] | 44 |
| Otras categorías | 7282 |

### Distribución por source_dataset

1 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| georoc_felsic_rocks | 7996 |

## Registros históricos recuperados

- [M1_FUENTES_Y_CIERRE.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_FUENTES_Y_CIERRE.md)
- [M1_EXPANSION.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_EXPANSION.md)
- [M2_EDA_INTEGRAL_20261201.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
