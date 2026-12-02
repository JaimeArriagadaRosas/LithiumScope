# McGee Carrán 2025 - geoquímica volcánica

**Estado:** original adquirido, diferido por transferencia y enlace de etiquetas.

## Identificación

McGee et al. (2025), Carrán–Los Venados, sur de Chile, https://doi.org/10.60520/IEDA/113990; artículo https://doi.org/10.30909/vol/kotd5867. Suplemento del artículo disponible en el clon, con DataCite e inventario de hojas. Contexto volcánico y geoquímico relevante, pero diferente ambiente climático y geológico respecto del ámbito histórico.

## Composición

Hojas de roca total mayores/trazas, Sr-Nd-Pb, U-Th, análisis minerales y parámetros de modelo. La hoja de mayores y trazas contiene SiO2, Fe2O3(T), FeO(T), LOI, Total, Mg#, elementos traza y metadatos de localización descriptiva. La inspección actual confirma que no incluye una columna Li en esa hoja; tampoco aparecen latitud/longitud numéricas como encabezados. No se infiere ausencia universal de Li en todos los productos asociados a la publicación.

Las filas de estándares, réplicas, controles de diferencias y parámetros calculados no son nuevas muestras. No se validó un enlace inequívoco Li–coordenadas, y no se ejecutó un EDA de etiquetas de esta fuente. Se conserva el inventario de campos y hojas para reproducir la revisión.

## Decisión

La preparación registró deferred_transfer_and_linkage. Cero filas admitidas; no atribuir resultados de entrenamiento o parches a esta fuente.
## Inventario de hojas

| Hoja | Filas leídas sin encabezado | Columnas |
| --- | --- | --- |
| Contents | 21 | 1 |
| 1. WR majors and traces | 76 | 54 |
| 2. WR Sr-Nd-Pb isotopes | 21 | 12 |
| 3. WR U-Th isotopes | 30 | 15 |
| 4. Mineral analyses | 145 | 61 |
| 5. Model parameters | 43 | 16 |

## Encabezados de roca total y límites informados

| Columna (1-based) | Encabezado original | Fila de límite |
| --- | --- | --- |
| 1 | — | — |
| 2 | — | — |
| 3 | Sample type | — |
| 4 | Location description | Actlabs detection limit |
| 5 | SiO2 | 0.01 |
| 6 | Al2O3 | 0.01 |
| 7 | Fe2O3(T) | 0.01 |
| 8 | FeO (T) | — |
| 9 | MnO | 0.001 |
| 10 | MgO | 0.01 |
| 11 | CaO | 0.01 |
| 12 | Na2O | 0.01 |
| 13 | K2O | 0.01 |
| 14 | TiO2 | 0.001 |
| 15 | P2O5 | 0.01 |
| 16 | LOI | — |
| 17 | Total | — |
| 18 | Mg# | — |
| 19 | Na2O+K2O | — |
| 20 | — | — |
| 21 | Sc | 1 |
| 22 | V | 5 |
| 23 | Ba | 3 |
| 24 | Sr | 2 |
| 25 | Y | 2 |
| 26 | Zr | 4 |
| 27 | Cr | 20 |
| 28 | Co | 1 |
| 29 | Ni | 20 |
| 30 | Cu | 10 |
| 31 | Zn | 30 |
| 32 | Ga | 1 |
| 33 | Rb | 2 |
| 34 | Nb | 1 |
| 35 | Cs | 0.5 |
| 36 | La | 0.1 |
| 37 | Ce | 0.1 |
| 38 | Pr | 0.05 |
| 39 | Nd | 0.1 |
| 40 | Sm | 0.1 |
| 41 | Eu | 0.05 |
| 42 | Gd | 0.1 |
| 43 | Tb | 0.1 |
| 44 | Dy | 0.1 |
| 45 | Ho | 0.1 |
| 46 | Er | 0.1 |
| 47 | Tm | 0.05 |
| 48 | Yb | 0.1 |
| 49 | Lu | 0.04 |
| 50 | Hf | 0.2 |
| 51 | Ta | 0.1 |
| 52 | Pb | 5 |
| 53 | Th | 0.1 |
| 54 | U | 0.1 |

