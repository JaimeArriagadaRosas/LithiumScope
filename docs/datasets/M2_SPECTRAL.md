# M2 Spectral - población derivada y etiquetas

**Estado:** conjunto derivado de desarrollo M2; 759 registros, 755 elegibles TRAIN y 81 grupos.

## Identidad y composición

Asocia Li medido de roca con parches Sentinel-2. Cohorte congelada 706 observaciones y 66 grupos; ampliación histórica 783 (706 + 77 provisionales) es otro experimento. En diciembre: 60 sitios seleccionados Andean Arc, 53 adquiridos para desarrollo provisional, siete rechazados. Cero nuevas filas certificadas en campo. No se suman los 77 históricos a los 759 finales.

## Variables y etiquetas

Manifest histórico de ocho campos; final agrega procedencia y verificación. Extractor 126 → 170 descriptores; variante 164 retira alias. Li_icpms define clase por cuantil TRAIN 0,75, no predictor. Corte histórico 21,6 ppm; fit final híbrido 22,25 ppm. Coordenadas verificadas se utilizan en componente geográfico, no son características espectrales.

## EDA, tratamiento y aporte

516 firmas espectrales distintas, 25 sitios conflictivos con 77 observaciones en revisión de identidad, 16 filas QA95 deficientes, 267 pares altamente correlacionados. 12 filas históricas recuperadas en copia separada. 408 contratos de tratamiento (ponderación, agregación, remuestreo, representaciones), no datasets independientes. Referencia y sitio+grupo con V4/V4 sin alias se seleccionaron para competencia. Preparación con cero fits.

Híbrido ET final: AUC media 0,659163, AP 0,477898, Brier 0,182272, BA 0,638506; candidato para revisión. El aumento de grupos 66→81 es aporte de población, no efecto causal demostrado sobre métricas. No existe holdout independiente certificado.

## Reconstrucción

Manifest histórico y final, QA, asignaciones, procedencia, tratamientos, matriz extraída y hash. No reconstruir los 77 a partir de nombres ni cambiar píxeles sin registrar escena.
Lectura: data/processed/model_2/training_manifest.csv; codificación utf-8-sig.

## Distribución descriptiva de litio

| Estadístico | Valor |
| --- | --- |
| Campo | Li_icpms |
| Filas | 706 |
| Numéricos finitos | 706 |
| Positivos | 706 |
| Cero | 0 |
| Negativos | 0 |
| Media | 18.2319 |
| SD muestral | 10.466 |
| Mínimo | 3.4 |
| Q25 | 11.725 |
| Mediana | 16.05 |
| Q75 | 21.6 |
| Q95 | 37.825 |
| Máximo | 100.6 |

| Intervalo (ppm) | Filas |
| --- | --- |
| (-inf, 0.0] | 0 |
| (0.0, 5.0] | 6 |
| (5.0, 10.0] | 114 |
| (10.0, 20.0] | 364 |
| (20.0, 40.0] | 196 |
| (40.0, 60.0] | 20 |
| (60.0, 80.0] | 3 |
| (80.0, 100.0] | 2 |
| (100.0, 696.0] | 1 |
| (696.0, inf] | 0 |

Se resume el campo leído; no es una población admitida por ese solo hecho.

## Diccionario y perfil de variables — training_manifest.csv

Lectura descriptiva local: 706 filas y 8 columnas. Presentes/ausentes según lector; numéricos finitos por coerción estricta, sin imputación ni sustitución de censura. Un texto censurado puede estar presente pero no ser numérico. Las unidades nominales no certifican el método de cada fila.

| Variable | Papel / unidad | Tipo leído | Presentes | Ausentes | Num. finitos | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sample_id | Identidad / procedencia / partición | str | 706 | 0 | 0 | — | — | — |
| Li_icpms | Objetivo/etiqueta Li (ppm) | float64 | 706 | 0 | 706 | 3.4 | 16.05 | 100.6 |
| longitude | Coordenada/intervalo (grados nominales) | float64 | 706 | 0 | 706 | -74.516 | -69.601 | -67.639 |
| latitude | Coordenada/intervalo (grados nominales) | float64 | 706 | 0 | 706 | -26.596 | -18.083 | -13.408 |
| spatial_group | Identidad / procedencia / partición | str | 706 | 0 | 0 | — | — | — |
| image_path | Edad/contexto; unidad según encabezado | str | 706 | 0 | 0 | — | — | — |
| sentinel_scene_id | Campo original; semántica según fuente | str | 706 | 0 | 0 | — | — | — |
| sentinel_cloud_cover | Campo original; semántica según fuente | float64 | 706 | 0 | 706 | 3e-06 | 0.002741 | 7.39821 |

