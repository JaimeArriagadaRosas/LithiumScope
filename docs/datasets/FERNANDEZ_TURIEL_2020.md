# Fernández-Turiel 2020 - shoshonitas Puna

**Estado:** descarte formal M1; sin nueva incorporación M2.

## Contexto y decisión

Fernández-Turiel et al. (2020), shoshonitas de la Puna, https://doi.org/10.20350/DIGITALCSIC/10527. Se inspeccionaron metadatos y roca total de San Jerónimo y Negro de Chorrillos; vidrio y minerales no se equiparan con roca. Seis IGSN coherentes, 22/22 campos químicos, HR-ICP-MS, suma de óxidos 99,17–100,48%. Buena trazabilidad de este lote no equivale a soporte en la población de ajuste.

Seis candidatas, ninguna compatible en los cinco folds de preflight químico y ninguna >40 ppm. No se justificó transferencia. No se ejecutó una competencia aislada de esta fuente ni se admitieron sus filas; el retiro formal conserva ese fundamento.
## Registro científico recuperado

[DOI DIGITAL.CSIC](https://doi.org/10.20350/DIGITALCSIC/10527),
[registro](https://digital.csic.es/handle/10261/197644),
[EPOS-MSL](https://epos-msl.uu.nl/data-publication/0aa9848d06477eaee50b61f3aa829b64).
Roca total, vidrio y minerales, San Jerónimo y Negro de Chorrillos; CC BY 4.0
según catálogo previamente revisado.
- Clave fernandez_turiel_2020. Original recibido whole_rock.xlsx (no presumir
  incluye el archivo combinado anunciado por EPOS), y 0_metadata.xlsx.
  Seis IDs/IGSN concordantes, 22/22 química, seis coordenadas/QC, 19.96–29.64
  mg/kg = ppm, método HR-ICP-MS (Element XR). Suma de óxidos 99.17–100.48%.
  No se usaron los siete ficheros minerales/vidrios como roca total.
- Uso: inventario, unión de muestra/método, deduplicación y soporte TRAIN.
  6 candidatas iniciales, 0 compatibles en los cinco folds por distancia
  multivariada, ninguna >40. Alta trazabilidad analítica de este lote, pero
  no representativo para ampliar la distribución objetivo. No usar en cierre.
- SHA256 metadatos 4aa129fa5930313d892ceee79f98f59773a3ede672abcd8d45bf2c2d9f5afa56;
  roca total 4338150d9b3822a4e1cf7ef1f91283e98b4ec44fac3caf5ade9da8df0b831e45.

Procedencia: [M1_FUENTES_Y_CIERRE.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_FUENTES_Y_CIERRE.md). Las rutas del registro son históricas.

## Perfil EDA recuperado

Ejecución eda_20261128T111104_334149Z_a38d1c8b. Perfil persistido, no un nuevo ajuste. Conteos de la vista candidata, no del original completo.

| Variable | Papel | Presentes | Ausentes | Num. finitos | Mín. | Q25 | Mediana | Q75 | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| source_dataset | Identidad / procedencia / partición | 6 | 0 | 0 | — | — | — | — | — |
| source_sample | Identidad / procedencia / partición | 6 | 0 | 0 | — | — | — | — | — |
| source_publication | Identidad / procedencia / partición | 6 | 0 | 0 | — | — | — | — | — |
| sample_excel_row | Campo original; semántica según fuente | 6 | 0 | 6 | 7 | 8.25 | 9.5 | 10.75 | 12 |
| analysis_excel_row | Campo original; semántica según fuente | 6 | 0 | 6 | 9 | 10.25 | 11.5 | 12.75 | 14 |
| source_unique_id | Identidad / procedencia / partición | 6 | 0 | 0 | — | — | — | — | — |
| Latitude | Coordenada/intervalo (grados nominales) | 6 | 0 | 6 | -24.2708 | -24.256 | -24.2474 | -24.2391 | -24.2372 |
| Longitude | Coordenada/intervalo (grados nominales) | 6 | 0 | 6 | -66.4578 | -66.4423 | -66.4121 | -66.3994 | -66.3847 |
| Rock_type | Contexto categórico geológico | 6 | 0 | 0 | — | — | — | — | — |
| Sample_type | Contexto categórico geológico | 6 | 0 | 0 | — | — | — | — | — |
| source_li_unit | Identidad / procedencia / partición | 6 | 0 | 0 | — | — | — | — | — |
| source_li_method | Identidad / procedencia / partición | 6 | 0 | 0 | — | — | — | — | — |
| source_coordinate_crs | Identidad / procedencia / partición | 6 | 0 | 0 | — | — | — | — | — |
| source_li_raw | Identidad / procedencia / partición | 6 | 0 | 6 | 19.96 | 22.845 | 25.3 | 25.6475 | 29.64 |
| approved_for_training | Campo original; semántica según fuente | 6 | 0 | 6 | 0 | 0 | 0 | 0 | 0 |
| SiO2 | Componente mayor / volátil (% masa; verificar base) | 6 | 0 | 6 | 53.19 | 55.555 | 56.035 | 57.085 | 57.44 |
| TiO2 | Componente mayor / volátil (% masa; verificar base) | 6 | 0 | 6 | 1.02 | 1.115 | 1.255 | 1.3875 | 2.12 |
| Al2O3 | Componente mayor / volátil (% masa; verificar base) | 6 | 0 | 6 | 13.74 | 14.01 | 14.67 | 14.835 | 14.91 |
| Fe2O3 | Componente mayor / volátil (% masa; verificar base) | 6 | 0 | 6 | 6.59 | 6.845 | 7.055 | 7.1825 | 9.14 |
| MnO | Componente mayor / volátil (% masa; verificar base) | 6 | 0 | 6 | 0.09 | 0.1 | 0.1 | 0.1 | 0.12 |
| MgO | Componente mayor / volátil (% masa; verificar base) | 6 | 0 | 6 | 6.31 | 6.5 | 6.885 | 7.24 | 7.72 |
| CaO | Componente mayor / volátil (% masa; verificar base) | 6 | 0 | 6 | 5.42 | 5.6625 | 6.055 | 6.395 | 7.39 |
| Na2O | Componente mayor / volátil (% masa; verificar base) | 6 | 0 | 6 | 2.49 | 2.6225 | 2.735 | 2.8625 | 3.02 |
| K2O | Componente mayor / volátil (% masa; verificar base) | 6 | 0 | 6 | 3.56 | 3.635 | 3.655 | 5.0475 | 5.98 |
| P2O5 | Componente mayor / volátil (% masa; verificar base) | 6 | 0 | 6 | 0.42 | 0.5475 | 0.645 | 0.87 | 0.99 |
| Li_icpms | Objetivo/etiqueta Li (ppm) | 6 | 0 | 6 | 19.96 | 22.845 | 25.3 | 25.6475 | 29.64 |
| source_li_censoring | Identidad / procedencia / partición | 6 | 0 | 0 | — | — | — | — | — |
| V_icpms | Traza canónica M1 (ppm; método según fuente) | 6 | 0 | 6 | 139.27 | 142.947 | 148.8 | 154.075 | 208.6 |
| Rb_icpms | Traza canónica M1 (ppm; método según fuente) | 6 | 0 | 6 | 131.55 | 150.312 | 159.29 | 192.89 | 231.34 |
| Sr_icpms | Traza canónica M1 (ppm; método según fuente) | 6 | 0 | 6 | 624.12 | 739.947 | 835.565 | 939.95 | 996.04 |
| Zr_icpms | Traza canónica M1 (ppm; método según fuente) | 6 | 0 | 6 | 240.27 | 257.72 | 287.035 | 460.5 | 546.47 |
| Nb_icpms | Traza canónica M1 (ppm; método según fuente) | 6 | 0 | 6 | 22.03 | 22.69 | 30.62 | 38.5425 | 45.93 |
| Cs_icpms | Traza canónica M1 (ppm; método según fuente) | 6 | 0 | 6 | 3.9 | 6.3525 | 7.185 | 8.6925 | 11.99 |
| Ba_icpms | Traza canónica M1 (ppm; método según fuente) | 6 | 0 | 6 | 884.57 | 985.247 | 1151.45 | 2049.02 | 2552 |
| Hf_icpms | Traza canónica M1 (ppm; método según fuente) | 6 | 0 | 6 | 6.79 | 8.1475 | 9.165 | 12.9125 | 15.68 |
| Ta_icpms | Traza canónica M1 (ppm; método según fuente) | 6 | 0 | 6 | 1.34 | 1.3525 | 1.675 | 2.005 | 2.45 |
| Pb_icpms | Traza canónica M1 (ppm; método según fuente) | 6 | 0 | 6 | 18.69 | 26.1175 | 26.745 | 29.8775 | 33.49 |
| Th_icpms | Traza canónica M1 (ppm; método según fuente) | 6 | 0 | 6 | 15.61 | 16.32 | 17.68 | 19.5275 | 21.36 |
| U_icpms | Traza canónica M1 (ppm; método según fuente) | 6 | 0 | 6 | 3.49 | 3.845 | 4.305 | 4.4875 | 6.28 |
| extra_Be_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 3.46 | 3.57 | 3.75 | 5.4075 | 6.66 |
| extra_Sc_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 18.77 | 20.22 | 21.335 | 21.9775 | 26.07 |
| extra_Cr_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 273.29 | 301.793 | 335.55 | 360.42 | 380.58 |
| extra_Ni_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 78.02 | 102.638 | 127.115 | 158.732 | 176.14 |
| extra_Cu_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 11.09 | 19.625 | 23.21 | 27.1025 | 34.04 |
| extra_Zn_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 96.59 | 98.735 | 103.24 | 107.07 | 130.52 |
| extra_Ga_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 20.29 | 20.33 | 20.655 | 20.995 | 21.84 |
| extra_Y_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 20.1 | 20.4725 | 23.255 | 26.0525 | 26.58 |
| extra_Mo_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 1.57 | 1.745 | 1.915 | 2.2725 | 2.54 |
| extra_La_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 60.88 | 72.7575 | 75.81 | 85.26 | 91.16 |
| extra_Ce_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 114.56 | 136.892 | 142.735 | 164.822 | 179.36 |
| extra_Pr_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 12.32 | 14.8475 | 15.505 | 18.3375 | 19.94 |
| extra_Nd_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 47.96 | 57.11 | 59.485 | 70.6425 | 78.21 |
| extra_Sm_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 8.81 | 10.44 | 11.06 | 13.54 | 15.22 |
| extra_Eu_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 2.43 | 2.92 | 3.09 | 4.2125 | 4.71 |
| extra_Gd_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 9.31 | 11.2475 | 11.635 | 13.875 | 15.32 |
| extra_Tb_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 0.92 | 1.075 | 1.15 | 1.3375 | 1.45 |
| extra_Dy_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 5.14 | 5.69 | 6.235 | 7.26 | 7.69 |
| extra_Ho_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 0.57 | 0.585 | 0.665 | 0.7525 | 0.76 |
| extra_Er_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 2.01 | 2.04 | 2.305 | 2.615 | 2.68 |
| extra_Tm_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 0.26 | 0.2725 | 0.3 | 0.3275 | 0.34 |
| extra_Yb_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 1.6 | 1.645 | 1.855 | 2.0875 | 2.15 |
| extra_Lu_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 0.24 | 0.2525 | 0.28 | 0.3075 | 0.31 |
| extra_Tl_ppm | Campo original; semántica según fuente | 6 | 0 | 6 | 0.46 | 0.5975 | 0.635 | 0.65 | 0.81 |

### lithium_bands.csv

| band | rows |
| --- | --- |
| (-inf, 0.0] | 0 |
| (0.0, 5.0] | 0 |
| (5.0, 10.0] | 0 |
| (10.0, 20.0] | 1 |
| (20.0, 40.0] | 5 |
| (40.0, 60.0] | 0 |
| (60.0, 80.0] | 0 |
| (80.0, 100.0] | 0 |
| (100.0, 126.12] | 0 |
| (126.12, 696.0] | 0 |
| (696.0, inf] | 0 |

### sheet_inventory.csv

| file | inspection | sheet | rows | columns | nonempty_cells | li_mentions |
| --- | --- | --- | --- | --- | --- | --- |
| Shoshonites_Puna-geochemistry-1-whole_rock.xlsx | inspected_unmapped | 1 Samples | 12 | 16 | 99 | 0 |
| Shoshonites_Puna-geochemistry-1-whole_rock.xlsx | inspected_unmapped | 2 Data | 14 | 61 | 492 | 1 |
| Shoshonites_Puna-geochemistry-1-whole_rock.xlsx | inspected_unmapped | 3 Methods | 60 | 8 | 381 | 11 |
| Shoshonites_Puna-geochemistry-1-whole_rock.xlsx | inspected_unmapped | 4 Data Vocabularies | 5372 | 14 | 7672 | 8 |
| Shoshonites_Puna-geochemistry-0_metadata.xlsx | inspected_unmapped | Instructions | 25 | 2 | 25 | 0 |
| Shoshonites_Puna-geochemistry-0_metadata.xlsx | inspected_unmapped | 1 Common Metadata | 127 | 5 | 251 | 1 |
| Shoshonites_Puna-geochemistry-0_metadata.xlsx | inspected_unmapped | 2 Specific Metadata | 66 | 3 | 79 | 0 |
| Shoshonites_Puna-geochemistry-0_metadata.xlsx | inspected_unmapped | 3 CM Vocabularies | 574 | 14 | 1290 | 0 |
| Shoshonites_Puna-geochemistry-0_metadata.xlsx | inspected_unmapped | 4 SM Vocabularies | 5362 | 16 | 7628 | 8 |

### measurement_inventory.csv

| source_dataset | parameter | unit | method_code | canonical_field |
| --- | --- | --- | --- | --- |
| fernandez_turiel_2020 | SiO2 | wt% | 1 | SiO2 |
| fernandez_turiel_2020 | TiO2 | wt% | 1 | TiO2 |
| fernandez_turiel_2020 | Al2O3 | wt% | 1 | Al2O3 |
| fernandez_turiel_2020 | Fe2O3T | wt% | 1 | Fe2O3 |
| fernandez_turiel_2020 | MnO | wt% | 1 | MnO |
| fernandez_turiel_2020 | MgO | wt% | 1 | MgO |
| fernandez_turiel_2020 | CaO | wt% | 1 | CaO |
| fernandez_turiel_2020 | Na2O | wt% | 1 | Na2O |
| fernandez_turiel_2020 | K2O | wt% | 1 | K2O |
| fernandez_turiel_2020 | P2O5 | wt% | 1 | P2O5 |
| fernandez_turiel_2020 | LOI | wt% | 2 | — |
| fernandez_turiel_2020 | Li | mg/kg | 3 | Li_icpms |
| fernandez_turiel_2020 | Be | mg/kg | 3 | — |
| fernandez_turiel_2020 | Sc | mg/kg | 4 | — |
| fernandez_turiel_2020 | V | mg/kg | 4 | V_icpms |
| fernandez_turiel_2020 | Cr | mg/kg | 4 | — |
| fernandez_turiel_2020 | Ni | mg/kg | 4 | — |
| fernandez_turiel_2020 | Cu | mg/kg | 4 | — |
| fernandez_turiel_2020 | Zn | mg/kg | 4 | — |
| fernandez_turiel_2020 | Ga | mg/kg | 4 | — |
| fernandez_turiel_2020 | Rb | mg/kg | 4 | Rb_icpms |
| fernandez_turiel_2020 | Sr | mg/kg | 4 | Sr_icpms |
| fernandez_turiel_2020 | Y | mg/kg | 3 | — |
| fernandez_turiel_2020 | Zr | mg/kg | 4 | Zr_icpms |
| fernandez_turiel_2020 | Nb | mg/kg | 4 | Nb_icpms |
| fernandez_turiel_2020 | Mo | mg/kg | 3 | — |
| fernandez_turiel_2020 | Cs | mg/kg | 3 | Cs_icpms |
| fernandez_turiel_2020 | Ba | mg/kg | 4 | Ba_icpms |
| fernandez_turiel_2020 | La | mg/kg | 3 | — |
| fernandez_turiel_2020 | Ce | mg/kg | 3 | — |
| fernandez_turiel_2020 | Pr | mg/kg | 3 | — |
| fernandez_turiel_2020 | Nd | mg/kg | 3 | — |
| fernandez_turiel_2020 | Sm | mg/kg | 3 | — |
| fernandez_turiel_2020 | Eu | mg/kg | 3 | — |
| fernandez_turiel_2020 | Gd | mg/kg | 3 | — |
| fernandez_turiel_2020 | Tb | mg/kg | 3 | — |
| fernandez_turiel_2020 | Dy | mg/kg | 3 | — |
| fernandez_turiel_2020 | Ho | mg/kg | 3 | — |
| fernandez_turiel_2020 | Er | mg/kg | 3 | — |
| fernandez_turiel_2020 | Tm | mg/kg | 3 | — |
| fernandez_turiel_2020 | Yb | mg/kg | 3 | — |
| fernandez_turiel_2020 | Lu | mg/kg | 3 | — |
| fernandez_turiel_2020 | Hf | mg/kg | 4 | Hf_icpms |
| fernandez_turiel_2020 | Ta | mg/kg | 3 | Ta_icpms |
| fernandez_turiel_2020 | Tl | mg/kg | 3 | — |
| fernandez_turiel_2020 | Pb | mg/kg | 4 | Pb_icpms |
| fernandez_turiel_2020 | Th | mg/kg | 4 | Th_icpms |
| fernandez_turiel_2020 | U | mg/kg | 3 | U_icpms |
| fernandez_turiel_2020 | Sr87_Sr86 | — | 4 | — |
| fernandez_turiel_2020 | Nd143_Nd144 | — | 5 | — |
| fernandez_turiel_2020 | E_Nd(T) | — | 6 | — |
| fernandez_turiel_2020 | Pb206_Pb204 | — | 7 | — |
| fernandez_turiel_2020 | Pb207_Pb204 | — | 8 | — |
| fernandez_turiel_2020 | Pb208_Pb204 | — | 9 | — |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_1/experiments/data_sources/profiles/fernandez_turiel_2020/eda_20261128T111104_334149Z_a38d1c8b/manifest.json | Presente |
| results/model_1/experiments/data_sources/profiles/fernandez_turiel_2020/eda_20261128T111104_334149Z_a38d1c8b/tables/censoring.json | Presente |
| results/model_1/experiments/data_sources/profiles/fernandez_turiel_2020/eda_20261128T111104_334149Z_a38d1c8b/tables/feature_profiles.csv | Presente |
| results/model_1/experiments/data_sources/profiles/fernandez_turiel_2020/eda_20261128T111104_334149Z_a38d1c8b/tables/historical_identity_flags.json | Presente |
| results/model_1/experiments/data_sources/profiles/fernandez_turiel_2020/eda_20261128T111104_334149Z_a38d1c8b/tables/li_cell_inventory.csv | Presente |
| results/model_1/experiments/data_sources/profiles/fernandez_turiel_2020/eda_20261128T111104_334149Z_a38d1c8b/tables/lithium_bands.csv | Presente |
| results/model_1/experiments/data_sources/profiles/fernandez_turiel_2020/eda_20261128T111104_334149Z_a38d1c8b/tables/measurement_inventory.csv | Presente |
| results/model_1/experiments/data_sources/profiles/fernandez_turiel_2020/eda_20261128T111104_334149Z_a38d1c8b/tables/review_rows.csv | Presente |
| results/model_1/experiments/data_sources/profiles/fernandez_turiel_2020/eda_20261128T111104_334149Z_a38d1c8b/tables/sheet_inventory.csv | Presente |

## Retiro formal del catálogo

| Campo | Valor |
| --- | --- |
| source | fernandez_turiel_2020 |
| disposition | rejected |
| all_uses_closed | True |
| reason | Six well-traced whole-rock rows, none compatible in prior five-fold chemical preflight and none above 40 ppm. |
| decision_reference | M1 final data refinement, 28/11/2026: approved preparation plan; M1_FUENTES_Y_CIERRE.md and M1_CIERRE_DATOS_RESULTADOS.md |
| date_utc | 2026-11-28T12:37:05.230999+00:00 |
| profile_manifest_sha256 | f23303da6f4c703197e52d88999614e0230bc77ff264fb9e19cb768528b57e98 |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| results/model_1/experiments/data_sources/catalog/retired/fernandez_turiel_2020.json | 3824 | 9494d0b0ded703e76bed66dc206767c4ccefe620d81ab3cd317c0a6d1c0a886b |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| data/raw/model_1/research/directed/fernandez_turiel_2020/Shoshonites_Puna-geochemistry-0_metadata.xlsx | 175555 | 4aa129fa5930313d892ceee79f98f59773a3ede672abcd8d45bf2c2d9f5afa56 |
| data/raw/model_1/research/directed/fernandez_turiel_2020/Shoshonites_Puna-geochemistry-1-whole_rock.xlsx | 153043 | 4338150d9b3822a4e1cf7ef1f91283e98b4ec44fac3caf5ade9da8df0b831e45 |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_2/experiments/data_sources/profiles/eda_20261201T173029_764891Z_93f1173b/tables/fernandez_turiel_2020_site_screen.csv | Presente |

## Diagnóstico descriptivo complementario

Fuente leída: results/model_1/experiments/data_sources/profiles/fernandez_turiel_2020/eda_20261128T111104_334149Z_a38d1c8b/tables/review_rows.csv. Spearman por pares numéricos finitos, sin imputación, mínimo 10 pares y variabilidad no nula. Se muestran hasta 12 asociaciones por magnitud absoluta entre campos químicos/espectrales reconocidos y Li. Es una descripción de la tabla completa, no selección de predictores ni estimación de generalización. La asociación puede reflejar fuente, composición o dependencia espacial; no demuestra causalidad.

No hay campos reconocidos con soporte suficiente para este resumen; no se imputan asociaciones.

### Distribución por Rock_type

1 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| trachytic_rock | 6 |

### Distribución por source_publication

1 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| 10.20350/DIGITALCSIC/10527 | 6 |

### Distribución por source_dataset

1 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| fernandez_turiel_2020 | 6 |

## Registros históricos recuperados

- [M1_FUENTES_Y_CIERRE.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_FUENTES_Y_CIERRE.md)
- [M1_CIERRE_DATOS_RESULTADOS.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_CIERRE_DATOS_RESULTADOS.md)
- [M2_EDA_INTEGRAL_20261201.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