La vista local siguiente se limita a filas con las dos primeras columnas no vacías. No se certifica que sean todas las muestras ni se utiliza como corpus de ajuste.

## Diccionario y perfil de variables — vista de roca total

Lectura descriptiva local: 44 filas y 54 columnas. Presentes/ausentes según lector; numéricos finitos por coerción estricta, sin imputación ni sustitución de censura. Un texto censurado puede estar presente pero no ser numérico. Las unidades nominales no certifican el método de cada fila.

| Variable | Papel / unidad | Tipo leído | Presentes | Ausentes | Num. finitos | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sin_encabezado_1 | Campo original; semántica según fuente | str | 44 | 0 | 0 | — | — | — |
| sin_encabezado_2 | Campo original; semántica según fuente | str | 44 | 0 | 0 | — | — | — |
| Sample type | Campo original; semántica según fuente | str | 44 | 0 | 0 | — | — | — |
| Location description | Campo original; semántica según fuente | str | 44 | 0 | 0 | — | — | — |
| SiO2 | Componente mayor / volátil (% masa; verificar base) | object | 44 | 0 | 44 | 50.78 | 52.49 | 56.14 |
| Al2O3 | Componente mayor / volátil (% masa; verificar base) | object | 44 | 0 | 44 | 14.37 | 18.1 | 19.41 |
| Fe2O3(T) | Campo original; semántica según fuente | object | 44 | 0 | 44 | 9.74 | 11.26 | 13.4 |
| FeO (T) | Campo original; semántica según fuente | object | 0 | 44 | 0 | — | — | — |
| MnO | Componente mayor / volátil (% masa; verificar base) | object | 44 | 0 | 44 | 0.159 | 0.1835 | 0.25 |
| MgO | Componente mayor / volátil (% masa; verificar base) | object | 44 | 0 | 44 | 2.85 | 4.13 | 5.7 |
| CaO | Componente mayor / volátil (% masa; verificar base) | object | 44 | 0 | 44 | 6.83 | 8.175 | 9.13 |
| Na2O | Componente mayor / volátil (% masa; verificar base) | object | 44 | 0 | 44 | 2.74 | 3.7 | 4.32 |
| K2O | Componente mayor / volátil (% masa; verificar base) | object | 44 | 0 | 44 | 0.34 | 0.52 | 0.96 |
| TiO2 | Componente mayor / volátil (% masa; verificar base) | object | 44 | 0 | 44 | 0.826 | 1.165 | 2.469 |
| P2O5 | Componente mayor / volátil (% masa; verificar base) | object | 44 | 0 | 44 | 0.1 | 0.17 | 1.25 |
| LOI | Componente mayor / volátil (% masa; verificar base) | object | 44 | 0 | 44 | -0.62 | -0.26 | 1.06 |
| Total | Campo original; semántica según fuente | object | 44 | 0 | 44 | 98.08 | 99.33 | 101 |
| Mg# | Campo original; semántica según fuente | object | 44 | 0 | 44 | 39.358 | 46.0883 | 56.2946 |
| Na2O+K2O | Campo original; semántica según fuente | object | 44 | 0 | 44 | 3.17 | 4.28 | 5.1 |
| sin_encabezado_20 | Campo original; semántica según fuente | float64 | 0 | 44 | 0 | — | — | — |
| Sc | Campo original; semántica según fuente | object | 44 | 0 | 44 | 13 | 27 | 40 |
| V | Campo original; semántica según fuente | object | 44 | 0 | 44 | 108 | 268.5 | 502 |
| Ba | Campo original; semántica según fuente | object | 44 | 0 | 44 | 137 | 192 | 320 |
| Sr | Campo original; semántica según fuente | object | 44 | 0 | 44 | 394 | 471 | 522 |
| Y | Campo original; semántica según fuente | object | 44 | 0 | 44 | 14 | 20.5 | 40 |
| Zr | Campo original; semántica según fuente | object | 44 | 0 | 44 | 57 | 66.5 | 142 |
| Cr | Campo original; semántica según fuente | object | 44 | 0 | 12 | 20 | 49.5 | 190 |
| Co | Campo original; semántica según fuente | object | 39 | 5 | 39 | 19 | 30 | 36 |
| Ni | Campo original; semántica según fuente | object | 44 | 0 | 5 | 14 | 40 | 80 |
| Cu | Campo original; semántica según fuente | object | 44 | 0 | 44 | 20 | 60 | 240 |
| Zn | Campo original; semántica según fuente | object | 44 | 0 | 44 | 70 | 80 | 110 |
| Ga | Campo original; semántica según fuente | object | 39 | 5 | 39 | 16 | 18 | 19 |
| Rb | Campo original; semántica según fuente | object | 44 | 0 | 43 | 5 | 8 | 22 |
| Nb | Campo original; semántica según fuente | object | 44 | 0 | 39 | 1 | 1 | 4.3 |
| Cs | Campo original; semántica según fuente | object | 39 | 5 | 39 | 0.6 | 0.9 | 1.6 |
| La | Campo original; semántica según fuente | object | 44 | 0 | 39 | 4.7 | 7.5 | 19.6 |
| Ce | Campo original; semántica según fuente | object | 44 | 0 | 44 | 12.6 | 18 | 47.7 |
| Pr | Campo original; semántica según fuente | object | 39 | 5 | 39 | 1.75 | 2.6 | 6.85 |
| Nd | Campo original; semántica según fuente | object | 39 | 5 | 39 | 8.7 | 12.2 | 32.7 |
| Sm | Campo original; semántica según fuente | object | 39 | 5 | 39 | 2.5 | 3.5 | 8.5 |
| Eu | Campo original; semántica según fuente | object | 39 | 5 | 39 | 0.95 | 1.23 | 2.71 |
| Gd | Campo original; semántica según fuente | object | 39 | 5 | 39 | 2.9 | 3.8 | 9.25 |
| Tb | Campo original; semántica según fuente | object | 39 | 5 | 39 | 0.5 | 0.6 | 1.4 |
| Dy | Campo original; semántica según fuente | object | 39 | 5 | 39 | 3 | 3.8 | 7.7 |
| Ho | Campo original; semántica según fuente | object | 39 | 5 | 39 | 0.6 | 0.8 | 1.5 |
| Er | Campo original; semántica según fuente | object | 39 | 5 | 39 | 1.9 | 2.3 | 4.36 |
| Tm | Campo original; semántica según fuente | object | 39 | 5 | 39 | 0.28 | 0.33 | 0.59 |
| Yb | Campo original; semántica según fuente | object | 39 | 5 | 39 | 1.8 | 2.3 | 4.01 |
| Lu | Campo original; semántica según fuente | object | 39 | 5 | 39 | 0.28 | 0.37 | 0.59 |
| Hf | Campo original; semántica según fuente | object | 39 | 5 | 39 | 1.2 | 1.5 | 3 |
| Ta | Campo original; semántica según fuente | object | 39 | 5 | 39 | 0.1 | 0.1 | 0.3 |
| Pb | Campo original; semántica según fuente | object | 43 | 1 | 38 | 5 | 5 | 11 |
| Th | Campo original; semántica según fuente | object | 44 | 0 | 39 | 0.3 | 0.7 | 3.5 |
| U | Campo original; semántica según fuente | object | 44 | 0 | 39 | 0.1 | 0.2 | 1 |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| data/raw/model_2/research/mcgee_carran_2025/datacite.json | 19459 | 4ecae2e7bb97dcb1588701b8cc226f456889f3f104ac276a259a6b2b1f86f97e |
| data/raw/model_2/research/mcgee_carran_2025/publisher_supplement_1.xlsx | 257765 | fb588ae1d192a19a7a20933a8bd6a465eba48e68e12b28b8259d64cea74e1cc2 |
| data/raw/model_2/research/mcgee_carran_2025/source_inventory.json | 43955 | 822da26e47f665662d7bda06ecde44d78e9ad240f38a2bfa47483b9b4c5bf227 |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/source_decisions.json | Presente |

## Registros históricos recuperados

- [M2_EDA_INTEGRAL_20261201.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
