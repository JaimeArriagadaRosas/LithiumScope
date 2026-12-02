# M1 Combined - población geoquímica derivada

**Estado:** dataset combinado canónico de desarrollo M1; candidato final en dominio 6–43 ppm, sin certificación externa.

## Identidad y composición

Integra Mamani09 y export histórico Andean Arc. 4.765 filas, 114 columnas, 1.779 Mamani09 bootstrap y 2.986 GEOROC. Auditoría: 4.787 antes de deduplicación, 22 retiradas por clave ID + longitud/latitud redondeada a cinco decimales. Se conservan muestras diferentes en una ubicación. Procedencia source_dataset, source_file, source_sample, Fe_total_provenance y material.

## Evolución y tratamiento

| Población | Filas | Alcance |
|---|---:|---|
| Histórica interna | 1.120 | Referencia anterior |
| Ampliada espacial | 3.420 | 2.744 GEOROC y 676 Mamani09 |
| Fuente combinada | 4.765 | Original de preparación |
| Objetivo válido | 3.692 | Filtro ordinario |
| Tras dominio reducido | 3.506 | Preparación ordinaria |
| Calidad/preparación | 3.263 | 33 predictores |
| Dominio final | 3.028 | 6–43 ppm, 229 grupos |

No son poblaciones acumulativas. Recorte Q2,5–Q97,5 y QC 94–102 según campaña. El cierre conservó 3.028 de 3.263, excluyendo 141 bajo 6 y 94 sobre 43. Originales intactos. trim_only, balanced_2700 y balanced_2400 se compararon en TRAIN; trim_only elegido.

## Evaluación y aporte

La ampliación B histórica incrementó 2.300 observaciones y 144 grupos respecto de A; RMSE espacial de desarrollo 20,7817 a 19,3999 ppm (IC de ganancia [-0,204;3,202], incluye cero). No confundir con el cierre restringido posterior. XGBoost academic_domain: RMSE medio 4,700720, MAE 3,126058, R² 0,656599; espacial global 5,676760 frente a 8,100972 sobre 3.028 casos. No extrapolar a toda la cola ni acreditar superioridad independiente.

El esquema final de 33 predictores se identifica en el manifiesto, no por las 114 columnas originales. Las mediciones GEOROC conservan incertidumbre metodológica pese al nombre Li_icpms.
## Distribución descriptiva de litio

| Estadístico | Valor |
| --- | --- |
| Campo | Li_icpms |
| Filas | 4765 |
| Numéricos finitos | 3692 |
| Positivos | 3684 |
| Cero | 8 |
| Negativos | 0 |
| Media | 32.9344 |
| SD muestral | 183.009 |
| Mínimo | 0 |
| Q25 | 10.0597 |
| Mediana | 15.1871 |
| Q75 | 22.4758 |
| Q95 | 47 |
| Máximo | 4160 |

| Intervalo (ppm) | Filas |
| --- | --- |
| (-inf, 0.0] | 8 |
| (0.0, 5.0] | 177 |
| (5.0, 10.0] | 731 |
| (10.0, 20.0] | 1629 |
| (20.0, 40.0] | 889 |
| (40.0, 60.0] | 118 |
| (60.0, 80.0] | 21 |
| (80.0, 100.0] | 15 |
| (100.0, 696.0] | 90 |
| (696.0, inf] | 14 |

Se resume el campo leído; no es una población admitida por ese solo hecho.

## Composición del archivo bruto por fuente

| Fuente | Filas | Li numérico finito | Mínimo | Mediana | Máximo |
| --- | --- | --- | --- | --- | --- |
| GEOROC | 2986 | 2986 | 0 | 15 | 4160 |
| Mamani09 bootstrap | 1779 | 706 | 3.4 | 16.05 | 100.6 |

## Diccionario y perfil de variables — combinado bruto

Lectura descriptiva local: 4765 filas y 114 columnas. Presentes/ausentes según lector; numéricos finitos por coerción estricta, sin imputación ni sustitución de censura. Un texto censurado puede estar presente pero no ser numérico. Las unidades nominales no certifican el método de cada fila.

