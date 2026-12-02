# Macusani 2025 - geoquímica primaria

**Estado:** cuarentena M1 por exposición y compatibilidad; excluido en M2 por transferencia de concentración. No es un descarte formal en el catálogo de retiros M1.

## Contexto y decisión

Abat et al. (2025), Macusani SE Perú, https://doi.org/10.60520/IEDA/113778; https://ecl.earthchem.org/view.php?id=3778. Investigación editorial relacionada https://doi.org/10.1093/petrology/egaf041. Roca volcánica, intrusiva y mena sedimentaria; XRF e ICP-MS según ficha y método. La concentración extrema no implica error analítico.

El original contiene 29 registros, 22 Li positivos (310–4160 ppm), ocho con Li y QC de óxidos, 20 posibles duplicados. La publicación [30009] ya está expuesta en GEOROC. No se confunden las filas ya presentes históricamente con una nueva admisión. La fuente nueva no resuelve independencia ni soporte del dominio final 6–43 ppm. Conservar originales y exposición, sin concatenar automáticamente.
## Registro científico recuperado

[Dataset IEDA](https://doi.org/10.60520/IEDA/113778),
[EarthChem 3778](https://ecl.earthchem.org/view.php?id=3778), CC BY 4.0,
[Ramirez-Briones et al.](https://doi.org/10.1093/petrology/egaf041).
La ficha confirma XRF mayores, ICP-MS trazas y distintos métodos isotópicos.
- Clave macusani_2025; 3778-1_EC_BulkSample_Analyses_TorroetalMACUSANI.xlsx,
  SHA256 ee8a26efb260015035930bc5199e4f94fd078b8dabccfd839aaeec9305ba1666.
  29 registros, 22 Li numérico positivo 310–4160 µg/g = ppm, ocho con Li y
  suma completa de óxidos 94–102, ninguna dentro del rango académico.
  20 posibles duplicados; 29 bloqueados por publicación [30009] ya presente
  en GEOROC. Método código 3 de Li, no atribuir certeza fila por fila solo
  por ficha. Incluye mena sedimentaria/roca volcánica e intrusiva.
- Uso: verificación, armonización diagnóstica y auditoría. Alta autoridad
  y datos primarios identificables; no independientes ni adecuados al rango
  académico. Cuarentena, no usar en cierre.
- Evidencia común Puna/Macusani:
  results/generalization/model_1_directed_whole_rock_audit/20261126T205508_dccd2ea0,
  manifiesto 61c1e6c083019ff21ab16cbb54961c864c025d4e571661dd52147f9f933d97ce,
  seis tablas validadas localmente en preflight.

Procedencia: [M1_FUENTES_Y_CIERRE.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_FUENTES_Y_CIERRE.md). Las rutas del registro son históricas.

## Perfil EDA recuperado

Ejecución eda_20261128T111105_888836Z_9c740088. Perfil persistido, no un nuevo ajuste. Conteos de la vista candidata, no del original completo.

| Variable | Papel | Presentes | Ausentes | Num. finitos | Mín. | Q25 | Mediana | Q75 | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| source_dataset | Identidad / procedencia / partición | 29 | 0 | 0 | — | — | — | — | — |
| source_sample | Identidad / procedencia / partición | 29 | 0 | 0 | — | — | — | — | — |
| source_publication | Identidad / procedencia / partición | 29 | 0 | 0 | — | — | — | — | — |
| sample_excel_row | Campo original; semántica según fuente | 29 | 0 | 29 | 8 | 15 | 22 | 29 | 36 |
| analysis_excel_row | Campo original; semántica según fuente | 29 | 0 | 29 | 7 | 14 | 21 | 28 | 35 |
| source_unique_id | Identidad / procedencia / partición | 29 | 0 | 0 | — | — | — | — | — |
| Latitude | Coordenada/intervalo (grados nominales) | 29 | 0 | 29 | -14.108 | -14.0024 | -14.0023 | -14.0003 | -13.996 |
| Longitude | Coordenada/intervalo (grados nominales) | 29 | 0 | 29 | -70.7722 | -70.6829 | -70.6717 | -70.6691 | -70.6524 |
| Rock_type | Contexto categórico geológico | 29 | 0 | 0 | — | — | — | — | — |
| Sample_type | Contexto categórico geológico | 29 | 0 | 0 | — | — | — | — | — |
| source_li_unit | Identidad / procedencia / partición | 29 | 0 | 0 | — | — | — | — | — |
| source_li_method | Identidad / procedencia / partición | 29 | 0 | 0 | — | — | — | — | — |
| source_coordinate_crs | Identidad / procedencia / partición | 29 | 0 | 0 | — | — | — | — | — |
| source_li_raw | Identidad / procedencia / partición | 29 | 0 | 22 | 310 | 622.5 | 1350 | 3305 | 4160 |
| approved_for_training | Campo original; semántica según fuente | 29 | 0 | 29 | 0 | 0 | 0 | 0 | 0 |
| SiO2 | Componente mayor / volátil (% masa; verificar base) | 27 | 2 | 27 | 60.4194 | 69.0804 | 70.8483 | 72.8053 | 75.1297 |
| TiO2 | Componente mayor / volátil (% masa; verificar base) | 27 | 2 | 27 | 0.03429 | 0.0539372 | 0.0562148 | 0.169875 | 0.435423 |
| Al2O3 | Componente mayor / volátil (% masa; verificar base) | 27 | 2 | 27 | 13.4719 | 14.5471 | 15.4285 | 16.7392 | 20.0706 |
| Fe2O3 | Componente mayor / volátil (% masa; verificar base) | 27 | 2 | 27 | 0.448685 | 0.60561 | 0.63218 | 0.872791 | 2.59692 |
| MnO | Componente mayor / volátil (% masa; verificar base) | 27 | 2 | 27 | 0.0165458 | 0.0436259 | 0.0688139 | 0.0784545 | 0.113464 |
| MgO | Componente mayor / volátil (% masa; verificar base) | 15 | 14 | 15 | 0.0233485 | 0.0542539 | 0.316152 | 0.470179 | 1.99162 |
| CaO | Componente mayor / volátil (% masa; verificar base) | 27 | 2 | 27 | 0.0514959 | 0.153789 | 0.3893 | 0.814701 | 1.49751 |
| Na2O | Componente mayor / volátil (% masa; verificar base) | 27 | 2 | 27 | 0.876692 | 2.99196 | 3.24787 | 3.58334 | 4.54511 |
| K2O | Componente mayor / volátil (% masa; verificar base) | 27 | 2 | 27 | 1.26306 | 3.60638 | 3.76428 | 4.60498 | 6.80411 |
| P2O5 | Componente mayor / volátil (% masa; verificar base) | 27 | 2 | 27 | 0.0688552 | 0.259399 | 0.350486 | 0.542321 | 0.812332 |
| Li_icpms | Objetivo/etiqueta Li (ppm) | 22 | 7 | 22 | 310 | 622.5 | 1350 | 3305 | 4160 |
| source_li_censoring | Identidad / procedencia / partición | 29 | 0 | 0 | — | — | — | — | — |
| V_icpms | Traza canónica M1 (ppm; método según fuente) | 22 | 7 | 22 | 0.0854252 | 0.247489 | 0.896697 | 5.55935 | 32.1179 |
| Rb_icpms | Traza canónica M1 (ppm; método según fuente) | 27 | 2 | 27 | 349.653 | 485.928 | 1246.13 | 1494.37 | 2176.59 |
| Sr_icpms | Traza canónica M1 (ppm; método según fuente) | 27 | 2 | 27 | 10.4484 | 17.6516 | 30.6337 | 130.676 | 198.094 |
| Zr_icpms | Traza canónica M1 (ppm; método según fuente) | 27 | 2 | 27 | 35.0594 | 43.7715 | 50.7335 | 115.84 | 714.517 |
| Nb_icpms | Traza canónica M1 (ppm; método según fuente) | 27 | 2 | 27 | 10.5716 | 15.2589 | 45.3787 | 50.4935 | 59.579 |
| Cs_icpms | Traza canónica M1 (ppm; método según fuente) | 27 | 2 | 27 | 22.4678 | 92.6759 | 301.976 | 596.538 | 8992.98 |
| Ba_icpms | Traza canónica M1 (ppm; método según fuente) | 27 | 2 | 27 | 15.0735 | 26.7217 | 121.869 | 364.622 | 1429.07 |
| Hf_icpms | Traza canónica M1 (ppm; método según fuente) | 27 | 2 | 27 | 1.57042 | 1.81391 | 2.12668 | 3.29695 | 17.2994 |
| Ta_icpms | Traza canónica M1 (ppm; método según fuente) | 27 | 2 | 27 | 1.79543 | 3.41812 | 30.098 | 32.7728 | 39.2417 |
| Pb_icpms | Traza canónica M1 (ppm; método según fuente) | 27 | 2 | 27 | 16.9737 | 26.3801 | 30.818 | 57.0583 | 198.623 |
| Th_icpms | Traza canónica M1 (ppm; método según fuente) | 27 | 2 | 27 | 1.98428 | 2.97229 | 3.17094 | 8.46851 | 34.1398 |
| U_icpms | Traza canónica M1 (ppm; método según fuente) | 27 | 2 | 27 | 6.66541 | 12.116 | 15.3561 | 17.1731 | 27.8503 |
| extra_Be_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 11.063 | 26.4451 | 70.9727 | 105.6 | 270.719 |
| extra_B_ppm | Campo original; semántica según fuente | 17 | 12 | 17 | 200 | 400 | 600 | 1500 | 2100 |
| extra_Mg_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 127.131 | 189.706 | 299.792 | 1043.47 | 11727.1 |
| extra_Sc_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 1.45959 | 1.80981 | 1.96191 | 3.02586 | 7.77262 |
| extra_Cr_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 3.36959 | 7.23193 | 8.57175 | 10.8967 | 110.777 |
| extra_Mn_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 98.1047 | 147.993 | 552.75 | 602.413 | 869.576 |
| extra_Ni_ppm | Campo original; semántica según fuente | 17 | 12 | 17 | 1.37839 | 2.36826 | 4.10676 | 5.72821 | 8.08155 |
| extra_Co_ppm | Campo original; semántica según fuente | 1 | 28 | 1 | 5.81666 | 5.81666 | 5.81666 | 5.81666 | 5.81666 |
| extra_Cu_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 9.14128 | 16.3271 | 24.0545 | 34.1548 | 57.4016 |
| extra_Zn_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 8.45622 | 58.6929 | 75.9763 | 85.9842 | 120.197 |
| extra_Ga_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 20.9393 | 23.4646 | 28.8788 | 31.8419 | 38.76 |
| extra_Ge_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 1.34401 | 1.84109 | 2.76799 | 4.84577 | 6.51026 |
| extra_As_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 5.11511 | 16.7992 | 42.2015 | 61.0789 | 148.884 |
| extra_Y_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 4.2558 | 5.17531 | 7.44603 | 11.2341 | 48.1102 |
| extra_Mo_ppm | Campo original; semántica según fuente | 14 | 15 | 14 | 0.507697 | 0.736972 | 0.926314 | 1.45754 | 1.96884 |
| extra_Ti_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 218.237 | 315.343 | 341.464 | 902.437 | 2907.17 |
| extra_Sn_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 15.5823 | 27.021 | 195.698 | 225.289 | 274.42 |
| extra_Sb_ppm | Campo original; semántica según fuente | 14 | 15 | 14 | 0.18013 | 0.736088 | 1.79663 | 2.77385 | 8.18271 |
| extra_Se_ppm | Campo original; semántica según fuente | 16 | 13 | 16 | 0.60983 | 1.39748 | 2.59605 | 4.70958 | 12.0483 |
| extra_Te_ppm | Campo original; semántica según fuente | 12 | 17 | 12 | 0.233434 | 0.385062 | 0.485114 | 0.534841 | 1.43136 |
| extra_La_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 2.34978 | 3.52098 | 3.70124 | 15.4917 | 34.1105 |
| extra_Ce_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 5.38258 | 7.61546 | 8.56545 | 31.8443 | 78.5101 |
| extra_Pr_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.526483 | 0.867122 | 0.980523 | 3.60941 | 10.3472 |
| extra_Nd_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 2.13899 | 3.14556 | 3.32777 | 12.6471 | 43.9297 |
| extra_Sm_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.427182 | 0.809365 | 0.936418 | 2.82968 | 9.09783 |
| extra_Eu_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.0192295 | 0.0396133 | 0.0503024 | 0.466543 | 1.60807 |
| extra_Gd_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.310126 | 0.726055 | 0.89574 | 1.97218 | 5.811 |
| extra_Tb_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.085068 | 0.123429 | 0.149748 | 0.271545 | 0.673411 |
| extra_Dy_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.435414 | 0.777605 | 0.874559 | 1.43171 | 3.15765 |
| extra_Ho_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.063917 | 0.129224 | 0.152629 | 0.260928 | 0.53361 |
| extra_Er_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.256166 | 0.374556 | 0.415817 | 0.649816 | 1.40088 |
| extra_Tm_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.0196817 | 0.0582457 | 0.0684942 | 0.100881 | 0.150844 |
| extra_Yb_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.225432 | 0.46298 | 0.552381 | 0.606484 | 1.27232 |
| extra_Lu_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.048374 | 0.0620523 | 0.0687099 | 0.089104 | 0.178813 |
| extra_W_ppm | Campo original; semántica según fuente | 21 | 8 | 21 | 5.63991 | 36.9202 | 61.0814 | 70.742 | 76.5673 |
| extra_Tl_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.0112719 | 0.0382541 | 0.100388 | 0.1398 | 0.895716 |
| extra_Bi_ppm | Campo original; semántica según fuente | 27 | 2 | 27 | 0.143999 | 0.312005 | 0.988511 | 1.74114 | 30.4482 |
| extra_F_ppm | Campo original; semántica según fuente | 20 | 9 | 20 | 1460 | 2200 | 11600 | 16075 | 19800 |
| extra_Cl_ppm | Campo original; semántica según fuente | 17 | 12 | 17 | 80 | 130 | 140 | 290 | 790 |

### lithium_bands.csv

| band | rows |
| --- | --- |
| (-inf, 0.0] | 0 |
| (0.0, 5.0] | 0 |
| (5.0, 10.0] | 0 |
| (10.0, 20.0] | 0 |
| (20.0, 40.0] | 0 |
| (40.0, 60.0] | 0 |
| (60.0, 80.0] | 0 |
| (80.0, 100.0] | 0 |
| (100.0, 126.12] | 0 |
| (126.12, 696.0] | 6 |
| (696.0, inf] | 16 |

### sheet_inventory.csv

| file | inspection | sheet | rows | columns | nonempty_cells | li_mentions |
| --- | --- | --- | --- | --- | --- | --- |
| 3778-1_EC_BulkSample_Analyses_TorroetalMACUSANI.xlsx | inspected_unmapped | 1 Data Source | 21 | 3 | 40 | 2 |
| 3778-1_EC_BulkSample_Analyses_TorroetalMACUSANI.xlsx | inspected_unmapped | 2 Samples | 36 | 11 | 317 | 0 |
| 3778-1_EC_BulkSample_Analyses_TorroetalMACUSANI.xlsx | inspected_unmapped | 3 Data | 35 | 84 | 2319 | 1 |
| 3778-1_EC_BulkSample_Analyses_TorroetalMACUSANI.xlsx | inspected_unmapped | 4 Primary Analytical Metadata | 82 | 15 | 865 | 1 |
| 3778-1_EC_BulkSample_Analyses_TorroetalMACUSANI.xlsx | inspected_unmapped | 5 Method-specific Metadata | 82 | 20 | 234 | 1 |

### measurement_inventory.csv

| source_dataset | parameter | unit | method_code | canonical_field |
| --- | --- | --- | --- | --- |
| macusani_2025 | SiO2 | wt% | 1 | SiO2 |
| macusani_2025 | TiO2 | wt% | 1 | TiO2 |
| macusani_2025 | Al2O3 | wt% | 1 | Al2O3 |
| macusani_2025 | Fe2O3 | wt% | 1 | Fe2O3 |
| macusani_2025 | MnO | wt% | 1 | MnO |
| macusani_2025 | MgO | wt% | 1 | MgO |
| macusani_2025 | CaO | wt% | 1 | CaO |
| macusani_2025 | Na2O | wt% | 1 | Na2O |
| macusani_2025 | K2O | wt% | 1 | K2O |
| macusani_2025 | P2O5 | wt% | 1 | P2O5 |
| macusani_2025 | LOI | wt% | 2 | — |
| macusani_2025 | Total | wt% | 8 | — |
| macusani_2025 | Li | ug/g | 3 | Li_icpms |
| macusani_2025 | Be | ug/g | 4 | — |
| macusani_2025 | B | ug/g | 3 | — |
| macusani_2025 | Mg | ug/g | 4 | — |
| macusani_2025 | Sc | ug/g | 4 | — |
| macusani_2025 | V | ug/g | 4 | V_icpms |
| macusani_2025 | Cr | ug/g | 4 | — |
| macusani_2025 | Mn | ug/g | 4 | — |
| macusani_2025 | Ni | ug/g | 4 | — |
| macusani_2025 | Co | ug/g | 4 | — |
| macusani_2025 | Cu | ug/g | 4 | — |
| macusani_2025 | Zn | ug/g | 4 | — |
| macusani_2025 | Ga | ug/g | 4 | — |
| macusani_2025 | Ge | ug/g | 4 | — |
| macusani_2025 | As | ug/g | 4 | — |
| macusani_2025 | Rb | ug/g | 4 | Rb_icpms |
| macusani_2025 | Sr | ug/g | 4 | Sr_icpms |
| macusani_2025 | Y | ug/g | 4 | — |
| macusani_2025 | Zr | ug/g | 4 | Zr_icpms |
| macusani_2025 | Nb | ug/g | 4 | Nb_icpms |
| macusani_2025 | Mo | ug/g | 4 | — |
| macusani_2025 | Ti | ug/g | 4 | — |
| macusani_2025 | Sn | ug/g | 4 | — |
| macusani_2025 | Sb | ug/g | 4 | — |
| macusani_2025 | Se | ug/g | 4 | — |
| macusani_2025 | Te | ug/g | 4 | — |
| macusani_2025 | Cs | ug/g | 4 | Cs_icpms |
| macusani_2025 | Ba | ug/g | 4 | Ba_icpms |
| macusani_2025 | La | ug/g | 4 | — |
| macusani_2025 | Ce | ug/g | 4 | — |
| macusani_2025 | Pr | ug/g | 4 | — |
| macusani_2025 | Nd | ug/g | 4 | — |
| macusani_2025 | Sm | ug/g | 4 | — |
| macusani_2025 | Eu | ug/g | 4 | — |
| macusani_2025 | Gd | ug/g | 4 | — |
| macusani_2025 | Tb | ug/g | 4 | — |
| macusani_2025 | Dy | ug/g | 4 | — |
| macusani_2025 | Ho | ug/g | 4 | — |
| macusani_2025 | Er | ug/g | 4 | — |
| macusani_2025 | Tm | ug/g | 4 | — |
| macusani_2025 | Yb | ug/g | 4 | — |
| macusani_2025 | Lu | ug/g | 4 | — |
| macusani_2025 | Hf | ug/g | 4 | Hf_icpms |
| macusani_2025 | Ta | ug/g | 4 | Ta_icpms |
| macusani_2025 | W | ug/g | 4 | — |
| macusani_2025 | Tl | ug/g | 4 | — |
| macusani_2025 | Pb | ug/g | 4 | Pb_icpms |
| macusani_2025 | Bi | ug/g | 4 | — |
| macusani_2025 | Th | ug/g | 4 | Th_icpms |
| macusani_2025 | U | ug/g | 4 | U_icpms |
| macusani_2025 | F | ug/g | 5 | — |
| macusani_2025 | Cl | ug/g | 5 | — |
| macusani_2025 | Sr87_Sr86 | — | 6 | — |
| macusani_2025 | Sr87_Sr86_2SD | — | 6 | — |
| macusani_2025 | Nd143_Nd144 | — | 6 | — |
| macusani_2025 | Nd143_Nd144_2SD | — | 6 | — |
| macusani_2025 | Nd145_Nd144 | — | 6 | — |
| macusani_2025 | Nd145_Nd144_2SD | — | 6 | — |
| macusani_2025 | Pb206_Pb204 | — | 7 | — |
| macusani_2025 | Pb206_Pb204_SD | — | 7 | — |
| macusani_2025 | Pb207_Pb204 | — | 7 | — |
| macusani_2025 | Pb207_Pb204_SD | — | 7 | — |
| macusani_2025 | Pb208_Pb204 | — | 7 | — |
| macusani_2025 | Pb208_Pb204_SD | — | 7 | — |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_1/experiments/data_sources/profiles/macusani_2025/eda_20261128T111105_888836Z_9c740088/manifest.json | Presente |
| results/model_1/experiments/data_sources/profiles/macusani_2025/eda_20261128T111105_888836Z_9c740088/tables/censoring.json | Presente |
| results/model_1/experiments/data_sources/profiles/macusani_2025/eda_20261128T111105_888836Z_9c740088/tables/feature_profiles.csv | Presente |
| results/model_1/experiments/data_sources/profiles/macusani_2025/eda_20261128T111105_888836Z_9c740088/tables/historical_identity_flags.json | Presente |
| results/model_1/experiments/data_sources/profiles/macusani_2025/eda_20261128T111105_888836Z_9c740088/tables/li_cell_inventory.csv | Presente |
| results/model_1/experiments/data_sources/profiles/macusani_2025/eda_20261128T111105_888836Z_9c740088/tables/lithium_bands.csv | Presente |
| results/model_1/experiments/data_sources/profiles/macusani_2025/eda_20261128T111105_888836Z_9c740088/tables/measurement_inventory.csv | Presente |
| results/model_1/experiments/data_sources/profiles/macusani_2025/eda_20261128T111105_888836Z_9c740088/tables/review_rows.csv | Presente |
| results/model_1/experiments/data_sources/profiles/macusani_2025/eda_20261128T111105_888836Z_9c740088/tables/sheet_inventory.csv | Presente |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| data/raw/model_1/research/directed/macusani_2025/3778-1_EC_BulkSample_Analyses_TorroetalMACUSANI.xlsx | 60922 | ee8a26efb260015035930bc5199e4f94fd078b8dabccfd839aaeec9305ba1666 |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_2/experiments/data_sources/profiles/eda_20261201T173029_764891Z_93f1173b/tables/macusani_2025_site_screen.csv | Presente |

## Diagnóstico descriptivo complementario

Fuente leída: results/model_1/experiments/data_sources/profiles/macusani_2025/eda_20261128T111105_888836Z_9c740088/tables/review_rows.csv. Spearman por pares numéricos finitos, sin imputación, mínimo 10 pares y variabilidad no nula. Se muestran hasta 12 asociaciones por magnitud absoluta entre campos químicos/espectrales reconocidos y Li. Es una descripción de la tabla completa, no selección de predictores ni estimación de generalización. La asociación puede reflejar fuente, composición o dependencia espacial; no demuestra causalidad.

| Variable | Pares finitos | Spearman |
| --- | --- | --- |
| Rb_icpms | 20 | 0.915382 |
| Th_icpms | 20 | -0.876269 |
| TiO2 | 20 | -0.802557 |
| MgO | 11 | -0.783601 |
| Sr_icpms | 20 | -0.752163 |
| Fe2O3 | 20 | -0.727341 |
| V_icpms | 16 | -0.70493 |
| Ba_icpms | 20 | -0.675442 |
| Pb_icpms | 20 | -0.67469 |
| Ta_icpms | 20 | 0.670929 |
| Cs_icpms | 20 | 0.64686 |
| CaO | 20 | -0.644603 |

### Distribución por Rock_type

4 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| Tuffaceous mudstone | 12 |
| Ash-flow tuff | 8 |
| Volcaniclastic breccia | 6 |
| Granite | 3 |

### Distribución por source_publication

1 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| 10.1093/petrology/egaf041 | 29 |

### Distribución por source_dataset

1 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| macusani_2025 | 29 |

## Registros históricos recuperados

- [M1_FUENTES_Y_CIERRE.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_FUENTES_Y_CIERRE.md)
- [M1_CIERRE_DATOS_RESULTADOS.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_CIERRE_DATOS_RESULTADOS.md)
- [M2_EDA_INTEGRAL_20261201.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
