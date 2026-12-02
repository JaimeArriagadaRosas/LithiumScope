# GEOROC Andean Arc - márgenes convergentes

**Estado:** fuente utilizada en M1 y provisionalmente en M2; validación externa independiente no certificada.

## Identidad y contexto

GEOROC/DIGIS, Convergent Margins, https://doi.org/10.25625/PVFZCE. Reglas: https://georoc.eu/georoc/CompRules.html; calidad: https://georoc.eu/georoc/disclaimer.asp; citación: https://georoc.eu/georoc/cite.asp. Integra múltiples publicaciones, métodos, materiales e intervalos geográficos. El export histórico y las particiones oficiales de septiembre 2026 tienen identidades distintas.

## Composición y tratamiento

El export histórico de 23.910 filas y 164 columnas produjo 2.999 registros armonizados; 2.986 permanecen en el combinado tras deduplicación. Los tres CSV oficiales corresponden a Dataverse 219128, 219105 y 219094. El EDA del 26/11 registró 27.077 filas, 2.998 candidatas y 2.755 QC; el del 28/11, 25.975 filas, 2.801 candidatas y 2.577 QC. No se igualan conteos de lectores, filtros ni versiones.

Se conservaron identificación, citas, litología, material, coordenadas mínimas/máximas y método cuando consta. FeOT se convierte a Fe2O3T equivalente por factor 1,111348 cuando corresponde. La recuperación de trazas estableció 2.686 vínculos, 2.532 académicos y 58.708 valores adicionales no faltantes. El enlace retrospectivo asistido por Li no acredita identidad para inferencia.

## Aporte a los modelos

La cohorte espacial 3.420 incluye 2.744 GEOROC; la académica 3.263 incluye 2.589. El solapamiento con el histórico (2.990 claves brutas y 2.750 preparadas en auditoría inicial) impide tratar el nuevo export como independiente.

En diciembre M2 examinó 300 filas Andean Arc en la tabla de procedencia, seleccionó 60 sitios, aceptó 53 para desarrollo provisional y rechazó siete. Cero nuevas etiquetas certificadas en campo. Las 77 filas de expansión histórica no se localizaron como entrada reutilizable en la preparación final.

## Alcance de evaluación externa

El piloto y procesamiento masivo de octubre se realizaron con etiquetas no aprobadas. Los registros siguientes preservan escala, resultados negativos y limitaciones; no constituyen prueba independiente.
## Descarga y candidatos

- Fuente de datos: GEOROC Compilation: Convergent Margins, DOI https://doi.org/10.25625/PVFZCE, archivos publicados en septiembre de 2026, parte 1 (Dataverse ID 219128), parte 2 (219105) y parte 3 (219094), licencia y atribución según las condiciones del repositorio original.
- **Descarga local completada**: `results/scientific_simulations/external_geochemistry_audit/georoc_andean_raw/2026-09-PVFZCE_ANDEAN_ARC_part{1,2,3}.csv`; tamaños 6.836.260, 9.070.244 y 7.738.033 bytes. Huellas SHA-256 registradas en `georoc_andean_audit.json`. Reproductores en `src/lithiumscope/experiments/georoc/download_georoc_andean.py` y `filter_georoc_andean.py`.
- Filtrado transparente: 27.077 registros originales; 3.253 filas con Li numérico, 3.221 de roca total con Li numérico y coordenadas; tras quitar un duplicado exacto de nombre+coordenadas+Li, **3.220 candidatos**. Al medir distancia mínima al manifiesto de las 706 muestras de entrenamiento: **988 candidatos a menos de 50 km**, **2.232 a 50 km o más**.
- Archivos de análisis: `results/scientific_simulations/external_geochemistry_audit/georoc_andean_candidates.csv` y `georoc_andean_audit.json`.
- **Sin validar independencia**: las coordenadas distantes no garantizan fuentes independientes. Falta comprobar las citas y métodos químicos por muestra, unidades y solapamiento bibliográfico, así como obtener parches Sentinel-2 correspondientes antes de probar M2. Ninguna de estas muestras se ha utilizado para entrenamiento o métricas predictivas, y aún hay **0 etiquetas externas aprobadas**.

Procedencia: [GEOCHEMICAL_EVIDENCE_SOURCES.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOCHEMICAL_EVIDENCE_SOURCES.md). Las rutas del registro son históricas.

## Piloto y trazabilidad bibliográfica

- El conjunto real de 3.220 candidatos GEOROC se examinó por referencia, país, ubicación y distancia a los 706 puntos del manifiesto de entrenamiento. Auditoría en `results/scientific_simulations/external_geochemistry_audit/georoc_provenance_screen.csv` y `provenance_screen_summary.json`.
- **31 filas con repetición del identificador de muestra y coordenadas**; 988 candidatas a menos de 50 km del entrenamiento, 202 entre 50 y 100 km y 2.030 a 100 km o más. Hay 1.710 candidatas cuya ubicación indica Chile; 1.093 superaron el filtro provisional de país, distancia, no duplicación y cita no vacía. Una ubicación lejana o referencia distinta **no certifica independencia bibliográfica**.
- Se descargaron parches Sentinel-2 reales en 2025 de cuatro ubicaciones preseleccionadas: citas [27313], [29268], [29484] y [23382], a 156,659; 306,726; 374,638 y 860,859 km del entrenamiento más cercano. **4/4 aceptados**; 76 simulaciones M2, de ellas 52 puntuadas y 24 abstenciones por banda completa ausente.
- Scores basales para las cuatro ubicaciones: 0,318088; 0,157057; 0,313086 y 0,327652. Las concentraciones de Li recogidas en GEOROC son 50,38; 41,60; 5,50 y 9,18 ppm respectivamente, **sin establecer aún que la medición y el parche sean comparables**.
- Artefactos: `pilot_priority_candidates.csv`, `pilot_target_metadata.csv`, `pilot_sentinel/manifest.csv` y `pilot_sentinel/batch/batch_m2.csv`. Código reproducible: `georoc_provenance_screen.py` y `georoc_imagery_pilot.py`.
- **Prohibición metodológica:** no calcular ROC-AUC, Average Precision ni Balanced Accuracy externa de estas cuatro observaciones. Faltan auditoría de métodos geoquímicos, referencias originales, independencia real de las publicaciones/fuentes utilizadas en entrenamiento, escala espacial y suficiencia muestral. El conteo de etiquetas externas aprobadas permanece en **0**.