| Variable | Papel / unidad | Tipo leído | Presentes | Ausentes | Num. finitos | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Arc | Contexto categórico geológico | str | 1778 | 2987 | 0 | — | — | — |
| Sample | Identidad / procedencia / partición | str | 1778 | 2987 | 0 | — | — | — |
| Location | Campo original; semántica según fuente | str | 1770 | 2995 | 0 | — | — | — |
| Geologycal_age | Contexto categórico geológico | str | 1778 | 2987 | 0 | — | — | — |
| Domain | Contexto categórico geológico | str | 1778 | 2987 | 0 | — | — | — |
| Sample_type | Contexto categórico geológico | str | 4764 | 1 | 0 | — | — | — |
| Rock_type | Contexto categórico geológico | str | 1775 | 2990 | 0 | — | — | — |
| Geochemistry Reference | Identidad / procedencia / partición | str | 1778 | 2987 | 0 | — | — | — |
| Country | Campo original; semántica según fuente | str | 1778 | 2987 | 0 | — | — | — |
| Age  (Ma) | Edad/contexto; unidad según encabezado | float64 | 279 | 4486 | 279 | 0 | 3.59 | 156.4 |
| error (Ma) | Campo original; semántica según fuente | str | 252 | 4513 | 250 | 0 | 0.105 | 110 |
| Age Reference | Identidad / procedencia / partición | str | 279 | 4486 | 0 | — | — | — |
| Longitude (X) | Coordenada/intervalo (grados nominales) | float64 | 1778 | 2987 | 1778 | -76.275 | -69.41 | -65.2 |
| Latitude (Y) | Coordenada/intervalo (grados nominales) | float64 | 1778 | 2987 | 1778 | -29.2 | -18.21 | -13.408 |
| SiO2 | Componente mayor / volátil (% masa; verificar base) | float64 | 4418 | 347 | 4418 | 23.1 | 60.1 | 93.925 |
| TiO2 | Componente mayor / volátil (% masa; verificar base) | float64 | 4422 | 343 | 4422 | 0 | 0.812041 | 5.1 |
| Al2O3 | Componente mayor / volátil (% masa; verificar base) | float64 | 4426 | 339 | 4426 | 0.37 | 16.3 | 28.7 |
| Fe2O3 | Componente mayor / volátil (% masa; verificar base) | float64 | 4355 | 410 | 4355 | 0 | 5.74567 | 17.1036 |
| FeO | Componente mayor / volátil (% masa; verificar base) | str | 336 | 4429 | 325 | 0 | 3.4 | 9.64 |
| MnO | Componente mayor / volátil (% masa; verificar base) | float64 | 4421 | 344 | 4421 | 0 | 0.092 | 6.16 |
| MgO | Componente mayor / volátil (% masa; verificar base) | float64 | 4442 | 323 | 4442 | 0 | 2.67 | 40.75 |
| CaO | Componente mayor / volátil (% masa; verificar base) | float64 | 4422 | 343 | 4422 | 0 | 5.36 | 61.6 |
| Na2O | Componente mayor / volátil (% masa; verificar base) | float64 | 4422 | 343 | 4422 | 0 | 3.78775 | 10.07 |
| K2O | Componente mayor / volátil (% masa; verificar base) | float64 | 4421 | 344 | 4421 | 0 | 2.52 | 11 |
| P2O5 | Componente mayor / volátil (% masa; verificar base) | float64 | 4378 | 387 | 4378 | 0 | 0.22 | 1.34274 |
| H2O+ | Componente mayor / volátil (% masa; verificar base) | float64 | 102 | 4663 | 102 | 0 | 1.18 | 3.91 |
| LOI | Componente mayor / volátil (% masa; verificar base) | float64 | 574 | 4191 | 574 | -0.54 | 0.87 | 14.9 |
| SUM (no water) | Componente mayor / volátil (% masa; verificar base) | float64 | 4395 | 370 | 4395 | 0 | 98.94 | 106.3 |
| Unnamed: 28 | Separador/columna sin nombre | float64 | 0 | 4765 | 0 | — | — | — |
| Nb_xrf | Traza XRF histórica (ppm nominal) | float64 | 1438 | 3327 | 1438 | 0 | 10 | 271 |
| Zr_xrf | Traza XRF histórica (ppm nominal) | float64 | 1435 | 3330 | 1435 | 10 | 172 | 565 |
| Y_xrf | Traza XRF histórica (ppm nominal) | float64 | 1437 | 3328 | 1437 | 1 | 17 | 61 |
| Sr_xrf | Traza XRF histórica (ppm nominal) | float64 | 1562 | 3203 | 1562 | 10 | 593.5 | 2564 |
| Rb_xrf | Traza XRF histórica (ppm nominal) | float64 | 1516 | 3249 | 1516 | 0.3 | 81 | 785 |
| Pb_xrf | Traza XRF histórica (ppm nominal) | float64 | 901 | 3864 | 901 | -9 | 16 | 276.5 |
| Ga_xrf | Traza XRF histórica (ppm nominal) | float64 | 1040 | 3725 | 1040 | 6 | 20 | 32 |
| Zn_xrf | Traza XRF histórica (ppm nominal) | str | 1249 | 3516 | 1248 | -2 | 79 | 356 |
| Cu_xrf | Traza XRF histórica (ppm nominal) | float64 | 1220 | 3545 | 1220 | -4 | 34 | 324 |
| Ni_xrf | Traza XRF histórica (ppm nominal) | float64 | 1460 | 3305 | 1460 | -1 | 15 | 430 |
| Co_xrf | Traza XRF histórica (ppm nominal) | str | 1350 | 3415 | 1349 | -2 | 17 | 168 |
| Cr_xrf | Traza XRF histórica (ppm nominal) | float64 | 1412 | 3353 | 1412 | 0 | 25 | 1158 |
| V_xrf | Traza XRF histórica (ppm nominal) | float64 | 1292 | 3473 | 1292 | 0 | 114 | 539 |
| Ba_xrf | Traza XRF histórica (ppm nominal) | float64 | 1485 | 3280 | 1485 | 4 | 877 | 5202 |
| Sc_xrf | Traza XRF histórica (ppm nominal) | float64 | 1042 | 3723 | 1042 | -2 | 10.55 | 37 |
| Unnamed: 44 | Separador/columna sin nombre | float64 | 0 | 4765 | 0 | — | — | — |
| Li_icpms | Objetivo/etiqueta Li (ppm) | float64 | 3692 | 1073 | 3692 | 0 | 15.1871 | 4160 |
| Sc_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 775 | 3990 | 775 | 0.2 | 7.8 | 39.1 |
| V_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 3466 | 1299 | 3466 | 0 | 127 | 671.1 |
| Co_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 769 | 3996 | 769 | 0.1 | 13.8 | 142 |
| Ni_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 709 | 4056 | 709 | 0.1 | 12.6 | 322.7 |
| Cu_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 707 | 4058 | 707 | 1.1 | 30.5 | 169.8 |
| Zn_icpms | Traza ICP-MS histórica (ppm nominal) | str | 710 | 4055 | 709 | 7.9 | 77.8 | 231.5 |
| Rb_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 3738 | 1027 | 3738 | 0.032 | 61.5 | 2176.59 |
| Sr_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 3725 | 1040 | 3725 | 0 | 475.9 | 2910 |
| Y_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 744 | 4021 | 744 | 1.2 | 12.1 | 45.6 |
| Nb_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 4108 | 657 | 4108 | 0 | 8.20005 | 271 |
| Zr_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 4113 | 652 | 4113 | 0 | 138.5 | 714.517 |
| Mo_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 736 | 4029 | 736 | 0 | 1.6 | 12.6 |
| Cs_icpms | Traza canónica M1 (ppm; método según fuente) | str | 3558 | 1207 | 3555 | 0 | 2.23409 | 8992.98 |
| Cd_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 613 | 4152 | 613 | 0 | 0.2 | 4 |
| Ba_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 3709 | 1056 | 3709 | 1.32 | 606.827 | 5121.9 |
| La_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1290 | 3475 | 1290 | 1.7 | 28.7 | 116.1 |
| Ce_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1298 | 3467 | 1298 | 3.7 | 58.95 | 225.5 |
| Pr_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 831 | 3934 | 831 | 0.5 | 6.5 | 27 |
| Nd_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1346 | 3419 | 1346 | 1.5 | 25.9 | 93.3 |
| Sm_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1305 | 3460 | 1305 | 0.2 | 5 | 15.3 |
| Eu_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1158 | 3607 | 1158 | 0 | 1.2 | 3.6 |
| Gd_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 898 | 3867 | 898 | 0.2 | 3.8 | 12 |
| Tb_icpms | Traza ICP-MS histórica (ppm nominal) | str | 1133 | 3632 | 1132 | 0 | 0.5 | 1.6 |
| Dy_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 914 | 3851 | 914 | 0.1 | 2.6 | 8.7 |
| Ho_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 868 | 3897 | 868 | 0 | 0.5 | 1.5 |
| Er_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 878 | 3887 | 878 | 0.1 | 1.2 | 4.8 |
| Tm_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 899 | 3866 | 899 | 0 | 0.2 | 0.8 |
| Yb_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1233 | 3532 | 1233 | 0.2 | 1.3 | 4.9 |
| Lu_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1124 | 3641 | 1124 | 0 | 0.2 | 24 |
| Hf_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 3622 | 1143 | 3622 | 0 | 3.82333 | 18 |
| Ta_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 3647 | 1118 | 3647 | 0 | 0.58972 | 39.2417 |
| W_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 700 | 4065 | 700 | -0.1 | 1.3 | 588.8 |
| Pb_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 3746 | 1019 | 3746 | 0 | 12.4 | 1028.97 |
| Th_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 4189 | 576 | 4189 | 0 | 6 | 111 |
| U_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 3835 | 930 | 3835 | 0 | 1.5 | 115 |
| Unnamed: 81 | Separador/columna sin nombre | float64 | 0 | 4765 | 0 | — | — | — |
| La/Sm | Razón elemental | float64 | 1245 | 3520 | 1245 | 0.6 | 6 | 65.1 |
| La/Yb | Razón elemental | float64 | 1230 | 3535 | 1230 | 1 | 21.8 | 223.2 |
| Sr/Y | Razón elemental | float64 | 1432 | 3333 | 1432 | 0.6 | 36.55 | 153.8 |
| Sm/Yb | Razón elemental | float64 | 1232 | 3533 | 1232 | 0.8 | 3.5 | 12.7 |
| Dy/Yb | Razón elemental | float64 | 901 | 3864 | 901 | 0 | 2.2 | 4.8 |
| Unnamed: 87 | Separador/columna sin nombre | float64 | 0 | 4765 | 0 | — | — | — |
| 87_86Sr | Campo original; semántica según fuente | float64 | 746 | 4019 | 746 | 0.7029 | 0.7067 | 0.84 |
| 87_86Sr_error | Campo original; semántica según fuente | str | 361 | 4404 | 359 | 0 | 0 | 3.478 |
| 87_86Sr initial | Campo original; semántica según fuente | float64 | 567 | 4198 | 567 | 0 | 0.7067 | 0.7948 |
| 143_144Nd | Campo original; semántica según fuente | float64 | 623 | 4142 | 623 | 0.51094 | 0.51237 | 0.51302 |
| 143_144Nd_error | Campo original; semántica según fuente | float64 | 362 | 4403 | 362 | 0 | 1e-05 | 0.174 |
| eNd | Campo original; semántica según fuente | float64 | 623 | 4142 | 623 | -33.2 | -5.2 | 7.5 |
| TDM ages | Edad/contexto; unidad según encabezado | float64 | 497 | 4268 | 497 | 0.5 | 1.3 | 4.5 |
| 206_204Pb | Campo original; semántica según fuente | float64 | 664 | 4101 | 664 | 16.008 | 18.52 | 24.28 |
| 206Pb_error | Campo original; semántica según fuente | float64 | 221 | 4544 | 221 | 0 | 0.001 | 0.017 |
| 207_204Pb | Campo original; semántica según fuente | float64 | 664 | 4101 | 664 | 15.435 | 15.624 | 16.631 |
| 207Pb_error | Campo original; semántica según fuente | float64 | 221 | 4544 | 221 | 0 | 0.001 | 0.015 |
| 208Pb_204Pb | Campo original; semántica según fuente | float64 | 664 | 4101 | 664 | 35.625 | 38.664 | 49.417 |
| 208Pb_error | Campo original; semántica según fuente | float64 | 216 | 4549 | 216 | 0 | 0.003 | 0.04 |
| source_dataset | Identidad / procedencia / partición | str | 4765 | 0 | 0 | — | — | — |
| Longitude | Coordenada/intervalo (grados nominales) | float64 | 4764 | 1 | 4764 | -80.0021 | -70.339 | -65.2 |
| Latitude | Coordenada/intervalo (grados nominales) | float64 | 4764 | 1 | 4764 | -55 | -20.3615 | 6.33166 |
| Latitude_min | Coordenada/intervalo (grados nominales) | float64 | 2986 | 1779 | 2986 | -55 | -24.67 | 6.33166 |
| Latitude_max | Coordenada/intervalo (grados nominales) | float64 | 2986 | 1779 | 2986 | -55 | -24.9627 | 6.33166 |
| Longitude_min | Coordenada/intervalo (grados nominales) | float64 | 2986 | 1779 | 2986 | -80.0021 | -70.6972 | -65.7 |
| Longitude_max | Coordenada/intervalo (grados nominales) | float64 | 2986 | 1779 | 2986 | -80.0021 | -70.78 | -66.5364 |
| source_sample | Identidad / procedencia / partición | str | 2986 | 1779 | 0 | — | — | — |
| Fe_total_provenance | Campo original; semántica según fuente | str | 2986 | 1779 | 0 | — | — | — |
| Sample_type_raw | Campo original; semántica según fuente | str | 2986 | 1779 | 0 | — | — | — |
| Sample_material_code | Campo original; semántica según fuente | str | 2986 | 1779 | 0 | — | — | — |
| Sample_material_batch_id | Campo original; semántica según fuente | float64 | 2986 | 1779 | 2986 | 3345 | 20576 | 30076 |
| source_file | Identidad / procedencia / partición | str | 2986 | 1779 | 0 | — | — | — |