Lectura: results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/prepared_manifest.csv; codificación utf-8-sig.

## Distribución descriptiva de litio

| Estadístico | Valor |
| --- | --- |
| Campo | Li_icpms |
| Filas | 759 |
| Numéricos finitos | 759 |
| Positivos | 759 |
| Cero | 0 |
| Negativos | 0 |
| Media | 18.6465 |
| SD muestral | 10.7652 |
| Mínimo | 3.4 |
| Q25 | 11.9 |
| Mediana | 16.2 |
| Q75 | 22.25 |
| Q95 | 38.2 |
| Máximo | 100.6 |

| Intervalo (ppm) | Filas |
| --- | --- |
| (-inf, 0.0] | 0 |
| (0.0, 5.0] | 6 |
| (5.0, 10.0] | 117 |
| (10.0, 20.0] | 386 |
| (20.0, 40.0] | 219 |
| (40.0, 60.0] | 24 |
| (60.0, 80.0] | 4 |
| (80.0, 100.0] | 2 |
| (100.0, 696.0] | 1 |
| (696.0, inf] | 0 |

Se resume el campo leído; no es una población admitida por ese solo hecho.

## Diccionario y perfil de variables — prepared_manifest.csv

Lectura descriptiva local: 759 filas y 14 columnas. Presentes/ausentes según lector; numéricos finitos por coerción estricta, sin imputación ni sustitución de censura. Un texto censurado puede estar presente pero no ser numérico. Las unidades nominales no certifican el método de cada fila.

| Variable | Papel / unidad | Tipo leído | Presentes | Ausentes | Num. finitos | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sample_id | Identidad / procedencia / partición | str | 759 | 0 | 0 | — | — | — |
| Li_icpms | Objetivo/etiqueta Li (ppm) | float64 | 759 | 0 | 759 | 3.4 | 16.2 | 100.6 |
| longitude | Coordenada/intervalo (grados nominales) | float64 | 759 | 0 | 759 | -74.516 | -69.593 | -67.639 |
| latitude | Coordenada/intervalo (grados nominales) | float64 | 759 | 0 | 759 | -26.596 | -18.092 | -13.408 |
| spatial_group | Identidad / procedencia / partición | str | 759 | 0 | 0 | — | — | — |
| image_path | Edad/contexto; unidad según encabezado | str | 759 | 0 | 0 | — | — | — |
| sentinel_scene_id | Campo original; semántica según fuente | str | 759 | 0 | 0 | — | — | — |
| sentinel_cloud_cover | Campo original; semántica según fuente | float64 | 759 | 0 | 759 | 3e-06 | 0.003588 | 9.08533 |
| sentinel_datetime | Campo original; semántica según fuente | str | 53 | 706 | 0 | — | — | — |
| source_dataset | Identidad / procedencia / partición | str | 53 | 706 | 0 | — | — | — |
| source_citation | Identidad / procedencia / partición | str | 53 | 706 | 0 | — | — | — |
| source_unique_id | Identidad / procedencia / partición | float64 | 53 | 706 | 53 | 57427 | 422657 | 2.54362e+06 |
| coordinate_verification | Campo original; semántica según fuente | str | 53 | 706 | 0 | — | — | — |
| field_certified | Campo original; semántica según fuente | object | 53 | 706 | 53 | 0 | 0 | 0 |

Lectura: results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/training_v4_170.csv; codificación utf-8-sig.

## Distribución descriptiva de litio

| Estadístico | Valor |
| --- | --- |
| Campo | Li_icpms |
| Filas | 759 |
| Numéricos finitos | 759 |
| Positivos | 759 |
| Cero | 0 |
| Negativos | 0 |
| Media | 18.6465 |
| SD muestral | 10.7652 |
| Mínimo | 3.4 |
| Q25 | 11.9 |
| Mediana | 16.2 |
| Q75 | 22.25 |
| Q95 | 38.2 |
| Máximo | 100.6 |