### Auditoría bibliográfica formal GEOROC (30/10/2026)
- Descargado el índice oficial GEOROC `2024-12-4EZ7ID_CITATIONS.tab` (Dataverse 118276; DOI del dataset `10.25625/4EZ7ID`), conservado en `results/scientific_simulations/external_geochemistry_audit/georoc_citations_2024.tab`. SHA-256 `37e0fd013e30c8d134af3dfd70b87a6f8f43bad8c6870d25611f7532e0aeafa8`.
- De las cuatro referencias del piloto, dos identificadas: [27313] Del Real, Thompson y Carriedo (2018), DOI `10.1016/j.oregeorev.2018.08.034`; [23382] Wieser et al. (2019), DOI `10.1016/j.gca.2019.09.008`. Los identificadores [29268] y [29484] **no están resueltos en el índice 2024**; son referencias de la compilación 2026 cuyo detalle aún requiere consulta documental.
- El manifiesto de entrenamiento de M2 procede de `Mamani09_Table_DR2` (mirror bootstrap), conforme a `docs/data/DATASETS_AND_FEATURES.md (copia historica)`. No se hallaron coincidencias literales de ID de muestra entre las cuatro candidatas del piloto y sus 706 filas de entrenamiento. Este contraste no constituye prueba de independencia bibliográfica ni método analítico.
- Salidas `pilot_bibliography_audit.csv` y `pilot_bibliography_manifest.json`, código `georoc_bibliography_audit.py`. **0 muestras externas formalmente aceptadas**. Deben verificarse métodos analíticos y fuentes originales antes de puntuar exactitud o generalización.

### Comprobación del índice actualizado y gate bibliográfico (30/10/2026)
- El último dataset de bibliografía accesible en Dataverse `doi:10.25625/4EZ7ID` contiene aún el archivo `2024-12-4EZ7ID_CITATIONS.tab`. No incluye las referencias GEOROC [29268] y [29484] de la compilación de septiembre 2026. Estas dos no deben darse como resueltas.
- Se confirmaron externamente las publicaciones de [27313] (Del Real et al., 2018; DOI `10.1016/j.oregeorev.2018.08.034`) y [23382] (Wieser et al., 2019; DOI `10.1016/j.gca.2019.09.008` y manuscrito aceptado en `https://ora.ox.ac.uk/objects/uuid:73ede734-fc13-4832-b0cb-a6fbb946706f`). No confundir confirmación bibliográfica con método de Li confirmado para cada muestra.
- Gate reproducible `src/lithiumscope/experiments/georoc/georoc_eligibility_gate.py`; resultados `results/scientific_simulations/external_geochemistry_audit/pilot_eligibility_gate.csv` y `pilot_eligibility_gate.json`. 2 referencias bibliográficas confirmadas, 2 no resueltas, **0 etiquetas externas aceptadas**.
- Bloqueos actuales: método concreto de la medición de Li, correspondencia muestra-publicación, independencia respecto del dataset Mamani09 y escala representativa del parche Sentinel-2. Sin estos controles no se calcularán métricas de precisión externa.

Procedencia: [GEOCHEMICAL_EVIDENCE_SOURCES.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOCHEMICAL_EVIDENCE_SOURCES.md). Las rutas del registro son históricas.

## Resultado exploratorio masivo

- 498 coordenadas únicas recorridas.
- 407 coordenadas con imagen Sentinel-2 aceptada y puntuación.
- 91 coordenadas sin escena aceptada (`NO_ACCEPTED_SCENE`); no confundir con fallos de cómputo.
- 1.307 filas de muestras originales en el subconjunto prefiltrado.
- 1.010 filas de muestras enlazadas a una coordenada puntuada: 249 Li alto y 761 Li bajo; 297 sin puntuación.
- 7.733 evaluaciones de escenarios (407 × 19): 5.291 puntuadas y 2.442 abstenciones esperadas por supresión de bandas.

### Evaluación *exploratoria* por fila de muestra
- ROC-AUC: **0,647943**.
- Average Precision: **0,358364**.
- Balanced Accuracy a 0,5: **0,504127**.
- Balanced Accuracy al umbral histórico 0,087522: **0,654128**.
- Distribución de puntuaciones: media 0,14665; mediana 0,11428; rango 0,02033–0,66842.

**Advertencia científica fundamental:** estos números no son una evaluación externa científicamente validada. Existen 1.010 filas geoquímicas pero solo 407 localizaciones espectrales; 21 ubicaciones contienen registros de ambas clases, que comparten idéntico score. Esta pseudorreplicación y la falta de verificación independiente por muestra impiden interpretar la ROC-AUC anterior como estimación imparcial de generalización. El umbral histórico optimizado sobre predicciones OOF tampoco debe usarse para afirmar desempeño externo certificado.