## Evidencia final: pipeline_steps.csv

| stage | timestamp_utc | rows | columns | missing_cells | note | source_dataset_sha256 | frame_digest_sha256 | schema_sha256 | digest_method | added_columns | removed_columns | rows_excluded |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01_load_data | 2026-12-01T16:09:13.620343+00:00 | 4765 | 114 | 323086 | — | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 | b49e1a56e98fa385d488b8b49dbe4ab6b972d8f5231e32704a09719274be94e6 | ab6b66a04c222b4fc74c6096fdf6b47d5ae8b55c357fd8e70536dd92e6ffe33a | pandas_hash_rows_3.0.6_plus_schema | ["143_144Nd", "143_144Nd_error", "206Pb_error", "206_204Pb", "207Pb_error", "207_204Pb", "208Pb_204Pb", "208Pb_error", "87_86Sr", "87_86Sr initial", "87_86Sr_error", "Age  (Ma)", "Age Reference", "Al2O3", "Arc", "Ba_icpms", "Ba_xrf", "CaO", "Cd_icpms", "Ce_icpms", "Co_icpms", "Co_xrf", "Country", "Cr_xrf", "Cs_icpms", "Cu_icpms", "Cu_xrf", "Domain", "Dy/Yb", "Dy_icpms", "Er_icpms", "Eu_icpms", "Fe2O3", "FeO", "Fe_total_provenance", "Ga_xrf", "Gd_icpms", "Geochemistry Reference", "Geologycal_age", "H2O+", "Hf_icpms", "Ho_icpms", "K2O", "LOI", "La/Sm", "La/Yb", "La_icpms", "Latitude", "Latitude (Y)", "Latitude_max", "Latitude_min", "Li_icpms", "Location", "Longitude", "Longitude (X)", "Longitude_max", "Longitude_min", "Lu_icpms", "MgO", "MnO", "Mo_icpms", "Na2O", "Nb_icpms", "Nb_xrf", "Nd_icpms", "Ni_icpms", "Ni_xrf", "P2O5", "Pb_icpms", "Pb_xrf", "Pr_icpms", "Rb_icpms", "Rb_xrf", "Rock_type", "SUM (no water)", "Sample", "Sample_material_batch_id", "Sample_material_code", "Sample_type", "Sample_type_raw", "Sc_icpms", "Sc_xrf", "SiO2", "Sm/Yb", "Sm_icpms", "Sr/Y", "Sr_icpms", "Sr_xrf", "TDM ages", "Ta_icpms", "Tb_icpms", "Th_icpms", "TiO2", "Tm_icpms", "U_icpms", "Unnamed: 28", "Unnamed: 44", "Unnamed: 81", "Unnamed: 87", "V_icpms", "V_xrf", "W_icpms", "Y_icpms", "Y_xrf", "Yb_icpms", "Zn_icpms", "Zn_xrf", "Zr_icpms", "Zr_xrf", "eNd", "error (Ma)", "source_dataset", "source_file", "source_sample"] | [] | 0 |
| 02_detection_limits | 2026-12-01T16:09:13.935073+00:00 | 4765 | 114 | 323086 | — | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 | 97d7a7b9b05dbd9348a13cae587c3edbfecf53629af72da4469caa7d9324e260 | 146af1c3cbf8918baf07c69ae970aa218b8035c60729f36d56219b41f4ca6949 | pandas_hash_rows_3.0.6_plus_schema | [] | [] | 0 |
| 03_missing_values | 2026-12-01T16:09:13.990042+00:00 | 4765 | 114 | 323099 | — | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 | 501740ca334ed9db83010058680b1ee83d003d7c1ac843af21164656bcd3c2e0 | 146af1c3cbf8918baf07c69ae970aa218b8035c60729f36d56219b41f4ca6949 | pandas_hash_rows_3.0.6_plus_schema | [] | [] | 0 |
| 04_canonical_coordinates | 2026-12-01T16:09:14.045353+00:00 | 4765 | 114 | 323099 | valid=4764 missing=1 out_of_range=0 | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 | 501740ca334ed9db83010058680b1ee83d003d7c1ac843af21164656bcd3c2e0 | 146af1c3cbf8918baf07c69ae970aa218b8035c60729f36d56219b41f4ca6949 | pandas_hash_rows_3.0.6_plus_schema | [] | [] | 0 |
| 05_target_validity | 2026-12-01T16:09:14.350072+00:00 | 3692 | 114 | 251354 | target=Li_icpms; no target-quantile trimming; {'input_rows': 4765, 'valid_rows': 3692, 'excluded_negative': 0, 'excluded_nonfinite': 0, 'excluded_missing_or_unparseable': 1073, 'zero_count': 8, 'excluded_zero': 0, 'zero_policy': 'retain'} | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 | 62d8878290320008e886afbfa532843749b0fe45b6a93d52c4136e65ab94718b | 146af1c3cbf8918baf07c69ae970aa218b8035c60729f36d56219b41f4ca6949 | pandas_hash_rows_3.0.6_plus_schema | [] | [] | 1073 |
| 05b_target_domain | 2026-12-01T16:09:15.093150+00:00 | 3506 | 114 | 237314 | fixed population bounds=(4.2439, 126.1199999999997) | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 | cf34423c6d0f8a58c0ab465f0091fadd7fe93fc4132aaec1f36c50f45005540c | 146af1c3cbf8918baf07c69ae970aa218b8035c60729f36d56219b41f4ca6949 | pandas_hash_rows_3.0.6_plus_schema | [] | [] | 186 |
| 06_quality_control | 2026-12-01T16:09:15.900019+00:00 | 3263 | 114 | 219022 | — | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 | 5237942ddad65e66d152b0dc6955799a309e3a8f711c1c495bd70f079a8d66d5 | 146af1c3cbf8918baf07c69ae970aa218b8035c60729f36d56219b41f4ca6949 | pandas_hash_rows_3.0.6_plus_schema | [] | [] | 243 |
| 06b_confirmed_duplicates | 2026-12-01T16:09:16.631493+00:00 | 3263 | 114 | 219022 | — | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 | 5237942ddad65e66d152b0dc6955799a309e3a8f711c1c495bd70f079a8d66d5 | 146af1c3cbf8918baf07c69ae970aa218b8035c60729f36d56219b41f4ca6949 | pandas_hash_rows_3.0.6_plus_schema | [] | [] | 0 |
| 07_category_cleaning | 2026-12-01T16:09:17.135636+00:00 | 3263 | 114 | 208666 | common semantic rules for all algorithms | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 | f42c9ec5a9090e65a2c70fb09f77cbeb56809131a350485e2031490443d881aa | 146af1c3cbf8918baf07c69ae970aa218b8035c60729f36d56219b41f4ca6949 | pandas_hash_rows_3.0.6_plus_schema | [] | [] | 0 |
| 08_feature_engineering | 2026-12-01T16:09:17.632233+00:00 | 3263 | 118 | 208681 | — | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 | 21a3097d876e7513e8133059abd5e59a38b395974dced4f4444e931ec23bf043 | e6f682b44f7c93e544d2b98824aa2152fdc1059fdda078c1b0dc3b8abe0547c5 | pandas_hash_rows_3.0.6_plus_schema | ["A_CNK_proxy", "Alkali_Sum", "K_Mg_ratio", "Mg_Number"] | [] | 0 |
| 09_validation_inputs | 2026-12-01T16:09:18.081149+00:00 | 3263 | 118 | 208681 | features=33 spatial_groups=242 | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 | 1a09e174db391f0856f377d85f0da4f39a8df7fa885e229b1f7756ecb5bdb1ef | b626caada79495109bae9990337b3e7ea1e1ad214ee6e04aeee0d34998f8edfd | pandas_hash_rows_3.0.6_plus_schema | [] | [] | 0 |
| 10_academic_reference_domain | 2026-12-01T16:09:18.553980+00:00 | 3028 | 118 | 192608 | Fixed inclusive 6–43 ppm; inherited outer folds | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 | 4a5ccb6f26e9463b831d1b40b0dc97e407e1e46863030f5a4733c39806421935 | b626caada79495109bae9990337b3e7ea1e1ad214ee6e04aeee0d34998f8edfd | pandas_hash_rows_3.0.6_plus_schema | [] | [] | 235 |