| Intervalo (ppm) | Filas |
| --- | --- |
| (-inf, 0.0] | 0 |
| (0.0, 5.0] | 6 |
| (5.0, 10.0] | 117 |
| (10.0, 20.0] | 386 |
| (20.0, 40.0] | 219 |
| (40.0, 60.0] | 24 |
| (60.0, 80.0] | 4 |
| (80.0, 100.0] | 2 |
| (100.0, 696.0] | 1 |
| (696.0, inf] | 0 |

Se resume el campo leído; no es una población admitida por ese solo hecho.

## Diccionario y perfil de variables — training_v4_170.csv

Lectura descriptiva local: 759 filas y 172 columnas. Presentes/ausentes según lector; numéricos finitos por coerción estricta, sin imputación ni sustitución de censura. Un texto censurado puede estar presente pero no ser numérico. Las unidades nominales no certifican el método de cada fila.

| Variable | Papel / unidad | Tipo leído | Presentes | Ausentes | Num. finitos | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Li_icpms | Objetivo/etiqueta Li (ppm) | float64 | 759 | 0 | 759 | 3.4 | 16.2 | 100.6 |
| spatial_group | Identidad / procedencia / partición | str | 759 | 0 | 0 | — | — | — |
| red_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 471.524 | 1691.21 | 8732.49 |
| red_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 68.0388 | 307.815 | 2758.31 |
| red_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 10 | 1342 | 7174.4 |
| red_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 134 | 1659.5 | 9019 |
| red_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 805 | 2076 | 9933 |
| red_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 57.5 | 349.75 | 5784.5 |
| red_texture_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 26.0892 | 114.278 | 1179.86 |
| red_texture_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 56 | 261.7 | 3134.1 |
| green_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 458.251 | 1321.05 | 8612.51 |
| green_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 50.5747 | 246.038 | 2983.91 |
| green_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 95.6 | 1013 | 7048.1 |
| green_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 239 | 1278 | 8936 |
| green_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 687.4 | 1627 | 9912.7 |
| green_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 42 | 282.75 | 6210.75 |
| green_texture_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 21.0202 | 94.0136 | 1271.37 |
| green_texture_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 46 | 214.7 | 3437.4 |
| blue_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 328.234 | 1027.34 | 8518.7 |
| blue_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 39.25 | 208.439 | 3142.54 |
| blue_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 68 | 764 | 6986.9 |
| blue_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 124 | 989 | 8863 |
| blue_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 567 | 1299 | 9884.4 |
| blue_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 39 | 243.5 | 6520 |
| blue_texture_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 15.7933 | 82.7535 | 1355.47 |
| blue_texture_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 37 | 187 | 3704.8 |
| nir_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 541.673 | 2140.18 | 8500.07 |
| nir_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 74.1288 | 348.417 | 2550.16 |
| nir_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 3 | 1759 | 7027.6 |
| nir_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 103.5 | 2102 | 8765 |
| nir_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 822 | 2614.7 | 9561.4 |
| nir_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 75.25 | 408 | 4757.25 |
| nir_texture_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 28.9153 | 122.457 | 1113.87 |
| nir_texture_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 59 | 282 | 2670.4 |
| swir16_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 451.925 | 2492.44 | 5164.51 |
| swir16_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 62.3338 | 328.999 | 1389.84 |
| swir16_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 51 | 2008.3 | 4088.9 |
| swir16_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 125.5 | 2438.5 | 5223 |
| swir16_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 710.7 | 2933.4 | 6193 |
| swir16_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 69 | 424.5 | 2770.5 |
| swir16_texture_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 14.692 | 88.5272 | 382.321 |
| swir16_texture_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 32 | 207.7 | 886.7 |
| swir22_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 441.824 | 2099.96 | 4450.34 |
| swir22_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 66.1123 | 287.259 | 1327.42 |
| swir22_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 53 | 1718 | 3974.3 |
| swir22_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 118 | 2085 | 4505.5 |
| swir22_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 687 | 2496.7 | 5555.7 |
| swir22_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 62 | 384 | 2624 |
| swir22_texture_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 15.2858 | 80.433 | 328.1 |
| swir22_texture_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 34 | 183 | 742 |
| ndvi_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.134173 | 0.0763338 | 0.635721 |
| ndvi_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00274258 | 0.0224087 | 0.325507 |
| ndvi_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.5 | 0.0455994 | 0.273668 |
| ndvi_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.114094 | 0.0699547 | 0.71526 |
| ndvi_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0219648 | 0.102459 | 0.837934 |
| ndvi_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00319376 | 0.024438 | 0.518733 |
| ndmi_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.277924 | -0.0607512 | 0.824466 |
| ndmi_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0107195 | 0.0442444 | 0.393606 |
| ndmi_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.937788 | -0.122436 | 0.734722 |
| ndmi_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.282117 | -0.0676594 | 0.886013 |
| ndmi_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.211818 | 0.00320354 | 0.913471 |
| ndmi_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0106786 | 0.0531636 | 0.600501 |
| nbr_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.22872 | -0.00318368 | 0.828105 |
| nbr_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.011908 | 0.0485322 | 0.420017 |
| nbr_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.94 | -0.0680179 | 0.743145 |
| nbr_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.207697 | -0.00571602 | 0.887284 |
| nbr_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.13199 | 0.0599089 | 0.915316 |
| nbr_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0119477 | 0.0552522 | 0.719603 |
| nbr2_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0404841 | 0.0599631 | 0.249313 |
| nbr2_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00325099 | 0.0164798 | 0.104305 |
| nbr2_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0648275 | 0.0397265 | 0.18677 |
| nbr2_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0366787 | 0.0588552 | 0.280021 |
| nbr2_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0248039 | 0.078571 | 0.330441 |
| nbr2_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00441535 | 0.0208781 | 0.203927 |
| mndwi_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.571504 | -0.259063 | 0.827858 |
| mndwi_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0120564 | 0.0583734 | 0.422332 |
| mndwi_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.667915 | -0.346881 | 0.735731 |
| mndwi_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.588341 | -0.260374 | 0.898508 |
| mndwi_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.493227 | -0.183131 | 0.92537 |
| mndwi_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0121868 | 0.0693907 | 0.736878 |
| bare_soil_index_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.269593 | 0.128956 | 0.286131 |
| bare_soil_index_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00452403 | 0.0305358 | 0.237807 |
| bare_soil_index_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.375984 | 0.0880702 | 0.227093 |
| bare_soil_index_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.283191 | 0.134969 | 0.283924 |
| bare_soil_index_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.25782 | 0.169215 | 0.376662 |
| bare_soil_index_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00611315 | 0.0355757 | 0.475417 |
| dry_bare_soil_index_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.776352 | 0.177959 | 0.355449 |
| dry_bare_soil_index_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00998353 | 0.0498955 | 0.376456 |
| dry_bare_soil_index_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.858848 | 0.10832 | 0.313387 |
| dry_bare_soil_index_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.838597 | 0.186159 | 0.359325 |
| dry_bare_soil_index_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.723868 | 0.243662 | 0.433849 |
| dry_bare_soil_index_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.012315 | 0.0575595 | 0.665086 |
| nir_swir22_nd_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.22872 | -0.00318368 | 0.828105 |
| nir_swir22_nd_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.011908 | 0.0485322 | 0.420017 |
| nir_swir22_nd_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.94 | -0.0680179 | 0.743145 |
| nir_swir22_nd_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.207697 | -0.00571602 | 0.887284 |
| nir_swir22_nd_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.13199 | 0.0599089 | 0.915316 |
| nir_swir22_nd_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0119477 | 0.0552522 | 0.719603 |
| red_swir16_nd_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.49779 | -0.146576 | 0.834786 |
| red_swir16_nd_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.013874 | 0.0558085 | 0.405826 |
| red_swir16_nd_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.826566 | -0.217956 | 0.739914 |
| red_swir16_nd_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.525527 | -0.144481 | 0.898244 |
| red_swir16_nd_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.379727 | -0.0764363 | 0.923814 |
| red_swir16_nd_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0130843 | 0.063792 | 0.626318 |
| swir16_swir22_ratio_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.922561 | 1.12871 | 1.68546 |
| swir16_swir22_ratio_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00691767 | 0.0371546 | 0.314823 |
| swir16_swir22_ratio_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.878238 | 1.08274 | 1.45933 |
| swir16_swir22_ratio_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.929238 | 1.12507 | 1.77786 |
| swir16_swir22_ratio_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.951593 | 1.17054 | 1.98704 |
| swir16_swir22_ratio_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00950456 | 0.0464519 | 0.647345 |
| nir_swir16_ratio_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.571188 | 0.888315 | 14.9402 |
| nir_swir16_ratio_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0169647 | 0.078657 | 6.63272 |
| nir_swir16_ratio_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0321053 | 0.781839 | 6.53926 |
| nir_swir16_ratio_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.559921 | 0.873257 | 16.5459 |
| nir_swir16_ratio_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.650413 | 1.00643 | 22.1136 |
| nir_swir16_ratio_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0221736 | 0.0915191 | 12.8318 |
| red_blue_ratio_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.897667 | 1.632 | 2.33818 |
| red_blue_ratio_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.018283 | 0.103791 | 0.643728 |
| red_blue_ratio_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.124483 | 1.49261 | 2.0927 |
| red_blue_ratio_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.887278 | 1.63894 | 2.32998 |
| red_blue_ratio_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 1.03531 | 1.76399 | 2.72572 |
| red_blue_ratio_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0159541 | 0.126506 | 1.01181 |
| green_red_ratio_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.618166 | 0.787471 | 4.73944 |
| green_red_ratio_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0063987 | 0.0296153 | 10.5299 |
| green_red_ratio_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.571165 | 0.750391 | 0.975943 |
| green_red_ratio_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.613641 | 0.784446 | 1.8453 |
| green_red_ratio_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.66 | 0.823387 | 8.8631 |
| green_red_ratio_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00831895 | 0.0358333 | 1.69982 |
| rededge1_refl_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0494136 | 0.0841375 | 0.780032 |
| rededge1_refl_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00644682 | 0.0292755 | 0.264529 |
| rededge1_refl_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.097 | 0.05143 | 0.64102 |
| rededge1_refl_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0877 | 0.0799 | 0.8063 |
| rededge1_refl_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.01643 | 0.12054 | 0.89354 |
| rededge1_refl_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0061 | 0.034125 | 0.554925 |
| rededge1_refl_texture_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00225297 | 0.0089379 | 0.0847941 |
| rededge1_refl_texture_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0051 | 0.02027 | 0.20527 |
| rededge2_refl_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0499195 | 0.100813 | 0.768109 |
| rededge2_refl_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00643263 | 0.0298844 | 0.252897 |
| rededge2_refl_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0986 | 0.0662 | 0.63132 |
| rededge2_refl_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0897 | 0.0958 | 0.79155 |
| rededge2_refl_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0152 | 0.13844 | 0.8773 |
| rededge2_refl_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0064 | 0.034775 | 0.528825 |
| rededge2_refl_texture_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00239743 | 0.00916144 | 0.083141 |
| rededge2_refl_texture_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0053 | 0.0207 | 0.19397 |
| rededge3_refl_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0488782 | 0.107811 | 0.751197 |
| rededge3_refl_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00652833 | 0.0311779 | 0.232471 |
| rededge3_refl_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0981 | 0.07336 | 0.61807 |
| rededge3_refl_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0893 | 0.1038 | 0.7763 |
| rededge3_refl_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.01686 | 0.14959 | 0.85227 |
| rededge3_refl_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0065 | 0.037925 | 0.478875 |
| rededge3_refl_texture_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00248992 | 0.00933412 | 0.0802591 |
| rededge3_refl_texture_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0052 | 0.02127 | 0.18442 |
| nir08_refl_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.047986 | 0.118506 | 0.718644 |
| nir08_refl_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00670435 | 0.0311578 | 0.224299 |
| nir08_refl_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0974 | 0.08043 | 0.59567 |
| nir08_refl_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0886 | 0.1153 | 0.74375 |
| nir08_refl_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0196 | 0.15874 | 0.8141 |
| nir08_refl_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00665 | 0.03905 | 0.449525 |
| nir08_refl_texture_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00236507 | 0.00924768 | 0.0766077 |
| nir08_refl_texture_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.0048 | 0.02117 | 0.17415 |
| ndre1_refl_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.343217 | 0.0867875 | 1.00156 |
| ndre1_refl_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00588912 | 0.0688035 | 7.5683 |
| ndre1_refl_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -1.93023 | 0.0307898 | 0.424073 |
| ndre1_refl_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.117647 | 0.0701054 | 0.93494 |
| ndre1_refl_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0747871 | 0.160189 | 1.71234 |
| ndre1_refl_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00677155 | 0.0625889 | 1.22155 |
| ndre2_refl_mean | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.153343 | 0.0219375 | 0.187236 |
| ndre2_refl_std | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00335981 | 0.0198312 | 3.19199 |
| ndre2_refl_p10 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.95238 | 0.00578179 | 0.0972069 |
| ndre2_refl_p50 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0734982 | 0.0203597 | 0.162694 |
| ndre2_refl_p90 | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | -0.0257073 | 0.050323 | 0.815386 |
| ndre2_refl_iqr | Descriptor espectral (unidad de representación) | float64 | 759 | 0 | 759 | 0.00337991 | 0.0206294 | 0.570342 |