### Qué significa el resultado
La puntuación espectral contiene cierta señal asociativa descriptiva frente al umbral de Li (21,6 ppm) en el subconjunto GEOROC recopilado. Sin embargo, la clasificación con umbral de 0,5 está cerca del azar y la capacidad predictiva real sigue siendo incierta. No se infieren depósitos, reservas ni concentraciones futuras.

Procedencia: [GEOROC_BACKGROUND_FINAL_ANALYSIS.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOROC_BACKGROUND_FINAL_ANALYSIS.md). Las rutas del registro son históricas.

## Auditoría externa final

Cruce con registros primarios, Li numérico, material, coordenadas, duplicación de IDs, profundidad de perforación, litología, distancia a 706 puntos de entrenamiento y tabla bibliográfica oficial.
Se conservan en el ledger todos los registros, el estado individual y el motivo de exclusión o revisión.

### Limitación científica
La tabla de referencias contiene datos bibliográficos, **no demuestra el método específico de Li ni la independencia de las publicaciones**. Los datos de roca y el score de una escena de 640 m miden objetos distintos; requieren verificación geológica de correspondencia espacial.
Una ubicación a más de 100 km del entrenamiento es solo un filtro de proximidad, no un criterio suficiente de independencia.
No se calculan AUC, AP ni BA externas hasta cumplir las condiciones de evidencia. Cuatro inferencias piloto no son una prueba de generalización.

Procedencia: [GEOCHEMICAL_EXTERNAL_VALIDATION_FINAL.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOCHEMICAL_EXTERNAL_VALIDATION_FINAL.md). Las rutas del registro son históricas.

## Control del corpus completo

La auditoría inicial comparó GEOROC solamente con las **706 filas seleccionadas para M2**. Esta versión también utiliza las **1.788 filas del archivo original Mamani09_Table_DR2**, evitando declarar independientes muestras que no llegaron al subconjunto de entrenamiento.
- 426 registros GEOROC dentro de 250 m de alguna coordenada Mamani09; **17** también coinciden en Li dentro de tolerancia (señal de posible muestra compartida, no identidad probada).
- 1.346 dentro de 50 km de Mamani09 completo y 1.518 dentro de 100 km; frente a los 1.190 previamente próximos al subconjunto M2, el control del corpus total descubre riesgos adicionales.
- De los 1.450 candidatos preliminares en revisión, **1.307** quedan a 100 km o más de Mamani09 completo. **Ninguno está todavía aprobado**.
- Trazabilidad completa en `results/scientific_simulations/external_geochemistry_audit/full_mamani_contamination_audit.csv` y `full_mamani_contamination_audit.json`; script `src/lithiumscope/experiments/georoc/georoc_full_mamani_audit.py`.
**Estado científico:** robustez computacional y simulaciones terminadas; exactitud predictiva M2 sobre etiquetas externas independientes NO demostrada. No sustituir la revisión geológica y metodológica por el criterio de distancia o por el simple año de publicación.

Procedencia: [GEOCHEMICAL_EXTERNAL_VALIDATION_FINAL.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOCHEMICAL_EXTERNAL_VALIDATION_FINAL.md). Las rutas del registro son históricas.

## Perfil EDA recuperado

Ejecución eda_20261128T113158_855766Z_5edd6ff3. Perfil persistido, no un nuevo ajuste. Conteos de la vista candidata, no del original completo.