## Evidencia final: stage_sources.csv

| stage | source | rows | missing_cells |
| --- | --- | --- | --- |
| 01_load_data | GEOROC | 2986 | 230493 |
| 01_load_data | Mamani09 bootstrap | 1779 | 92593 |
| 02_detection_limits | GEOROC | 2986 | 230493 |
| 02_detection_limits | Mamani09 bootstrap | 1779 | 92593 |
| 03_missing_values | GEOROC | 2986 | 230493 |
| 03_missing_values | Mamani09 bootstrap | 1779 | 92606 |
| 04_canonical_coordinates | GEOROC | 2986 | 230493 |
| 04_canonical_coordinates | Mamani09 bootstrap | 1779 | 92606 |
| 05_target_validity | GEOROC | 2986 | 230493 |
| 05_target_validity | Mamani09 bootstrap | 706 | 20861 |
| 05b_target_domain | GEOROC | 2804 | 216586 |
| 05b_target_domain | Mamani09 bootstrap | 702 | 20728 |
| 06_quality_control | GEOROC | 2589 | 199297 |
| 06_quality_control | Mamani09 bootstrap | 674 | 19725 |
| 06b_confirmed_duplicates | GEOROC | 2589 | 199297 |
| 06b_confirmed_duplicates | Mamani09 bootstrap | 674 | 19725 |
| 07_category_cleaning | GEOROC | 2589 | 188941 |
| 07_category_cleaning | Mamani09 bootstrap | 674 | 19725 |
| 08_feature_engineering | GEOROC | 2589 | 188941 |
| 08_feature_engineering | Mamani09 bootstrap | 674 | 19740 |
| 09_validation_inputs | GEOROC | 2589 | 188941 |
| 09_validation_inputs | Mamani09 bootstrap | 674 | 19740 |
| 10_academic_reference_domain | GEOROC | 2378 | 173651 |
| 10_academic_reference_domain | Mamani09 bootstrap | 650 | 18957 |