## Cambio de población verificado

| Indicador | Antes | Después |
| --- | --- | --- |
| rows | 706 | 759 |
| eligible_rows | 690 | 755 |
| eligible_sites | 506 | 565 |
| groups | 66 | 81 |
| positive_rows | 176 | 204 |
| negative_rows | 514 | 551 |
| mixed_sites | 24 | 25 |
| max_group_rows | 156 | 156 |
| max_group_eligible_share | 0.221739 | 0.202649 |
| max_group_site_share | 0.254941 | 0.228319 |
| descriptive_threshold_ppm | 21.6 | 21.6 |

## Auditoría de etiquetas históricas

El CSV conflicting_25_sites_dossier.csv detalla los 25 sitios con nombres originales de muestra, Li mínimo y máximo, referencias geoquímicas, tipologías, código geográfico y huella de la imagen.

Algunos casos prioritarios:

| Coordenadas aproximadas | Muestras | Li mínimo–máximo (ppm) | Litologías mencionadas |
|---|---:|---:|---|
| −18,483 / −70,067 | 4 | 7,8–36,3 | Rhyolite |
| −15,807 / −72,982 | 3 | 6,8–32,1 | Andesite, rhyolite |
| −16,248 / −71,348 | 3 | 6,7–30,4 | Rhyolite |
| −25,329 / −67,857 | 2 | 13,0–36,0 | Rhyolite |
| −18,198 / −69,139 | 2 | 11,4–33,3 | Andesite, rhyolite |
| −18,197 / −69,272 | 4 | 9,2–30,6 | Andesite, rhyolite |