| Variable | Papel | Presentes | Ausentes | Num. finitos | Mín. | Q25 | Mediana | Q75 | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| source_unique_id | Identidad / procedencia / partición | 2801 | 0 | 2801 | 44186 | 388821 | 894416 | 1.89593e+06 | 3.14188e+06 |
| source_publication | Identidad / procedencia / partición | 2801 | 0 | 0 | — | — | — | — | — |
| source_tectonic_setting | Identidad / procedencia / partición | 2801 | 0 | 0 | — | — | — | — | — |
| source_location | Identidad / procedencia / partición | 2801 | 0 | 0 | — | — | — | — | — |
| source_sample | Identidad / procedencia / partición | 2801 | 0 | 0 | — | — | — | — | — |
| Sample_type | Contexto categórico geológico | 2801 | 0 | 0 | — | — | — | — | — |
| Rock_type | Contexto categórico geológico | 2801 | 0 | 0 | — | — | — | — | — |
| Longitude_min | Coordenada/intervalo (grados nominales) | 2801 | 0 | 2801 | -80.0021 | -72.598 | -71.1517 | -69.21 | -66.5364 |
| Longitude_max | Coordenada/intervalo (grados nominales) | 2801 | 0 | 2801 | -80.0021 | -72.598 | -71.1517 | -69.21 | -66.5364 |
| Latitude_min | Coordenada/intervalo (grados nominales) | 2801 | 0 | 2801 | -55 | -36.2 | -24.6839 | -15.1433 | 6.33166 |
| Latitude_max | Coordenada/intervalo (grados nominales) | 2801 | 0 | 2801 | -55 | -36.2 | -24.6839 | -15.1433 | 6.33166 |
| Age (Ma) | Edad/contexto; unidad según encabezado | 0 | 2801 | 0 | — | — | — | — | — |
| SiO2 | Componente mayor / volátil (% masa; verificar base) | 2704 | 97 | 2704 | 38 | 53.9979 | 59.3 | 64.5625 | 93.925 |
| TiO2 | Componente mayor / volátil (% masa; verificar base) | 2729 | 72 | 2729 | 0 | 0.573 | 0.82 | 1.06 | 5.1 |
| Al2O3 | Componente mayor / volátil (% masa; verificar base) | 2729 | 72 | 2729 | 0.37 | 15.41 | 16.36 | 17.2687 | 25.6 |
| Fe2O3 | Componente mayor / volátil (% masa; verificar base) | 2728 | 73 | 2728 | 0 | 4.05642 | 6.3458 | 8.46847 | 17.1036 |
| MnO | Componente mayor / volátil (% masa; verificar base) | 2728 | 73 | 2728 | 0 | 0.07 | 0.1 | 0.149618 | 0.98 |
| MgO | Componente mayor / volátil (% masa; verificar base) | 2729 | 72 | 2729 | 0 | 1.65 | 2.90387 | 4.40169 | 40.75 |
| CaO | Componente mayor / volátil (% masa; verificar base) | 2729 | 72 | 2729 | 0.0738704 | 3.84 | 5.57 | 7.64 | 20.66 |
| Na2O | Componente mayor / volátil (% masa; verificar base) | 2729 | 72 | 2729 | 0 | 3.21 | 3.73 | 4.24 | 10.07 |
| K2O | Componente mayor / volátil (% masa; verificar base) | 2729 | 72 | 2729 | 0 | 1.13591 | 2.04 | 3.15 | 9.63 |
| P2O5 | Componente mayor / volátil (% masa; verificar base) | 2723 | 78 | 2723 | 0 | 0.15 | 0.21 | 0.3 | 1.34274 |
| Li_icpms | Objetivo/etiqueta Li (ppm) | 2801 | 0 | 2801 | 0 | 9.91 | 14.88 | 22.4222 | 4160 |
| Th_icpms | Traza canónica M1 (ppm; método según fuente) | 2752 | 49 | 2752 | 0 | 2.25561 | 5.1897 | 10.397 | 111 |
| U_icpms | Traza canónica M1 (ppm; método según fuente) | 2478 | 323 | 2478 | 0 | 0.667016 | 1.40709 | 3.2 | 115 |
| Rb_icpms | Traza canónica M1 (ppm; método según fuente) | 2787 | 14 | 2787 | 0.032 | 22.8045 | 52 | 107.821 | 2176.59 |
| Cs_icpms | Traza canónica M1 (ppm; método según fuente) | 2295 | 506 | 2295 | 0 | 1 | 2 | 4.68375 | 8992.98 |
| Nb_icpms | Traza canónica M1 (ppm; método según fuente) | 2729 | 72 | 2729 | 0 | 3.4 | 7 | 12 | 164.03 |
| Ta_icpms | Traza canónica M1 (ppm; método según fuente) | 2444 | 357 | 2444 | 0 | 0.25 | 0.502841 | 1.01569 | 39.2417 |
| Pb_icpms | Traza canónica M1 (ppm; método según fuente) | 2436 | 365 | 2436 | 0 | 7.00783 | 11.1086 | 17 | 1028.97 |
| Ba_icpms | Traza canónica M1 (ppm; método según fuente) | 2747 | 54 | 2747 | 1.32 | 305.95 | 544.85 | 743.5 | 5121.87 |
| Sr_icpms | Traza canónica M1 (ppm; método según fuente) | 2787 | 14 | 2787 | 0 | 298.73 | 459 | 608.994 | 2910 |
| Zr_icpms | Traza canónica M1 (ppm; método según fuente) | 2758 | 43 | 2758 | 0 | 84.0367 | 129.687 | 186.952 | 714.517 |
| V_icpms | Traza canónica M1 (ppm; método según fuente) | 2589 | 212 | 2589 | 0 | 70 | 138.704 | 205.242 | 671.1 |
| Hf_icpms | Traza canónica M1 (ppm; método según fuente) | 2304 | 497 | 2304 | 0 | 2.48735 | 3.60091 | 4.98925 | 17.2994 |
| Longitude | Coordenada/intervalo (grados nominales) | 2801 | 0 | 2801 | -80.0021 | -72.598 | -71.1517 | -69.21 | -66.5364 |
| Latitude | Coordenada/intervalo (grados nominales) | 2801 | 0 | 2801 | -55 | -36.2 | -24.6839 | -15.1433 | 6.33166 |
| Fe_total_provenance | Campo original; semántica según fuente | 2801 | 0 | 0 | — | — | — | — | — |
| Sample_type_raw | Campo original; semántica según fuente | 2801 | 0 | 0 | — | — | — | — | — |
| Sample_material_code | Campo original; semántica según fuente | 2801 | 0 | 0 | — | — | — | — | — |
| Sample_material_batch_id | Campo original; semántica según fuente | 2801 | 0 | 2801 | 3345 | 13695 | 20576 | 25370 | 30076 |
| SUM (no water) | Componente mayor / volátil (% masa; verificar base) | 2696 | 105 | 2696 | 75.87 | 97.7319 | 99.0493 | 99.9959 | 104.083 |
| source_dataset | Identidad / procedencia / partición | 2801 | 0 | 0 | — | — | — | — | — |
| source_file | Identidad / procedencia / partición | 2801 | 0 | 0 | — | — | — | — | — |
| source_row_position | Identidad / procedencia / partición | 2801 | 0 | 2801 | 40 | 2015 | 3949 | 6194 | 9607 |
| source_li_unit | Identidad / procedencia / partición | 2801 | 0 | 0 | — | — | — | — | — |
| source_li_method | Identidad / procedencia / partición | 2801 | 0 | 0 | — | — | — | — | — |
| source_coordinate_crs | Identidad / procedencia / partición | 2801 | 0 | 0 | — | — | — | — | — |
| source_li_raw | Identidad / procedencia / partición | 2801 | 0 | 2801 | 0 | 9.91 | 14.88 | 22.4222 | 4160 |
| source_feot_raw | Identidad / procedencia / partición | 2255 | 546 | 2255 | 0 | 4 | 6.07 | 8.04 | 15.39 |
| source_fe2o3_raw | Identidad / procedencia / partición | 502 | 2299 | 502 | 0.15 | 2.68 | 4.93 | 6.61 | 12.31 |

