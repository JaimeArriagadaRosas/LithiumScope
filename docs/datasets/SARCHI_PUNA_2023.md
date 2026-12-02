# Sarchi Puna 2023 - materiales de salares

**Estado:** perfilado, diferido por transferencia geográfica y mezcla de materiales.

## Identidad

Sarchi et al. (2023), *Li, δ7Li, 87Sr/86Sr and 143Nd/144Nd of surface samples from Salares Diablillos, Ratones and Centenario*, https://doi.org/10.1594/PANGAEA.954626; serie https://doi.org/10.1594/PANGAEA.954690; artículo https://doi.org/10.1007/s00126-023-01181-z. El original TSV conserva descripción, eventos, coordenadas, isotopía, parámetros y muestras de cuencas argentinas.

## Composición y relevancia

Materiales de agua dulce, salmueras, sal, sedimento, travertino y rocas. Li en µg/g según encabezado; no convertir líquidos a una etiqueta de roca solo por unidad. El objetivo del estudio es investigar movilización y origen del Li mediante isótopos. No contiene los 22 predictores químicos canónicos completos. Se perfila por comentario de material, sin fusionar matrices ni certificar método/precisión por fila.

## Decisión

El inventario M2 registró 26 filas, cero sitios de imagen potenciales según cribado y cero aprobadas. Preparación final: deferred_geographic_transfer. Interés geológico no implica aptitud de clasificación; no se descargaron nuevos parches de esta fuente en esta intervención.
## Diccionario y perfil de variables — tabla PANGAEA sin preámbulo

Lectura descriptiva local: 26 filas y 15 columnas. Presentes/ausentes según lector; numéricos finitos por coerción estricta, sin imputación ni sustitución de censura. Un texto censurado puede estar presente pero no ser numérico. Las unidades nominales no certifican el método de cada fila.

| Variable | Papel / unidad | Tipo leído | Presentes | Ausentes | Num. finitos | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Event | Campo original; semántica según fuente | str | 26 | 0 | 0 | — | — | — |
| Comment | Campo original; semántica según fuente | str | 26 | 0 | 0 | — | — | — |
| Latitude | Coordenada/intervalo (grados nominales) | float64 | 26 | 0 | 26 | -25.325 | -25.2367 | -24.8563 |
| Longitude | Coordenada/intervalo (grados nominales) | float64 | 26 | 0 | 26 | -66.8244 | -66.7552 | -66.6321 |
| Elevation [m] | Campo original; semántica según fuente | int64 | 26 | 0 | 26 | 3830 | 4040 | 4200 |
| Location | Campo original; semántica según fuente | str | 26 | 0 | 0 | — | — | — |
| Li [µg/g] | Campo original; semántica según fuente | int64 | 26 | 0 | 26 | 1 | 68.5 | 1345 |
| δ7Li [‰] | Campo original; semántica según fuente | float64 | 26 | 0 | 26 | -7.8 | 5.55 | 9.7 |
| δ7Li std dev [±] | Campo original; semántica según fuente | float64 | 26 | 0 | 26 | 0.1 | 0.2 | 0.3 |
| 87Sr/86Sr | Campo original; semántica según fuente | float64 | 26 | 0 | 26 | 0.711294 | 0.723044 | 1.12217 |
| 87Sr/86Sr std dev [±] | Campo original; semántica según fuente | float64 | 26 | 0 | 26 | 4e-06 | 7e-06 | 1.6e-05 |
| Sr [µg/g] | Campo original; semántica según fuente | float64 | 5 | 21 | 5 | 22 | 48 | 140 |
| 143Nd/144Nd | Campo original; semántica según fuente | float64 | 4 | 22 | 4 | 0.512261 | 0.512263 | 0.512285 |
| 143Nd/144Nd std dev [±] | Campo original; semántica según fuente | float64 | 4 | 22 | 4 | 4e-06 | 4e-06 | 4e-06 |
| ε-Nd | Campo original; semántica según fuente | float64 | 4 | 22 | 4 | -7.4 | -7.35 | -6.9 |

## Distribución por material informado

No se mezclan las matrices en una distribución de roca total.

| Comentario original | Filas | Li num. | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- |
| Brine from artesian well | 1 | 1 | 642 | 642 | 642 |
| Freshwater sample | 3 | 3 | 1 | 5 | 11 |
| Granite, Oire Eruptive Complex | 1 | 1 | 14 | 14 | 14 |
| Metasandstone, Rio Blanco Metamorphic Complex | 1 | 1 | 46 | 46 | 46 |
| Mica- schist, Rio Blanco Metamorphic Complex | 2 | 2 | 29 | 48.5 | 68 |
| Orthogneis, Oire Eruptive Complex | 1 | 1 | 34 | 34 | 34 |
| Phyllite, Rio Blanco Metamorphic Complex | 1 | 1 | 17 | 17 | 17 |
| Salt from brine pool | 1 | 1 | 174 | 174 | 174 |
| Schist - Tourmaline rich, Rio Blanco Metamorphic Complex | 1 | 1 | 79 | 79 | 79 |
| Surface brine | 6 | 6 | 51 | 781 | 1345 |
| Surface salar sediment | 5 | 5 | 40 | 89 | 837 |
| Surface salt sample | 1 | 1 | 61 | 61 | 61 |
| Travertine deposit, terrace | 2 | 2 | 19 | 48 | 77 |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| data/raw/model_2/research/sarchi_puna_2023/original.tsv | 12651 | aed277144f4549eb335af3413bc2ae8119f075a7a278702a0915a17516070729 |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/source_decisions.json | Presente |

## Registros históricos recuperados

- [M2_EDA_INTEGRAL_20261201.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
