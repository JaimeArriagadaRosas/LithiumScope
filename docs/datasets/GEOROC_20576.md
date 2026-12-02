# GEOROC 20576 - verificación primaria

**Estado:** investigación específica cerrada; no apto para medir discriminación externa M2.

## Identidad y metodología

Referencia GEOROC [20576], *Parental arc magma compositions dominantly controlled by mantle-wedge thermal structure*, https://doi.org/10.1038/ngeo2788. Subconjunto investigado mediante suplemento original y comparación muestra por muestra, no otra compilación independiente. Las pestañas Data for new samples y Samples with new ICPMS data contienen Sample Name y Li. Se cotejaron Li con tolerancia 0,02 ppm y coordenadas a 0,01°. Los filtros propios del artículo no sustituyen la evaluación de exposición, método ni representatividad superficial.

## Aporte y decisión

De 219 candidatas, nueve cumplen Li, coordenadas y filtros simultáneamente; ninguna acredita método, independencia y afloramiento-píxel. Las nueve tienen 7,48–10,30 ppm, todas bajo 21,6. Aun aceptadas hipotéticamente no permiten AUC de dos clases. No se modificó el corte ni se continuó la adquisición de imágenes.
## Suplementos y cruce original

Se recuperó el suplemento oficial del artículo *Parental arc magma compositions dominantly controlled by mantle-wedge thermal structure* (DOI `10.1038/ngeo2788`), publicado en Nature Geoscience. Descargas verificadas:

- `publication_sources/20576_supplement.pdf`, 434.833 bytes, SHA-256 `3b302359ff1f468d1bad2251f19f79623c67150f5c96b9fa177a00bf5763a5c3`.
- `publication_sources/20576_supplement.xlsx`, 280.239 bytes, SHA-256 `547bb7c6a39bf8615c790b5cc43bfce09c4fe4da11c47274f0d779ca15c448a4`.

El Excel contiene las pestañas `Data for new samples` y `Samples with new ICPMS data`, con una columna explícita `Li` y `Sample Name`. La unión por nombre normalizado y comparación exacta de Li (tolerancia 0,02 ppm) permite rastrear **210 de los 219 registros candidatos GEOROC** de la referencia [20576] a un valor en el suplemento original, sin inventar correspondencia para los nueve restantes.

De esos **210**, las tablas originales marcan **24 con `Passes Filters? = 1`** y **186 con `Passes Filters? = 0`**. **87** muestran además coincidencia geográfica a tolerancia ±0,01 grados en el suplemento; el resto no puede marcarse como coincidencia de coordenadas si el campo no está presente. Los números y las pruebas están disponibles en `georoc_20576_primary_li_crosswalk.csv` y `.json`.

### Restricción decisiva

El indicador `Passes Filters?` corresponde a los filtros del estudio original, no a un control de elegibilidad para prospectividad satelital de LithiumScope. Confirmar el valor Li en la tabla original **no demuestra exposición del material en la superficie del píxel**, método de ensayo individual suficientemente especificado, independencia total de fuentes ni existencia de una etiqueta válida para M2. No se deben convertir los 210 ni los 24 en muestras externas aprobadas.

Procedencia: [GEOROC_PRIMARY_SAMPLE_VERIFICATION.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOROC_PRIMARY_SAMPLE_VERIFICATION.md). Las rutas del registro son históricas.

## Reducción del universo

| Filtro | Número |
|---|---:|
| GEOROC de la publicación 20576 | 219 |
| Li verificado numéricamente contra suplemento original | 210 |
| Li y coordenadas coinciden con suplemento (±0,01°) | 87 |
| Li coincidente y pasó filtros del estudio original | 24 |
| Cumple Li, coordenadas y filtros del estudio simultáneamente | **9** |
| Separadas 100 km o más del corpus Mamani09 completo entre las nueve | **9** |
| Método de Li, independencia bibliográfica y afloramiento-píxel demostrados | **0** |

Las nueve muestras conservadas tienen valores Li entre **7,48 y 10,30 ppm**, todos por debajo del umbral histórico de Li alto de **21,6 ppm**. En consecuencia, aun si sus datos fueran aceptados, forman un conjunto de **una sola clase** (Li bajo). ROC-AUC y discriminación entre clases no serían estimables; no es correcto elegir artificialmente un nuevo umbral con ellas.

### Control de alcance
No se continuó con imágenes Sentinel-2 para este conjunto porque el control de elegibilidad y la distribución de etiquetas hacen que no sea apto para la evaluación binaria externa propuesta. No se buscaron más fuentes ni se reentrenaron modelos.

Procedencia: [GEOROC_20576_EXTERNAL_VALIDATION_DECISION.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOROC_20576_EXTERNAL_VALIDATION_DECISION.md). Las rutas del registro son históricas.

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| results/packaging/historical/model_2/data_research/scientific_lab/results/scientific_simulations/external_geochemistry_audit/georoc_20576_primary_li_crosswalk.csv | 27263 | a1591aa173344b082887b50112273c8d0fd377288e2439e1c40b7c87ede1728a |
| results/packaging/historical/model_2/data_research/scientific_lab/results/scientific_simulations/external_geochemistry_audit/georoc_20576_final_candidate_gate.csv | 3131 | 627ab2313bf3facdf06d116766cb1f24af4272363ca1739acd53d1c63e5a0afb |
| results/packaging/historical/model_2/data_research/scientific_lab/results/scientific_simulations/external_geochemistry_audit/georoc_20576_final_candidate_gate.json | 573 | 782e66926fe6635725a3910298670243c9d868210846580eff751f079b263ccf |

## Registros históricos recuperados

- [GEOROC_PRIMARY_SAMPLE_VERIFICATION.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOROC_PRIMARY_SAMPLE_VERIFICATION.md)
- [GEOROC_20576_EXTERNAL_VALIDATION_DECISION.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOROC_20576_EXTERNAL_VALIDATION_DECISION.md)
