# Mamani09 - geoquímica histórica

**Estado:** fuente histórica utilizada en M1 y en M2. No se certificó equivalencia con la copia OASIS ni con la distribución institucional.

## Identificación y contexto

Mamani, Wörner y Sempere (2010), *Geochemical variations in igneous rocks of the Central Andean orocline (13°S to 18°S)*, https://doi.org/10.1130/B26538.1. Compilación GFZ/DIGIS: https://doi.org/10.5880/digis.e.2024.005. El archivo utilizado es el mirror público Mamani09_Table_DR2 del repositorio https://github.com/inshatazeen/Machine-learning-Rocks-Categorisation. No es una adquisición separada de GFZ.

## Composición y utilización

La tabla incluye mayores, trazas XRF/ICP-MS, razones e isótopos, edades, contexto litológico y localización. Los separadores sin encabezado no son predictores. Li_icpms es objetivo M1 y fuente de etiqueta M2; no entra como predictor. El nombre del campo no demuestra el método de cada observación.

| Población | Observaciones |
|---|---:|
| Original local | 1.788 |
| Mamani09 tras integración combinada | 1.779 |
| Mamani09 en población espacial 3.420 | 676 |
| Mamani09 en población académica 3.263 | 674 |
| Cohorte M2 histórica | 706 |

La autoridad regional y cobertura justificaron conservar la base. Los faltantes, convenciones de hierro, duplicados, censura y precisión espacial requieren tratamiento. La auditoría de exposición GEOROC usa el corpus completo, no solo las 706 filas. Encontró 426 registros a 250 m del corpus y 17 también compatibles en Li: alertas, no identidad demostrada.
## Registro original de uso