Una imagen idéntica no contiene información sobre la composición química diferenciada de cada espécimen que comparte sus coordenadas. **Al utilizar el corte fijo descriptivo de 21,6 ppm, al menos 28 etiquetas de las 77 muestras discordantes serían imposibles de acertar simultáneamente para cualquier clasificador determinista que solo reciba esa misma imagen** (suma de las clases minoritarias de cada sitio). Es una cota descriptiva sobre el conjunto de entrenamiento, no una tasa de error OOF ni una estimación de generalización; los umbrales propios de cada fold difieren. Podrían resultar necesarias etiquetas agregadas por sitio, una definición más precisa de afloramiento o una función objetivo que admita heterogeneidad; **ninguna opción queda aprobada antes de revisar las fuentes y ejecutar comparaciones controladas**.

### Las 77 nuevas etiquetas GEOROC

Las 77 coincidieron con su muestra original, concentración de Li, latitud, longitud, referencia, auditoría bibliográfica y cola de selección. Los 77 parches aprobaron integridad técnica, pero todos mantienen categoría **provisional sin validación de campo**.

- **36** requieren prioridad P1 por al menos un indicador nominal de geolocalización imprecisa o falta de tipo de roca.
- Las otras **41** también requieren revisión de campo/superficie y correspondencia con parche (P2).
- **Ninguna** puede llamarse certificada por tener un DOI válido, precisión decimal aparente, una escena satelital o baja nubosidad.