### lithium_bands.csv

| Li_icpms | base_raw | candidate | candidate_qc_no_identity_flag |
| --- | --- | --- | --- |
| (-inf, 0.0] | 8 | 7 | 0 |
| (0.0, 5.0] | 177 | 160 | 1 |
| (5.0, 10.0] | 731 | 583 | 2 |
| (10.0, 20.0] | 1629 | 1209 | 3 |
| (20.0, 40.0] | 889 | 623 | 0 |
| (40.0, 60.0] | 118 | 89 | 0 |
| (60.0, 80.0] | 21 | 15 | 0 |
| (80.0, 100.0] | 15 | 12 | 0 |
| (100.0, 126.12] | 11 | 10 | 0 |
| (126.12, 696.0] | 79 | 79 | 0 |
| (696.0, 1000.0] | 2 | 2 | 0 |
| (1000.0, inf] | 12 | 12 | 0 |

### cohort_summary.csv

| source | rows | finite_target | target_min | target_median | target_q75 | target_max |
| --- | --- | --- | --- | --- | --- | --- |
| georoc_andean_202609 | 2801 | 2801 | 0 | 14.88 | 22.4222 | 4160 |

Tabla spatial_coverage.csv: 126 filas y 5 columnas; consultar evidencia completa.

Tabla overlap_audit.csv: 2801 filas y 10 columnas; consultar evidencia completa.

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/model_1/experiments/data_sources/profiles/georoc_andean_202609/eda_20261128T113158_855766Z_5edd6ff3/manifest.json | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_andean_202609/eda_20261128T113158_855766Z_5edd6ff3/tables/candidate_view.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_andean_202609/eda_20261128T113158_855766Z_5edd6ff3/tables/cohort_summary.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_andean_202609/eda_20261128T113158_855766Z_5edd6ff3/tables/feature_profiles.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_andean_202609/eda_20261128T113158_855766Z_5edd6ff3/tables/ingestion_audit.json | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_andean_202609/eda_20261128T113158_855766Z_5edd6ff3/tables/lithium_bands.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_andean_202609/eda_20261128T113158_855766Z_5edd6ff3/tables/lithology.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_andean_202609/eda_20261128T113158_855766Z_5edd6ff3/tables/missingness.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_andean_202609/eda_20261128T113158_855766Z_5edd6ff3/tables/overlap_audit.csv | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_andean_202609/eda_20261128T113158_855766Z_5edd6ff3/tables/raw_source_identity.json | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_andean_202609/eda_20261128T113158_855766Z_5edd6ff3/tables/raw_structure_audit.json | Presente |
| results/model_1/experiments/data_sources/profiles/georoc_andean_202609/eda_20261128T113158_855766Z_5edd6ff3/tables/spatial_coverage.csv | Presente |

Lectura: data/raw/model_1/georoc/GEOROC_Andean_Arc_LithiumScope.csv; codificación utf-8-sig.

## Distribución descriptiva de litio

| Estadístico | Valor |
| --- | --- |
| Campo | LI(PPM) |
| Filas | 23910 |
| Numéricos finitos | 3221 |
| Positivos | 3213 |
| Cero | 8 |
| Negativos | 0 |
| Media | 51.3107 |
| SD muestral | 296.871 |
| Mínimo | 0 |
| Q25 | 10 |
| Mediana | 15.6 |
| Q75 | 25 |
| Q95 | 70 |
| Máximo | 5740 |

| Intervalo (ppm) | Filas |
| --- | --- |
| (-inf, 0.0] | 8 |
| (0.0, 5.0] | 177 |
| (5.0, 10.0] | 629 |
| (10.0, 20.0] | 1301 |
| (20.0, 40.0] | 733 |
| (40.0, 60.0] | 159 |
| (60.0, 80.0] | 74 |
| (80.0, 100.0] | 15 |
| (100.0, 696.0] | 95 |
| (696.0, inf] | 30 |

Se resume el campo leído; no es una población admitida por ese solo hecho.

## Diccionario y perfil de variables — export histórico

Lectura descriptiva local: 23910 filas y 164 columnas. Presentes/ausentes según lector; numéricos finitos por coerción estricta, sin imputación ni sustitución de censura. Un texto censurado puede estar presente pero no ser numérico. Las unidades nominales no certifican el método de cada fila.