## Evidencia final: model_1_feature_manifest.csv

| order | feature | kind | missing_count | missing_fraction | unique_non_null |
| --- | --- | --- | --- | --- | --- |
| 1 | SiO2 | numeric | 0 | 0 | 1689 |
| 2 | TiO2 | numeric | 0 | 0 | 972 |
| 3 | Al2O3 | numeric | 0 | 0 | 1158 |
| 4 | Fe2O3 | numeric | 11 | 0.00363276 | 1533 |
| 5 | MnO | numeric | 0 | 0 | 658 |
| 6 | MgO | numeric | 0 | 0 | 1216 |
| 7 | CaO | numeric | 0 | 0 | 1403 |
| 8 | Na2O | numeric | 0 | 0 | 918 |
| 9 | K2O | numeric | 1 | 0.000330251 | 1106 |
| 10 | P2O5 | numeric | 1 | 0.000330251 | 775 |
| 11 | Th_icpms | numeric | 61 | 0.0201453 | 1576 |
| 12 | U_icpms | numeric | 327 | 0.107992 | 1377 |
| 13 | Rb_icpms | numeric | 35 | 0.0115588 | 2062 |
| 14 | Cs_icpms | numeric | 502 | 0.165786 | 1362 |
| 15 | Nb_icpms | numeric | 64 | 0.0211361 | 1448 |
| 16 | Ta_icpms | numeric | 381 | 0.125826 | 1268 |
| 17 | Pb_icpms | numeric | 349 | 0.115258 | 1521 |
| 18 | Ba_icpms | numeric | 81 | 0.0267503 | 2349 |
| 19 | Sr_icpms | numeric | 41 | 0.0135403 | 2358 |
| 20 | Zr_icpms | numeric | 50 | 0.0165125 | 1846 |
| 21 | V_icpms | numeric | 202 | 0.0667107 | 1890 |
| 22 | Hf_icpms | numeric | 472 | 0.155878 | 1380 |
| 23 | Longitude | numeric | 0 | 0 | 1631 |
| 24 | Latitude | numeric | 0 | 0 | 1627 |
| 25 | Alkali_Sum | numeric | 1 | 0.000330251 | 1377 |
| 26 | Mg_Number | numeric | 11 | 0.00363276 | 2914 |
| 27 | A_CNK_proxy | numeric | 1 | 0.000330251 | 2689 |
| 28 | K_Mg_ratio | numeric | 1 | 0.000330251 | 2669 |
| 29 | Geologycal_age | categorical | 0 | 0 | 3 |
| 30 | Sample_type | categorical | 0 | 0 | 6 |
| 31 | Rock_type | categorical | 0 | 0 | 5 |
| 32 | Arc | categorical | 0 | 0 | 31 |
| 33 | Domain | categorical | 0 | 0 | 6 |