La fracción SCL de nube y nieve que conserva el manifiesto no demuestra exposición de roca en el punto muestreado. Las fracciones NDVI del informe son **proxies de vegetación**, no certificaciones de afloramiento. No se recuperó una máscara SCL histórica completa por píxel desde estos artefactos.

Procedencia: [M2_PHASE_D_PHYSICAL_LABEL_AUDIT_2026.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_PHASE_D_PHYSICAL_LABEL_AUDIT_2026.md). Las rutas del registro son históricas.

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| data/processed/model_2/training_manifest.csv | 142991 | 5c42e8b5fac697d6c1a579ef760ad642d736da14fa4e7d605596b7f4813498e1 |
| data/processed/model_2/sentinel_features.csv | 1505390 | b5361f8a1721b85f9905ddcffd8547bfaafc27a99a0c9628943eeb089df0a8fb |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/manifest.json | 96051 | f79c0d521c9e9d82c53ab156e75d7d2b38d99a203d97464b2f36116daf5bc04d |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/prepared_manifest.csv | 164325 | e3b32011311df9ea6d7aad3dc1c76f0a4928f29ff6a168cae235977345b6162e |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/training_v4_170.csv | 2200057 | 1220b57418e9b02753607ec3f219b6ff40e9f9505dd3be46a7031891f983e3fb |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/quality.csv | 94986 | f6e60a7a2e94ce00e2a783880a12ef813c328951abfc50bed0a097ffafcf3b8f |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/folds.json | 45599 | 0f3a001fed1f0549c7da8fb9b64c01f70901bb18d08b9eaf3a1238aef1d1f10a |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/source_provenance.csv | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/acquisition_review.csv | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/candidate_queue.csv | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/historical_recovery.csv | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/source_decisions.json | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/population_before_acquisition.json | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/population_after_acquisition.json | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/preventive_treatments.csv | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/treatment_plan.json | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/train_treatments | Presente |