| Variable | Papel / unidad | Tipo leído | Presentes | Ausentes | Num. finitos | Mín. | Mediana | Máx. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CITATIONS | Campo original; semántica según fuente | str | 23910 | 0 | 0 | — | — | — |
| TECTONIC SETTING | Campo original; semántica según fuente | str | 23910 | 0 | 0 | — | — | — |
| LOCATION | Campo original; semántica según fuente | str | 23910 | 0 | 0 | — | — | — |
| LOCATION COMMENT | Campo original; semántica según fuente | str | 16313 | 7597 | 0 | — | — | — |
| LATITUDE MIN | Coordenada/intervalo (grados nominales) | float64 | 23910 | 0 | 23910 | -83.2665 | -26.006 | 48.67 |
| LATITUDE MAX | Coordenada/intervalo (grados nominales) | float64 | 23910 | 0 | 23910 | -83.2665 | -26.09 | 48.67 |
| LONGITUDE MIN | Coordenada/intervalo (grados nominales) | float64 | 23910 | 0 | 23910 | -94.666 | -70.586 | 123.587 |
| LONGITUDE MAX | Coordenada/intervalo (grados nominales) | float64 | 23910 | 0 | 23910 | -94.666 | -70.7285 | 123.587 |
| LAND OR SEA | Campo original; semántica según fuente | str | 23910 | 0 | 0 | — | — | — |
| ELEVATION MIN | Campo original; semántica según fuente | float64 | 1605 | 22305 | 1605 | -406.98 | 3100 | 5890 |
| ELEVATION MAX | Campo original; semántica según fuente | float64 | 1887 | 22023 | 1887 | -406.98 | 2899.05 | 5890 |
| SAMPLE NAME | Campo original; semántica según fuente | str | 23910 | 0 | 0 | — | — | — |
| ROCK CLASS | Campo original; semántica según fuente | str | 23910 | 0 | 0 | — | — | — |
| ROCK TEXTURE | Campo original; semántica según fuente | str | 1057 | 22853 | 0 | — | — | — |
| DRILL DEPTH MIN | Campo original; semántica según fuente | float64 | 559 | 23351 | 559 | 0.065 | 247 | 2538 |
| DRILL DEPTHAX | Campo original; semántica según fuente | float64 | 560 | 23350 | 560 | 0.01 | 244 | 2538 |
| ALTERATION | Campo original; semántica según fuente | str | 831 | 23079 | 0 | — | — | — |
| MINERAL | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| MATERIAL | Campo original; semántica según fuente | str | 23910 | 0 | 0 | — | — | — |
| SIO2(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 21777 | 2133 | 21777 | 0 | 59.89 | 97.69 |
| TIO2(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 21326 | 2584 | 21326 | 0 | 0.79 | 5.89 |
| B2O3(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| AL2O3(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 21305 | 2605 | 21305 | 0 | 16.25 | 38.81 |
| CR2O3(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| FE2O3(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 4064 | 19846 | 4064 | 0 | 3.04 | 22.4522 |
| FEO(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| FEOT(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 17514 | 6396 | 17514 | 0 | 5.74 | 89.05 |
| CAO(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 21361 | 2549 | 21361 | 0 | 5.48 | 61.6 |
| MGO(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 21314 | 2596 | 21314 | 0 | 2.79949 | 48.53 |
| MNO(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 21017 | 2893 | 21017 | 0 | 0.104 | 42 |
| NIO(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| K2O(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 21514 | 2396 | 21514 | 0 | 2.09 | 23.1 |
| NA2O(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 21416 | 2494 | 21416 | -0.02 | 3.71 | 10.27 |
| P2O5(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 20823 | 3087 | 20823 | 0 | 0.21 | 9.38 |
| H2O(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| H2OP(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| H2OM(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| H2OT(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| CO2(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| CO1(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| F(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| CL(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| CL2(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| OH(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| CH4(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| SO2(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| SO3(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| SO4(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| S(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| LOI(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| VOLATILES(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| O(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| OTHERS(WT%) | Componente mayor / volátil (% masa; verificar base) | float64 | 0 | 23910 | 0 | — | — | — |
| HE(CCM/G) | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE(CCMSTP/G) | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE3(CCMSTP/G) | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE3(AT/G) | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE4(CCM/G) | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE4(CCMSTP/G) | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE4(AT/G) | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE4(MOLE/G) | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE4(NCC/G) | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE(NCC/G) | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| LI(PPM) | Objetivo/etiqueta Li (ppm) | float64 | 3221 | 20689 | 3221 | 0 | 15.6 | 5740 |
| BE(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| B(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| C(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| CO2(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| F(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| NA(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| MG(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| AL(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| P(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| S(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| CL(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| K(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| CA(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| SC(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| TI(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| V(PPM) | Concentración traza (ppm) | float64 | 15545 | 8365 | 15545 | 0 | 132 | 3011 |
| CR(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| MN(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| FE(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| CO(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| NI(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| CU(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| ZN(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| GA(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| GE(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| AS(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| SE(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| BR(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| RB(PPM) | Concentración traza (ppm) | float64 | 19746 | 4164 | 19746 | 0 | 57 | 2176.59 |
| SR(PPM) | Concentración traza (ppm) | float64 | 21097 | 2813 | 21097 | 0 | 454 | 19750 |
| Y(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| ZR(PPM) | Concentración traza (ppm) | float64 | 18533 | 5377 | 18533 | 0 | 139.842 | 3921.99 |
| NB(PPM) | Concentración traza (ppm) | float64 | 17358 | 6552 | 17358 | 0 | 7.6 | 2025 |
| MO(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| RU(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| RH(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| PD(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| AG(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| CD(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| IN(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| SN(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| SB(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| TE(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| I(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| CS(PPM) | Concentración traza (ppm) | float64 | 11386 | 12524 | 11386 | 0 | 1.75 | 8992.98 |
| BA(PPM) | Concentración traza (ppm) | float64 | 19532 | 4378 | 19532 | 0 | 551.476 | 71000 |
| LA(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| CE(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| PR(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| ND(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| SM(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| EU(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| GD(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| TB(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| DY(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| HO(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| ER(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| TM(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| YB(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| LU(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| HF(PPM) | Concentración traza (ppm) | float64 | 13274 | 10636 | 13274 | -0.1 | 3.9 | 465.64 |
| TA(PPM) | Concentración traza (ppm) | float64 | 12019 | 11891 | 12019 | 0 | 0.61 | 952 |
| W(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| RE(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| OS(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| IR(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| PT(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| AU(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| HG(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| TL(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| PB(PPM) | Concentración traza (ppm) | float64 | 12048 | 11862 | 12048 | 0 | 10 | 74800 |
| BI(PPM) | Concentración traza (ppm) | float64 | 0 | 23910 | 0 | — | — | — |
| TH(PPM) | Concentración traza (ppm) | float64 | 17138 | 6772 | 17138 | 0 | 5.3 | 2033 |
| U(PPM) | Concentración traza (ppm) | float64 | 13349 | 10561 | 13349 | 0 | 1.54433 | 2200 |
| ND143_ND144 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| ND143_ND144_INI | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| EPSILON_ND | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| SR87_SR86 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| SR87_SR86_INI | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| PB206_PB204 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| PB206_PB204_INI | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| PB207_PB204 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| PB207_PB204_INI | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| PB208_PB204 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| PB208_PB204_INI | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| OS184_OS188 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| OS186_OS188 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| OS187_OS186 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| OS187_OS188 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| RE187_OS186 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| RE187_OS188 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HF176_HF177 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE3_HE4 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE3_HE4(R/R(A)) | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE4_HE3 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| HE4_HE3(R/R(A)) | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| K40_AR40 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| AR40_K40 | Campo original; semántica según fuente | float64 | 0 | 23910 | 0 | — | — | — |
| UNIQUE_ID | Identidad / procedencia / partición | float64 | 23910 | 0 | 23910 | 34273 | 771126 | 3.14474e+06 |
| Unnamed: 163 | Separador/columna sin nombre | float64 | 0 | 23910 | 0 | — | — | — |

## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| data/raw/model_1/georoc/GEOROC_Andean_Arc_LithiumScope.csv | 10993168 | 40ee961450b55f708909e5f90ba3bbb686255d3595a16507fb7d09b66c5d104e |
| data/raw/model_1/georoc/GEOROC_Andean_Arc_LithiumScope.csv.source | 19089536 | 04229216274be1480c26fbe168d3bf0a5e2beebf6c950e4380e5af1e1957948f |
| data/raw/model_1/research/georoc_andean_202609/2026-09-PVFZCE_ANDEAN_ARC_part1.csv | 6836260 | 647966b32642574d9755939ac83d45ef8cd46fc8c6283cfe32d1adb6aaf0d0d2 |
| data/raw/model_1/research/georoc_andean_202609/2026-09-PVFZCE_ANDEAN_ARC_part2.csv | 9070244 | 0e603d7a77157943cb56709e1b3d4d23f6b23cec5904ade27d85d78e4fde507e |
| data/raw/model_1/research/georoc_andean_202609/2026-09-PVFZCE_ANDEAN_ARC_part3.csv | 7738033 | f7ba4a43cde80b106407ad97632f7e8a981f8dc44acbdee4e4b844851ec96365 |
| data/raw/model_1/research/georoc_andean_202609/acquisition.json | 872 | 3185ca000233e15e561da344c567c5b8292abdbd2a6937a98e1daa9afa28f584 |
| data/raw/model_1/research/georoc_andean_202609/partition_plan.json | 359 | 963fe28641da7f26e6166fb15e29399642942284eb8debd4c7828981b7bfbabd |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| results/packaging/historical/model_2/data_research/scientific_lab/results/scientific_simulations/external_geochemistry_audit/external_validation_decision_ledger.csv | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/source_provenance.csv | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/acquisition_review.csv | Presente |
| results/model_1/experiments/expansion/runs/20261126T145129_ee7f5431 | Presente |
| results/model_1/experiments/expansion/recovery/linked/20261126T163242_d5f5c5fe | Presente |

## Índice bibliográfico y exposición

Metadatos bibliográficos GEOROC: DOI https://doi.org/10.25625/4EZ7ID. En el catálogo histórico se resolvieron 5.334 IDs y 6.474 entradas de pie. El índice conserva procedencia bibliográfica, no método analítico por muestra. Los DOI 10.5281/zenodo.4575375 y 10.5281/zenodo.6518319 figuran en la revisión de procedencia; su coincidencia no demuestra identidad de muestra.

## Diagnóstico descriptivo complementario

Fuente leída: data/raw/model_1/georoc/GEOROC_Andean_Arc_LithiumScope.csv. Spearman por pares numéricos finitos, sin imputación, mínimo 10 pares y variabilidad no nula. Se muestran hasta 12 asociaciones por magnitud absoluta entre campos químicos/espectrales reconocidos y Li. Es una descripción de la tabla completa, no selección de predictores ni estimación de generalización. La asociación puede reflejar fuente, composición o dependencia espacial; no demuestra causalidad.

| Variable | Pares finitos | Spearman |
| --- | --- | --- |
| CS(PPM) | 2465 | 0.586963 |
| PB(PPM) | 2728 | 0.579871 |
| RB(PPM) | 3115 | 0.53174 |
| U(PPM) | 2767 | 0.486649 |
| TH(PPM) | 3040 | 0.471892 |
| CAO(WT%) | 2926 | -0.463805 |
| FEOT(WT%) | 2429 | -0.454963 |
| TA(PPM) | 2582 | 0.453766 |
| SIO2(WT%) | 2929 | 0.447504 |
| NB(PPM) | 2932 | 0.443394 |
| K2O(WT%) | 2936 | 0.437697 |
| V(PPM) | 2785 | -0.422619 |

### Distribución por MATERIAL

887 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| / WR [13695] | 785 |
| / WR [20960] | 354 |
| / WR [20576] | 342 |
| / WR [14524] | 322 |
| / WR [10691] | 277 |
| / WR [26689] | 189 |
| / WR [26874] | 189 |
| / WR [4315] | 183 |
| / WR [27006] | 180 |
| / WR [8494] | 173 |
| / WR [14850] | 171 |
| / WR [8991] | 163 |
| Otras categorías | 20582 |

### Distribución por ROCK CLASS

3275 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| / ANDESITE [13695] | 446 |
| / IGNIMBRITIC TUFF [10691] | 277 |
| / NOT GIVEN [20576] | 262 |
| / ANDESITE [14524] | 222 |
| / ANDESITE [20960] | 205 |
| / NOT GIVEN [4315] | 183 |
| / NOT GIVEN [3992] | 158 |
| / RHYOLITE [13695] | 147 |
| / ALKALI BASALT [18602] | 127 |
| / NOT GIVEN [14850] | 127 |
| / BASALT [22118] | 122 |
| / RHYOLITE [17861] | 113 |
| Otras categorías | 21521 |

### Distribución por TECTONIC SETTING

1 categorías observadas; hasta 12 principales, resto agregado.

| Categoría | Filas |
| --- | --- |
| CONVERGENT MARGIN | 23910 |

## Registros históricos recuperados

- [M1_FUENTES_Y_CIERRE.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_FUENTES_Y_CIERRE.md)
- [GEOROC_BACKGROUND_FINAL_ANALYSIS.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOROC_BACKGROUND_FINAL_ANALYSIS.md)
- [M1_GEOROC_RESTAURACION_Y_FUENTES_20261129.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_GEOROC_RESTAURACION_Y_FUENTES_20261129.md)

## Revisión de material y método por muestra

- Se descargaron los PDF originales de González Alarcón (2023, tesis Universidad de Concepción; bitstream `def510a7-f45a-400c-acef-37ab5a1073a0`) y material metodológico de Wieser et al. (2019, EarthArXiv `1167/download/2644/`). Se almacenaron en `results/scientific_simulations/external_geochemistry_audit/primary_sources/` con SHA-256 registrados en `pilot_sample_method_surface_audit.json`.
- La muestra **CPV-16-429** aparece en la tesis de Chollay, con 41,6 ppm de Li, pero corresponde a **enclave plutónico**; la equivalencia entre el punto de muestreo, el afloramiento y el parche de 640 m no está demostrada. La publicación describe procedimientos ICP-MS/ICP-OES para grupos de elementos: no adjudicar sin prueba cuál produjo específicamente el Li.
- La muestra **06HU02** de GEOROC tiene **profundidad de perforación 100,1 m** (Esperanza Copper Porphyry), incompatible con el supuesto de que Li en la muestra representa material superficial medido por Sentinel-2. Se marca `EXCLUDE_BURIED_DRILL_SAMPLE`, aunque su dato geoquímico se conserva trazablemente.
- La muestra **AD0066-15**: coincidencia por nombre con tabla de la publicación Del Real et al.; requiere verificar preparación y ruta específica del Li ante posible uso de fundentes con litio. **G0020315-1**: aparece en material metodológico de Wieser et al. y la publicación describe ICP-MS de elementos traza; pendiente comprobar columna Li de tabla primaria.
- Salidas reproducibles `pilot_sample_method_surface_audit.csv`/`.json`, script `src/lithiumscope/experiments/georoc/georoc_sample_method_audit.py`. **Cero etiquetas externas aprobadas para métricas de precisión M2.** No confundir inferencias espectrales exploratorias con validación geoquímica.

Procedencia: [GEOCHEMICAL_EVIDENCE_SOURCES.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOCHEMICAL_EVIDENCE_SOURCES.md). Las rutas del registro son históricas.

## Tamizaje de referencias

- Se cruzaron los 3.220 candidatos originales de GEOROC con sus registros primarios, datos de perforación, tipo de roca, duplicados, distancia al entrenamiento y tabla bibliográfica de diciembre 2024. Script reproducible: `src/lithiumscope/experiments/georoc/georoc_extended_screen.py`.
- Clasificación **excluyente por prioridad**: 1.190 a menos de 100 km del entrenamiento, 31 con identificador/ubicación repetidos, 136 con profundidad de perforación positiva, 352 plutónicos cuya correspondencia superficial requiere revisión, 61 sin bibliografía en el índice y **1.450 a revisión de método/representatividad**, no aprobados.
- **3.088** de los 3.220 candidatos tienen un identificador bibliográfico presente en la tabla 2024; eso no prueba método de Li ni independencia de fuentes. Los 132 restantes incluyen candidatos excluidos por criterios anteriores: no confundir esta cifra con los 61 que alcanzaron el filtro de bibliografía.
- Archivo completo de auditoría `results/scientific_simulations/external_geochemistry_audit/georoc_extended_evidence_screen.csv`, resumen `georoc_extended_evidence_summary.json` y una lista de hasta 25 referencias prioritarias `method_review_shortlist.csv` seleccionadas entre **30 referencias distintas** de Chile.
- **Cero muestras autorizadas para métricas de exactitud M2**: falta comprobar método de análisis de Li por muestra, independencia de Mamani09 y congruencia entre medición de roca y parche Sentinel-2.

Procedencia: [GEOCHEMICAL_EVIDENCE_SOURCES.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOCHEMICAL_EVIDENCE_SOURCES.md). Las rutas del registro son históricas.
