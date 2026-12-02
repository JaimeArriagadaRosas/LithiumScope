# McDermitt 2026 - testigos volcano-sedimentarios

**Estado:** adquirido e inspeccionado; reapertura B08 cerrada el 29/11, sin admisión ni entrenamiento. Esta revisión añade perfil descriptivo local, no reabre el estudio.

## Identidad y contexto

*Lithium clay mineralization in the McDermitt volcano-sedimentary deposit, Oregon, USA*, https://doi.org/10.1007/s00126-026-01456-1. Suplementos editoriales XLSX y DOCX, CC BY 4.0 según registro histórico. Depósito volcano-sedimentario, sondeos y minerales de arcilla. La pertenencia a un depósito rico en Li no establece compatibilidad con rocas de arco andino.

## Composición

| Hoja | Contenido |
|---|---|
| A1 | Localización, facies, descripción y mineralogía |
| A2 | Geoquímica de roca total por intervalo de sondeo |
| A3 | Química y fórmulas de esmectitas |
| A4 | Química de clorita por EMPA, temperaturas calculadas |
| A5 | Estándares secundarios |
| A6 | Isótopos estables de separados de esmectita |

A2 informa Li en ppm, profundidad inicial/final y coordenadas de sondeo (NAD83 según nota); no son coordenadas individuales superficiales. Los mayores Al, Ca, Fe, K, Mg, Na, Ti están reportados como elementos en wt%, no como los diez óxidos canónicos M1. No se inventa SiO2 ni se aplica suma de óxidos a elementos sin conversión y base analítica verificadas.

## Calidad, compatibilidad y cierre

La ficha histórica describe digestión de cuatro ácidos e ICP-MS, pero no se certifica correspondencia por espécimen. No mezclar A3–A6 con roca total. M1: transferencia de dominio, esquema de óxidos incompleto y profundidad; M2: un testigo de subsuelo no es una etiqueta de superficie. No se hizo preflight químico, admisión ni ajuste de esta fuente. La línea B08 quedó cerrada por decisión del proyecto, no por una prueba de inferioridad individual.
## Inventario local de hojas

| Hoja | Filas leídas sin encabezado | Columnas |
| --- | --- | --- |
| Table A1 | 64 | 26 |
| Table A2 | 638 | 52 |
| Table A3 | 44 | 16 |
| Table A4 | 60 | 84 |
| Table A5 | 18 | 14 |
| Table A6 | 9 | 5 |

La vista de A2 se delimita por Sample_ID no vacío; Drillhole ID se propaga solo para agrupar las filas del sondeo en esta lectura. La cabecera de elevación se repite literalmente; no se corrige por conjetura.

## Distribución descriptiva de litio

| Estadístico | Valor |
| --- | --- |
| Campo | Li (ppm) |
| Filas | 634 |
| Numéricos finitos | 634 |
| Positivos | 634 |
| Cero | 0 |
| Negativos | 0 |
| Media | 1210.18 |
| SD muestral | 855.782 |
| Mínimo | 14 |
| Q25 | 530 |
| Mediana | 1170 |
| Q75 | 1687.5 |
| Q95 | 2840.5 |
| Máximo | 3890 |

| Intervalo (ppm) | Filas |
| --- | --- |
| (-inf, 0.0] | 0 |
| (0.0, 5.0] | 0 |
| (5.0, 10.0] | 0 |
| (10.0, 20.0] | 1 |
| (20.0, 40.0] | 5 |
| (40.0, 60.0] | 11 |
| (60.0, 80.0] | 14 |
| (80.0, 100.0] | 18 |
| (100.0, 696.0] | 151 |
| (696.0, inf] | 434 |

Se resume el campo leído; no es una población admitida por ese solo hecho.

## Diccionario y perfil de variables — A2 roca total

Lectura descriptiva local: 634 filas y 52 columnas. Presentes/ausentes según lector; numéricos finitos por coerción estricta, sin imputación ni sustitución de censura. Un texto censurado puede estar presente pero no ser numérico. Las unidades nominales no certifican el método de cada fila.