## Cribado dirigido de fuentes y selección de sitios

| Etapa registrada | Conteo |
|---|---:|
| Inventario externo | 19.385 |
| Candidatos iniciales | 1.649 |
| Ordinarios | 939 |
| Sin conflicto exacto | 639 |
| Coordenadas | 265 |
| Agrupaciones a 100 m | 253 |
| Sin conflicto de clase | 250 |
| Consultas de escenas | 16/16 |
| Pilotos con QA | 7/8 |

Se priorizaron déficits de clase y grupo con límites de ocho nuevos por grupo y diez por publicación, separación de 1 km y una representación por cluster; QA de diez bandas/SCL. No se certificó campo. El TEST histórico se conservó. No confundir los 250 sitios cribados con los 60 seleccionados para adquisición ni los 53 aceptados provisionalmente. Las cifras proceden de M2_EDA_INTEGRAL_20261201; el manifiesto final identifica la población exacta.

## Diagnóstico descriptivo complementario

Fuente leída: results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/training_v4_170.csv. Spearman por pares numéricos finitos, sin imputación, mínimo 10 pares y variabilidad no nula. Se muestran hasta 12 asociaciones por magnitud absoluta entre campos químicos/espectrales reconocidos y Li. Es una descripción de la tabla completa, no selección de predictores ni estimación de generalización. La asociación puede reflejar fuente, composición o dependencia espacial; no demuestra causalidad.

| Variable | Pares finitos | Spearman |
| --- | --- | --- |
| rededge1_refl_std | 759 | 0.184368 |
| rededge2_refl_std | 759 | 0.182115 |
| ndre1_refl_p90 | 759 | -0.178986 |
| rededge3_refl_std | 759 | 0.178653 |
| red_p90 | 759 | 0.178033 |
| red_std | 759 | 0.177978 |
| green_p90 | 759 | 0.177521 |
| green_std | 759 | 0.172048 |
| blue_p90 | 759 | 0.171914 |
| rededge1_refl_p90 | 759 | 0.171859 |
| rededge2_refl_p90 | 759 | 0.169717 |
| nir_std | 759 | 0.168222 |

### Distribución por spatial_group

81 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| g_143_221 | 156 |
| g_143_220 | 55 |
| g_146_218 | 41 |
| g_147_216 | 36 |
| g_147_217 | 31 |
| g_148_214 | 27 |
| g_142_221 | 26 |
| g_149_214 | 19 |
| g_147_218 | 19 |
| g_148_213 | 19 |
| g_145_219 | 17 |
| g_137_223 | 17 |
| Otras categorías | 296 |

## Registros históricos recuperados

- [M2_EDA_INTEGRAL_20261201.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
- [M2_PHASE_D_PHYSICAL_LABEL_AUDIT_2026.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_PHASE_D_PHYSICAL_LABEL_AUDIT_2026.md)
- [M2_PHASE_C_CONTROLLED_ABLATIONS_2026.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/experiments/M2_PHASE_C_CONTROLLED_ABLATIONS_2026.md)
- [DATA_ADEQUACY_VERIFICATION_2026.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/data/DATA_ADEQUACY_VERIFICATION_2026.md)