## Evidencia final: academic_domain_comparison.csv

| variant_id | n_test_total | rmse_mean | mae_mean | r2_mean | rmse_global | mae_global | r2_global | academic_target_met | training_scope | eligible_for_comparison |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| control_refined | 3028 | 5.13702 | 3.31095 | 0.59043 | 5.13691 | 3.31043 | 0.591342 | True | historical_broad_domain | True |
| prior_rmse_identity | 3028 | 5.22693 | 3.33712 | 0.576277 | 5.22897 | 3.33618 | 0.576564 | True | historical_broad_domain | True |
| xgboost__academic_domain | 3028 | 4.70072 | 3.12606 | 0.656599 | 4.70308 | 3.12588 | 0.657453 | True | restricted_6_43_ppm | True |

## Evidencia final: academic_domain_spatial_comparison.csv

| variant_id | r2 | rmse | mae | median_ae | explained_variance | bias | p90_ae | training_scope |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| xgboost__academic_domain | 0.500935 | 5.67676 | 4.04992 | 2.77882 | 0.501003 | 0.0662889 | 9.7436 | restricted_6_43_ppm |
| release | -0.0163206 | 8.10097 | 5.16453 | 3.12047 | -0.00989162 | 0.644309 | 12.2832 | historical_release |
| control_refined | 0.278667 | 6.82479 | 4.57509 | 2.88601 | 0.293943 | 0.993147 | 11.1518 | historical_broad_domain |
| prior_rmse_identity | 0.355276 | 6.45221 | 4.37389 | 2.77725 | 0.366446 | 0.849288 | 10.2985 | historical_broad_domain |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| data/processed/model_1/training_combined.csv | 2116886 | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 |
| data/processed/model_1/source_merge_audit.json | 1347 | 9e583d4cc6f7e8add60e85d8274526aa04f34a0ff7a60670539ec54f7d49e8a8 |
| results/model_1/runs/training_20261201_130918_m0300_c8ab98f4/run.json | 14780 | 902dcf0e603736eef1f9d76a590cf7a57f9fdbbf1e4ee74b7b6f66ef91644aaa |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_1/runs/training_20261201_130918_m0300_c8ab98f4/tables/stage_exclusions.csv | Presente |
| results/model_1/runs/training_20261201_130918_m0300_c8ab98f4/tables/stage_column_missingness.csv | Presente |
| results/model_1/runs/training_20261201_130918_m0300_c8ab98f4/tables/source_observation_audit.csv | Presente |
| results/model_1/runs/training_20261201_130918_m0300_c8ab98f4/tables/outer_fold_manifest.csv | Presente |
| results/model_1/runs/training_20261201_130918_m0300_c8ab98f4/tables/model_1_feature_manifest.csv | Presente |
| results/model_1/runs/training_20261201_130918_m0300_c8ab98f4/tables/academic_domain_comparison.csv | Presente |
| results/model_1/runs/training_20261201_130918_m0300_c8ab98f4/tables/academic_domain_spatial_comparison.csv | Presente |