| Variable | Papel / unidad | Tipo leído | Presentes | Ausentes | Num. finitos | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Drillhole ID | Campo original; semántica según fuente | str | 634 | 0 | 0 | — | — | — |
| Easting | Campo original; semántica según fuente | object | 9 | 625 | 9 | 410713 | 412399 | 413712 |
| Northing | Campo original; semántica según fuente | object | 9 | 625 | 9 | 465392 | 4.6542e+06 | 4.65501e+06 |
| Sample_ID | Campo original; semántica según fuente | str | 634 | 0 | 0 | — | — | — |
| From (depth, m) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0 | 68 | 180 |
| To (depth, m) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 1.5 | 70 | 182 |
| From (elevation, m) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 1394.5 | 1515 | 1605.8 |
| From (elevation, m) [segunda columna] | Campo original; semántica según fuente | object | 634 | 0 | 634 | 1391.8 | 1513.25 | 1605 |
| Ag (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | -0.01 | 0.06 | 2.54 |
| Al (wt%) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.63 | 4.28 | 8.15 |
| As (ppm | Campo original; semántica según fuente | object | 634 | 0 | 634 | 3 | 22.35 | 1035 |
| Ba (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 110 | 540 | 4820 |
| Be (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 1.14 | 3.43 | 18.35 |
| Bi (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.02 | 0.23 | 5.73 |
| Ca (wt%) | Campo original; semántica según fuente | object | 634 | 0 | 633 | 0.38 | 4.2 | 20 |
| Cd (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.05 | 0.28 | 2.51 |
| Ce (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 5.13 | 58.9 | 224 |
| Co (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.5 | 3.4 | 47.5 |
| Cs (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 3.38 | 89.8 | 501 |
| Cu (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 2.6 | 11.15 | 107 |
| Fe (wt%) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.52 | 2.09 | 9.28 |
| Ga (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 1.73 | 13.2 | 38.5 |
| Ge (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | -0.05 | 0.14 | 0.36 |
| Hf (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 1.3 | 6.15 | 19.5 |
| In (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.01 | 0.085 | 0.388 |
| K (wt%) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.1 | 3.13 | 5.69 |
| La (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 2.4 | 27.75 | 116.5 |
| Li (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 14 | 1170 | 3890 |
| Mg (wt%) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.16 | 3.375 | 10.15 |
| Mn (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 221 | 631.5 | 3290 |
| Mo (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.21 | 10.725 | 527 |
| Na (wt%) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.13 | 1.35 | 4.09 |
| Nb (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 3.5 | 14.7 | 54.1 |
| Ni (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.2 | 2.7 | 66 |
| P (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 40 | 180 | 5970 |
| Pb (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 1.2 | 11 | 40.3 |
| Rb (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 5.7 | 168.25 | 395 |
| S (wt%) | Campo original; semántica según fuente | object | 634 | 0 | 634 | -0.01 | 0.45 | 3.2 |
| Sb (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.42 | 8.9 | 106 |
| Sc (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 1.7 | 6.6 | 30.4 |
| Sn (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.2 | 2.4 | 11.9 |
| Sr (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 28.9 | 350 | 1355 |
| Ta (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.06 | 0.79 | 2.71 |
| Th (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.81 | 6.9 | 58.7 |
| Ti (wt%) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.038 | 0.216 | 1.085 |
| Tl (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.11 | 0.815 | 6.52 |
| U (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.4 | 3.7 | 108.5 |
| V (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 6 | 35 | 254 |
| W (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 0.1 | 0.6 | 32.1 |
| Y (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 7.6 | 36.25 | 118.5 |
| Zn (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 10 | 72 | 550 |
| Zr (ppm) | Campo original; semántica según fuente | object | 634 | 0 | 634 | 53 | 264.5 | 501 |

## Concentración por sondeo

| Sondeo | Filas | Li num. | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- |
| JDL11 | 82 | 82 | 44.4 | 1165 | 3530 |
| JDL12 | 52 | 52 | 60.4 | 1120 | 3820 |
| JDL13 | 83 | 83 | 14 | 1080 | 2780 |
| JDL16 | 110 | 110 | 33.5 | 1020 | 3700 |
| JDL18 | 89 | 89 | 22.8 | 1420 | 3870 |
| JDL2 | 46 | 46 | 108.5 | 1170 | 2940 |
| JDL6 | 81 | 81 | 43.8 | 1310 | 3890 |
| JDL8 | 51 | 51 | 62.8 | 1210 | 3520 |
| JDL9 | 40 | 40 | 53.2 | 1245 | 3120 |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| data/raw/model_1/research/directed/mcdermitt_2026/126_2026_1456_MOESM1_ESM.xlsx | 299582 | 10ca24d8a335f64fdb5ab66384fc45c7adddc72ca46ce6fb4c0c34df23654e1c |
| data/raw/model_1/research/directed/mcdermitt_2026/126_2026_1456_MOESM2_ESM.docx | 22096 | 19f5b5a8096339ef94e97ff44bfc3576dd211fcc2adb611587831f92058f2ad9 |

## Interpretación del perfil local

Los 634 análisis A2 tienen Li numérico positivo, 14–3.890 ppm y mediana 1.170 ppm; 434 superan 696 ppm. La concentración de muestras por sondeo y profundidad, junto con la representación elemental, no resuelve el soporte del dominio académico. Estos resultados no corresponden a la tabla de separados de esmectita ni a un preflight de admisión.

## Registros históricos recuperados

- [M1_EXPANSION.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_EXPANSION.md)
- [M1_SELECCION_REDUCCION_DATOS_20261129.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_SELECCION_REDUCCION_DATOS_20261129.md)