- [Artículo original](https://doi.org/10.1130/B26538.1), GSA Bulletin 122, 162–182.
- [Compilación GFZ/DIGIS](https://doi.org/10.5880/digis.e.2024.005),
  [registro institucional](https://dataservices.gfz-potsdam.de/digis/showshort.php?id=6b16c88c-c124-11ee-967a-4ffbfe06208e).
  La compilación integra datos de literatura hasta 2009 y nuevas mediciones del estudio.
- Uso: etiqueta histórica Mamani09; en cohorte académica 674/3263 filas; mediciones
  adicionales ICP-MS/XRF separadas por método. Las 38 columnas adicionales del
  inventario inicial solo tenían cobertura Mamani09.
- Confiabilidad: fuente regional directamente pertinente; no asumir que el archivo
  GFZ sea idéntico a la copia histórica ni independiente de ella. Se investigó la
  compilación como alternativa, no se adquirió un nuevo lote de esa publicación.
- Decisión: preservar base congelada y procedencia; evitar doble conteo con GEOROC.

Procedencia: [M1_FUENTES_Y_CIERRE.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_FUENTES_Y_CIERRE.md). Las rutas del registro son históricas.

Lectura: data/raw/model_1/Mamani09_Table_DR2.csv; codificación cp1252.

## Distribución descriptiva de litio

| Estadístico | Valor |
| --- | --- |
| Campo | Li_icpms |
| Filas | 1788 |
| Numéricos finitos | 707 |
| Positivos | 707 |
| Cero | 0 |
| Negativos | 0 |
| Media | 18.2371 |
| SD muestral | 10.4595 |
| Mínimo | 3.4 |
| Q25 | 11.75 |
| Mediana | 16.1 |
| Q75 | 21.6 |
| Q95 | 37.79 |
| Máximo | 100.6 |

| Intervalo (ppm) | Filas |
| --- | --- |
| (-inf, 0.0] | 0 |
| (0.0, 5.0] | 6 |
| (5.0, 10.0] | 114 |
| (10.0, 20.0] | 364 |
| (20.0, 40.0] | 197 |
| (40.0, 60.0] | 20 |
| (60.0, 80.0] | 3 |
| (80.0, 100.0] | 2 |
| (100.0, 696.0] | 1 |
| (696.0, inf] | 0 |

Se resume el campo leído; no es una población admitida por ese solo hecho.

## Diccionario y perfil de variables — archivo original

Lectura descriptiva local: 1788 filas y 101 columnas. Presentes/ausentes según lector; numéricos finitos por coerción estricta, sin imputación ni sustitución de censura. Un texto censurado puede estar presente pero no ser numérico. Las unidades nominales no certifican el método de cada fila.

| Variable | Papel / unidad | Tipo leído | Presentes | Ausentes | Num. finitos | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Arc | Contexto categórico geológico | str | 1786 | 2 | 0 | — | — | — |
| Sample | Identidad / procedencia / partición | str | 1786 | 2 | 0 | — | — | — |
| Location | Campo original; semántica según fuente | str | 1778 | 10 | 0 | — | — | — |
| Geologycal_age | Contexto categórico geológico | str | 1786 | 2 | 0 | — | — | — |
| Domain | Contexto categórico geológico | str | 1786 | 2 | 0 | — | — | — |
| Sample_type | Contexto categórico geológico | str | 1786 | 2 | 0 | — | — | — |
| Rock_type | Contexto categórico geológico | str | 1783 | 5 | 0 | — | — | — |
| Geochemistry Reference | Identidad / procedencia / partición | str | 1786 | 2 | 0 | — | — | — |
| Country | Campo original; semántica según fuente | str | 1786 | 2 | 0 | — | — | — |
| Age  (Ma) | Edad/contexto; unidad según encabezado | float64 | 282 | 1506 | 282 | 0 | 3.425 | 156.4 |
| error (Ma) | Campo original; semántica según fuente | str | 255 | 1533 | 253 | 0 | 0.11 | 110 |
| Age Reference | Identidad / procedencia / partición | str | 282 | 1506 | 0 | — | — | — |
| Longitude (X) | Coordenada/intervalo (grados nominales) | float64 | 1786 | 2 | 1786 | -76.275 | -69.3855 | -65.2 |
| Latitude (Y) | Coordenada/intervalo (grados nominales) | float64 | 1786 | 2 | 1786 | -29.2 | -18.211 | -13.408 |
| SiO2 | Componente mayor / volátil (% masa; verificar base) | float64 | 1532 | 256 | 1532 | 25.4 | 60.925 | 84.06 |
| TiO2 | Componente mayor / volátil (% masa; verificar base) | float64 | 1511 | 277 | 1511 | 0.03 | 0.8 | 3.09 |
| Al2O3 | Componente mayor / volátil (% masa; verificar base) | float64 | 1515 | 273 | 1515 | 5.9 | 16.25 | 28.7 |
| Fe2O3 | Componente mayor / volátil (% masa; verificar base) | float64 | 1445 | 343 | 1445 | 0.1 | 5.01 | 12.6 |
| FeO | Componente mayor / volátil (% masa; verificar base) | str | 337 | 1451 | 326 | 0 | 3.4 | 9.64 |
| MnO | Componente mayor / volátil (% masa; verificar base) | float64 | 1511 | 277 | 1511 | 0 | 0.09 | 6.16 |
| MgO | Componente mayor / volátil (% masa; verificar base) | float64 | 1531 | 257 | 1531 | 0.03 | 2.44 | 14.8 |
| CaO | Componente mayor / volátil (% masa; verificar base) | float64 | 1511 | 277 | 1511 | 0 | 5.08 | 35.09 |
| Na2O | Componente mayor / volátil (% masa; verificar base) | float64 | 1511 | 277 | 1511 | 0.11 | 3.93 | 8.99 |
| K2O | Componente mayor / volátil (% masa; verificar base) | float64 | 1510 | 278 | 1510 | 0.17 | 2.89 | 11 |
| P2O5 | Componente mayor / volátil (% masa; verificar base) | float64 | 1473 | 315 | 1473 | 0 | 0.24 | 1.28 |
| H2O+ | Componente mayor / volátil (% masa; verificar base) | float64 | 102 | 1686 | 102 | 0 | 1.18 | 3.91 |
| LOI | Componente mayor / volátil (% masa; verificar base) | float64 | 576 | 1212 | 576 | -0.54 | 0.87 | 14.9 |
| SUM (no water) | Componente mayor / volátil (% masa; verificar base) | float64 | 1517 | 271 | 1517 | 0 | 98.88 | 106.3 |
| Unnamed: 28 | Separador/columna sin nombre | float64 | 0 | 1788 | 0 | — | — | — |
| Nb_xrf | Traza XRF histórica (ppm nominal) | float64 | 1441 | 347 | 1441 | 0 | 10 | 271 |
| Zr_xrf | Traza XRF histórica (ppm nominal) | float64 | 1438 | 350 | 1438 | 10 | 172 | 565 |
| Y_xrf | Traza XRF histórica (ppm nominal) | float64 | 1440 | 348 | 1440 | 1 | 17 | 61 |
| Sr_xrf | Traza XRF histórica (ppm nominal) | float64 | 1565 | 223 | 1565 | 10 | 594 | 2564 |
| Rb_xrf | Traza XRF histórica (ppm nominal) | float64 | 1519 | 269 | 1519 | 0.3 | 81 | 785 |
| Pb_xrf | Traza XRF histórica (ppm nominal) | float64 | 902 | 886 | 902 | -9 | 16 | 276.5 |
| Ga_xrf | Traza XRF histórica (ppm nominal) | float64 | 1043 | 745 | 1043 | 6 | 20 | 32 |
| Zn_xrf | Traza XRF histórica (ppm nominal) | str | 1252 | 536 | 1251 | -2 | 79 | 356 |
| Cu_xrf | Traza XRF histórica (ppm nominal) | float64 | 1223 | 565 | 1223 | -4 | 34 | 324 |
| Ni_xrf | Traza XRF histórica (ppm nominal) | float64 | 1463 | 325 | 1463 | -1 | 15 | 430 |
| Co_xrf | Traza XRF histórica (ppm nominal) | str | 1353 | 435 | 1352 | -2 | 17 | 168 |
| Cr_xrf | Traza XRF histórica (ppm nominal) | float64 | 1415 | 373 | 1415 | 0 | 25 | 1158 |
| V_xrf | Traza XRF histórica (ppm nominal) | float64 | 1295 | 493 | 1295 | 0 | 114 | 539 |
| Ba_xrf | Traza XRF histórica (ppm nominal) | float64 | 1488 | 300 | 1488 | 4 | 877 | 5202 |
| Sc_xrf | Traza XRF histórica (ppm nominal) | float64 | 1043 | 745 | 1043 | -2 | 10.5 | 37 |
| Unnamed: 44 | Separador/columna sin nombre | float64 | 0 | 1788 | 0 | — | — | — |
| Li_icpms | Objetivo/etiqueta Li (ppm) | float64 | 707 | 1081 | 707 | 3.4 | 16.1 | 100.6 |
| Sc_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 778 | 1010 | 778 | 0.2 | 7.8 | 39.1 |
| V_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 694 | 1094 | 694 | 1.2 | 102.5 | 476.4 |
| Co_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 770 | 1018 | 770 | 0.1 | 13.8 | 142 |
| Ni_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 710 | 1078 | 710 | 0.1 | 12.6 | 322.7 |
| Cu_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 708 | 1080 | 708 | 1.1 | 30.5 | 169.8 |
| Zn_icpms | Traza ICP-MS histórica (ppm nominal) | str | 711 | 1077 | 710 | 7.9 | 77.65 | 231.5 |
| Rb_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 766 | 1022 | 766 | 3.5 | 76.2 | 430.3 |
| Sr_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 759 | 1029 | 759 | 1.1 | 568 | 2413.7 |
| Y_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 745 | 1043 | 745 | 1.2 | 12.1 | 45.6 |
| Nb_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 1201 | 587 | 1201 | 1.2 | 10 | 271 |
| Zr_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 1183 | 605 | 1183 | 10 | 158 | 565 |
| Mo_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 737 | 1051 | 737 | 0 | 1.6 | 12.6 |
| Cs_icpms | Traza canónica M1 (ppm; método según fuente) | str | 1104 | 684 | 1101 | 0 | 2.7 | 107.5 |
| Cd_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 614 | 1174 | 614 | 0 | 0.2 | 4 |
| Ba_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 783 | 1005 | 783 | 5.2 | 907 | 5121.9 |
| La_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1293 | 495 | 1293 | 1.7 | 28.7 | 116.1 |
| Ce_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1301 | 487 | 1301 | 3.7 | 59 | 225.5 |
| Pr_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 832 | 956 | 832 | 0.5 | 6.5 | 27 |
| Nd_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1349 | 439 | 1349 | 1.5 | 25.9 | 93.3 |
| Sm_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1308 | 480 | 1308 | 0.2 | 5 | 15.3 |
| Eu_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1161 | 627 | 1161 | 0 | 1.2 | 3.6 |
| Gd_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 900 | 888 | 900 | 0.2 | 3.8 | 12 |
| Tb_icpms | Traza ICP-MS histórica (ppm nominal) | str | 1136 | 652 | 1135 | 0 | 0.5 | 1.6 |
| Dy_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 917 | 871 | 917 | 0.1 | 2.6 | 8.7 |
| Ho_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 869 | 919 | 869 | 0 | 0.5 | 1.5 |
| Er_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 879 | 909 | 879 | 0.1 | 1.2 | 4.8 |
| Tm_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 901 | 887 | 901 | 0 | 0.2 | 0.8 |
| Yb_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1236 | 552 | 1236 | 0.2 | 1.3 | 4.9 |
| Lu_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 1127 | 661 | 1127 | 0 | 0.2 | 24 |
| Hf_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 1151 | 637 | 1151 | 0.6 | 4.2 | 18 |
| Ta_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 1076 | 712 | 1076 | 0 | 0.7 | 16.2 |
| W_icpms | Traza ICP-MS histórica (ppm nominal) | float64 | 700 | 1088 | 700 | -0.1 | 1.3 | 588.8 |
| Pb_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 1149 | 639 | 1149 | 0 | 14 | 184.8 |
| Th_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 1284 | 504 | 1284 | 0.1 | 7.1 | 48.3 |
| U_icpms | Traza canónica M1 (ppm; método según fuente) | float64 | 1199 | 589 | 1199 | 0 | 1.6 | 18.6 |
| Unnamed: 81 | Separador/columna sin nombre | float64 | 0 | 1788 | 0 | — | — | — |
| La/Sm | Razón elemental | float64 | 1248 | 540 | 1248 | 0.6 | 6 | 65.1 |
| La/Yb | Razón elemental | float64 | 1233 | 555 | 1233 | 1 | 21.8 | 223.2 |
| Sr/Y | Razón elemental | float64 | 1435 | 353 | 1435 | 0.6 | 37 | 153.8 |
| Sm/Yb | Razón elemental | float64 | 1235 | 553 | 1235 | 0.8 | 3.5 | 12.7 |
| Dy/Yb | Razón elemental | float64 | 904 | 884 | 904 | 0 | 2.2 | 4.8 |
| Unnamed: 87 | Separador/columna sin nombre | float64 | 0 | 1788 | 0 | — | — | — |
| 87_86Sr | Campo original; semántica según fuente | float64 | 753 | 1035 | 753 | 0.7029 | 0.7067 | 0.84 |
| 87_86Sr_error | Campo original; semántica según fuente | str | 361 | 1427 | 359 | 0 | 0 | 3.478 |
| 87_86Sr initial | Campo original; semántica según fuente | float64 | 569 | 1219 | 569 | 0 | 0.7067 | 0.7948 |
| 143_144Nd | Campo original; semántica según fuente | float64 | 629 | 1159 | 629 | 0.51094 | 0.51237 | 0.51302 |
| 143_144Nd_error | Campo original; semántica según fuente | float64 | 363 | 1425 | 363 | 0 | 1e-05 | 0.174 |
| eNd | Campo original; semántica según fuente | float64 | 629 | 1159 | 629 | -33.2 | -5.3 | 7.5 |
| TDM ages | Edad/contexto; unidad según encabezado | float64 | 499 | 1289 | 499 | 0.5 | 1.3 | 4.5 |
| 206_204Pb | Campo original; semántica según fuente | float64 | 666 | 1122 | 666 | 16.008 | 18.52 | 24.28 |
| 206Pb_error | Campo original; semántica según fuente | float64 | 221 | 1567 | 221 | 0 | 0.001 | 0.017 |
| 207_204Pb | Campo original; semántica según fuente | float64 | 666 | 1122 | 666 | 15.435 | 15.6235 | 16.631 |
| 207Pb_error | Campo original; semántica según fuente | float64 | 221 | 1567 | 221 | 0 | 0.001 | 0.015 |
| 208Pb_204Pb | Campo original; semántica según fuente | float64 | 666 | 1122 | 666 | 35.625 | 38.6625 | 49.417 |
| 208Pb_error | Campo original; semántica según fuente | float64 | 216 | 1572 | 216 | 0 | 0.003 | 0.04 |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| data/raw/model_1/Mamani09_Table_DR2.csv | 717002 | 8aa9c04aa5ad3837ae70bc0e9f9c1e37b4012f0e293e47c1ffe855ee13c56d7a |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| data/processed/model_1/source_merge_audit.json | Presente |
| results/model_1/diagnostics/mamani_reconciliation | Presente |
| data/processed/model_2/training_manifest.csv | Presente |

La compilación institucional GFZ reúne datos mayores, traza e isotópicos de rocas magmáticas de Perú, Chile y Bolivia. La publicación y la distribución de datos son objetos diferentes. No se certifica equivalencia entre la copia local y esa distribución.

## Diagnóstico descriptivo complementario

Fuente leída: data/raw/model_1/Mamani09_Table_DR2.csv. Spearman por pares numéricos finitos, sin imputación, mínimo 10 pares y variabilidad no nula. Se muestran hasta 12 asociaciones por magnitud absoluta entre campos químicos/espectrales reconocidos y Li. Es una descripción de la tabla completa, no selección de predictores ni estimación de generalización. La asociación puede reflejar fuente, composición o dependencia espacial; no demuestra causalidad.

| Variable | Pares finitos | Spearman |
| --- | --- | --- |
| Cs_icpms | 706 | 0.484978 |
| U_icpms | 707 | 0.479419 |
| Rb_xrf | 692 | 0.44983 |
| H2O+ | 30 | 0.413599 |
| Th_icpms | 707 | 0.398459 |
| SiO2 | 699 | 0.393352 |
| CaO | 699 | -0.390596 |
| Pb_xrf | 546 | 0.381493 |
| MnO | 699 | -0.380207 |
| K2O | 698 | 0.375684 |
| Al2O3 | 699 | -0.372294 |
| Rb_icpms | 680 | 0.364215 |

### Distribución por Country

6 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| Chile | 841 |
| Peru | 665 |
| Argentina | 156 |
| Bolivia | 100 |
| Argentina | 24 |
| (ausente) | 2 |

### Distribución por Rock_type

26 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| andesite | 830 |
| rhyolite | 236 |
| dacite | 192 |
| diorite | 104 |
| gneiss | 62 |
| granodiorite | 55 |
| granite | 54 |
| trachyandesite | 53 |
| basaltic andesite | 43 |
| basalt | 39 |
| monzonite | 24 |
| amphibolite | 23 |
| Otras categorías | 73 |

### Distribución por Domain

6 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| Arequipa | 911 |
| Antofalla | 301 |
| transition | 288 |
| Coastal Cordillera | 145 |
| Paracas | 141 |
| (ausente) | 2 |

### Distribución por Arc

43 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| Frontal arc | 726 |
| Toquepala | 172 |
| Paleozoic | 93 |
| Chocolate | 85 |
| Lower Barroso | 66 |
| Upper Barroso | 60 |
| Upper Barroso-Sencca-Ignimbrite | 58 |
| Proterozoic | 53 |
| Huaylillas backarc | 52 |
| Anta | 41 |
| Tacaza Backarc | 34 |
| Tacaza backarc | 29 |
| Otras categorías | 319 |

## Registros históricos recuperados

- [DATASETS_AND_FEATURES.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/data/DATASETS_AND_FEATURES.md)
- [GEOCHEMICAL_EXTERNAL_VALIDATION_FINAL.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOCHEMICAL_EXTERNAL_VALIDATION_FINAL.md)
- [DATA_ADEQUACY_VERIFICATION_2026.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/data/DATA_ADEQUACY_VERIFICATION_2026.md)