## Diagnóstico descriptivo complementario

Fuente leída: data/processed/model_1/training_combined.csv. Spearman por pares numéricos finitos, sin imputación, mínimo 10 pares y variabilidad no nula. Se muestran hasta 12 asociaciones por magnitud absoluta entre campos químicos/espectrales reconocidos y Li. Es una descripción de la tabla completa, no selección de predictores ni estimación de generalización. La asociación puede reflejar fuente, composición o dependencia espacial; no demuestra causalidad.

| Variable | Pares finitos | Spearman |
| --- | --- | --- |
| Cs_icpms | 3162 | 0.57057 |
| Pb_icpms | 3304 | 0.519588 |
| Rb_icpms | 3652 | 0.489955 |
| U_icpms | 3345 | 0.462009 |
| CaO | 3612 | -0.452251 |
| Rb_xrf | 691 | 0.449438 |
| Th_icpms | 3614 | 0.444876 |
| SiO2 | 3587 | 0.436463 |
| Nb_icpms | 3611 | 0.420518 |
| K2O | 3611 | 0.419714 |
| Ta_icpms | 3280 | 0.416579 |
| H2O+ | 30 | 0.413599 |

### Distribución por source_dataset

2 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| GEOROC | 2986 |
| Mamani09 bootstrap | 1779 |

### Distribución por Rock_type

26 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| (ausente) | 2990 |
| andesite | 830 |
| rhyolite | 236 |
| dacite | 191 |
| diorite | 104 |
| gneiss | 62 |
| granodiorite | 55 |
| granite | 54 |
| trachyandesite | 53 |
| basaltic andesite | 41 |
| basalt | 39 |
| monzonite | 24 |
| Otras categorías | 86 |

### Distribución por Domain

6 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| (ausente) | 2987 |
| Arequipa | 908 |
| Antofalla | 296 |
| transition | 288 |
| Coastal Cordillera | 145 |
| Paracas | 141 |

## Registros históricos recuperados

- [M1_SELECCION_REDUCCION_DATOS_20261129.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_SELECCION_REDUCCION_DATOS_20261129.md)
- [M1_CIERRE_CIENTIFICO_20261201.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_CIERRE_CIENTIFICO_20261201.md)
- [M1_QC_BASE_ANALITICA_20261129.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_QC_BASE_ANALITICA_20261129.md)
- [M1_CIERRE_DATOS_RESULTADOS.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_CIERRE_DATOS_RESULTADOS.md)
