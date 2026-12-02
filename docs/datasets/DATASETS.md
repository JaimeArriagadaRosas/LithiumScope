# Datasets — catálogo científico y trazabilidad

## 1. Alcance y consulta

Este catálogo reúne las fuentes investigadas, utilizadas, exploradas, descartadas o diferidas y los conjuntos derivados del proyecto. Cada ficha describe identidad, composición, variables y unidades, EDA disponible, tratamientos, experimentos, contribución, limitaciones y decisión. No es un plan de adquisición ni autoriza reabrir fuentes cerradas.

Se reconstruyó desde la revisión histórica 706f7a3f, archivos locales y evidencia persistida. Los perfiles descriptivos calculados en esta actualización se identifican como tales. Una cifra de un registro histórico no es una nueva medición; una entrada de catálogo no es una etiqueta admitida. Los documentos conservan referencias primarias y procedencia por revisión, incluidos resultados negativos. Las rutas históricas se distinguen de las actuales. La teoría general permanece en docs/theory; la arquitectura y los procedimientos de ejecución permanecen en sus capítulos respectivos.

## 2. Fuentes y conjuntos derivados

| Documento | M1 | M2 / otros usos | Decisión y alcance |
|---|---|---|---|
| [MAMANI09](MAMANI09.md) | Utilizado | Fuente histórica de etiquetas | Mirror identificado; equivalencia oficial no certificada |
| [GEOROC_ANDEAN_ARC](GEOROC_ANDEAN_ARC.md) | Utilizado; ampliaciones adicionales evaluadas | 53 nuevas observaciones provisionales | No certifica independencia |
| [GEOROC_FELSIC_ROCKS](GEOROC_FELSIC_ROCKS.md) | Transferencia estudiada, no admitida | Cribado de procedencia, sin nuevos sitios admitidos | Conservar evidencia negativa |
| [GEOROC_20576](GEOROC_20576.md) | Sin nueva admisión | Validación externa descartada | Una clase, evidencia física insuficiente |
| [SENTINEL_2_L2A](SENTINEL_2_L2A.md) | No predictor M1 | Fuente espectral utilizada | Escenas dinámicas y QA |
| [CASTRO_2021](CASTRO_2021.md) | Demostración | Demostración | Conjunto conocido, no holdout |
| [M1_COMBINED](M1_COMBINED.md) | Derivado utilizado | Consultado como fuente potencial de sitios | Diferenciar poblaciones y dominios |
| [M2_SPECTRAL](M2_SPECTRAL.md) | No entrenamiento | Derivado utilizado | 759 filas, 755 elegibles TRAIN |
| [CHEN_2020](CHEN_2020.md) | Retiro formal | Cribado derivado | Mejora marginal, cola peor |
| [MEIXNER_2020](MEIXNER_2020.md) | Retiro formal | Cribado derivado | Solo SiO2 de 22 químicos canónicos |
| [FERNANDEZ_TURIEL_2020](FERNANDEZ_TURIEL_2020.md) | Retiro formal | Cribado derivado | Ninguna compatible en preflight |
| [MACUSANI_2025](MACUSANI_2025.md) | Cuarentena | Excluido por transferencia | Concentración y exposición |
| [MCDERMITT_2026](MCDERMITT_2026.md) | Adquirido, B08 cerrado | No admitido | Testigos y química elemental |
| [DUTT_2026](DUTT_2026.md) | Adquirido, B08 cerrado | No admitido | Bulk e in situ separados |
| [LEINSTER_2022](LEINSTER_2022.md) | Investigación cerrada | No admitido | Suplemento analítico no localizado |
| [SARCHI_PUNA_2023](SARCHI_PUNA_2023.md) | No admitido | Diferido | Materiales heterogéneos y transferencia |
| [GARD_WHOLE_ROCK_2019](GARD_WHOLE_ROCK_2019.md) | No admitido | Revisión local | Cruce descriptivo, no ingreso |
| [MCGEE_CARRAN_2025](MCGEE_CARRAN_2025.md) | No admitido | Diferido | Enlace Li-coordenadas no demostrado |
| [LA_NEGRA_2026](LA_NEGRA_2026.md) | No admitido | Excluido | Digestión parcial y una clase |
| [SERNAGEOMIN](SERNAGEOMIN.md) | Contexto | Contexto | Agua, costras y cartografía |
| [RONEMUS_2026](RONEMUS_2026.md) | Sin etiqueta Li | Descartado | Suplementos sin Li analítico |
| [UNAB_PLCJLQ](UNAB_PLCJLQ.md) | Sin etiqueta Li | Descartado | Tabla transpuesta sin Li |
| [MENDELEY_2TSKC6RCFM](MENDELEY_2TSKC6RCFM.md) | No evaluado | Bloqueado | HTTP 401 |
| [FREGENEDA_ALMENDRA](FREGENEDA_ALMENDRA.md) | No entrenamiento | Auxiliar | Biblioteca espectral registrada |
| [GREENPEG](GREENPEG.md) | No entrenamiento | Auxiliar | Biblioteca espectral registrada |
| [MACDONALD_1992](MACDONALD_1992.md) | Investigado, no incorporado | No admitido | Acceso directo bloqueado, exposición Chen |
| [ALVAREZ_AMADO_2022](ALVAREZ_AMADO_2022.md) | Investigado, no incorporado | No admitido | Original no adquirido |
| [DEL_BONO_2026](DEL_BONO_2026.md) | Investigado, no incorporado | No admitido | Tabla compatible no confirmada |

El registro de GEOROC por referencia es una investigación específica, no otra base independiente. Las poblaciones 706/783/759, los brazos de tratamiento y las versiones de una fuente se documentan dentro de su ficha; no constituyen fichas duplicadas ni se suman como observaciones independientes. EarthChem/PetDB se consultó como canal de búsqueda, sin export PetDB adicional acreditado; los datasets IEDA adquiridos tienen sus fichas. La compilación GFZ de Mamani y el índice bibliográfico GEOROC se describen con la fuente relacionada.

## 3. Criterios de evaluación recuperados

| Criterio | Evidencia que se examina | Resultado ante insuficiencia |
|---|---|---|
| Autoridad y procedencia | Publicación, proveedor, DOI, versión, cita por observación | No atribuir datos primarios sin confirmación |
| Integridad | Formato, ancho de filas, cabeceras, hash, inventario | Bloquear lectura/registrar faltante |
| Material | Roca total, minerales, sedimento, suelo, agua, sal | Separar matrices; no mezclar unidades |
| Analito y método | Li medido, ppm o mg/kg de roca, digestión, técnica, censura, fecha | No inferir Li ni certificar método desconocido |
| Química y unidad | Mayores, trazas, cobertura, Fe total, base analítica, LOI | Armonizar explícitamente; no inventar variables |
| Identidad | ID/IGSN, cita, localización, material, réplicas, química | Cuarentena de conflictos; no deduplicar por nombre solo |
| Espacio | Latitud/longitud, CRS, datum, profundidad, precisión y extensión | No interpretar coordenada nominal como GPS o superficie |
| Representatividad | Rango, cola, combinaciones químicas, fuentes, grupos y clases | Evaluar soporte y transferencia por separado |
| Imagen | Escena, geometría, bandas, radiometría, SCL, nodata y QA | Abstención o exclusión de TRAIN según contrato |
| Independencia | Corpus completo, publicaciones compartidas, proximidad, exposición previa, custodia | No declarar holdout independiente |
| Utilidad | Contrastes pareados, controles, RMSE/MAE/R² o AUC/AP/BA, cola y estabilidad | Conservar resultados negativos, no admitir automáticamente |
| Licencia | Original, distribución, condiciones y atribución | No redistribuir binarios sin verificar derechos |

Los criterios proceden de M1_FUENTES_Y_CIERRE, GEOCHEMICAL_EVIDENCE_SOURCES, DATA_ADEQUACY_VERIFICATION_2026, M2_EDA_INTEGRAL_20261201 y la auditoría de calidad/versionamiento histórica. Las políticas cuantitativas tienen ámbito, no son leyes universales.

### 3.1. Criterios cuantitativos por campaña

| Política | Alcance |
|---|---|
| QC 94–102 | Suma de óxidos reconocida según base analítica M1; no sumar FeOT y Fe2O3 |
| FeOT × 1,111348 | Fe2O3T equivalente, con procedencia y base preservadas |
| P2,5–P97,5 | Recorte académico previo a QC de la campaña ordinaria |
| 6–43 ppm | Dominio final M1, no requisito universal de fuente |
| 0,5° | Agrupación espacial de protocolos históricos; no distancia mínima |
| Coincidencias 100 m / 250 m / 5 km / 50 km / 100 km | Distintas revisiones de proximidad; no certifican identidad ni independencia |
| QA95 | Cobertura conjunta según contrato de imagen |
| 640 m / 32×32 / 20 m | Parche Sentinel-2 canónico |
| 8 nuevos por grupo / 10 por publicación; separación 1 km | Selección preventiva M2 de diciembre, una representación por cluster |
| 0,10 hasta 40 ppm / 0,25 sobre 40; masa ≤10% TRAIN por banda | C2 Chen, intervención experimental por fold |
| RMSE ≤5,361 ppm y R² ≥0,499 | Meta académica descriptiva de desarrollo, con guardas y población diferenciada |
| C2: menor RMSE, cola no peor, MAE ≤ control + 0,1 ppm | Guardas históricas de cierre de incorporación, no superadas |

No se presume que la aplicación de un filtro certifique aptitud: un dato válido puede no mejorar predicción; un candidato que mejora RMSE puede deteriorar la cola; un parche con QA95 puede no representar el material analizado.

## 4. Estados y niveles de evidencia

| Estado | Interpretación |
|---|---|
| Identificado / consultado | Referencia o registro localizado, no necesariamente original |
| Adquirido | Archivo disponible; integridad distinta de calidad |
| Perfilado | EDA descriptivo, no admisión ni fit |
| Elegible provisional | Supera criterios de un uso de desarrollo; no certifica campo |
| Utilizado | Participación demostrada en población o demostración |
| Auxiliar | Referencia o soporte, sin incorporación directa acreditada |
| Descartado | Decisión negativa de un uso explícito |
| Retirado formalmente | Registro JSON con motivos, hashes y cierre explícito de usos |
| Cuarentena | Identidad, exposición, calidad o dominio insuficientes |
| Diferido / cerrado sin admisión | Investigación incompleta o no continuada por decisión |
| Bloqueado | Acceso, formato, enlace u original insuficiente |

La clasificación es por uso. GEOROC puede ser utilizado para desarrollo y no ser admisible como validación independiente. El catálogo de retiro M1 registra tres descartes formales (Chen, Meixner, Fernández-Turiel), no todos los candidatos sin admisión. No se reabre B08 ni se convierte cada limitación histórica en pendiente operativo.

## 5. Linaje y resultados

```mermaid
flowchart TD
    A[Mamani09] --> C[M1 Combined]
    B[GEOROC Andean Arc] --> C
    C --> D[M1 dominio y tratamientos]
    A --> E[706 etiquetas M2 históricas]
    B --> F[53 etiquetas provisionales nuevas]
    G[Sentinel-2 L2A] --> H[Parches y QA]
    E --> I[M2 Spectral]
    F --> I
    H --> I
    J[Castro 2021] --> K[Demostración conocida]
    D --> K
    I --> K
```

M1: 4.787 filas antes de deduplicación, 4.765 combinado, 3.263 preparación ordinaria y 3.028 dominio final. La referencia espacial amplia de 3.420 corresponde a otro contrato. M2: 706 históricos y 53 nuevos, 759 total, 755 elegibles TRAIN y 81 grupos. Los 77 provisionales anteriores pertenecen al estudio de 783, no se suman otra vez. No se crean etiquetas a partir de predicciones.

Los casos de referencia externa no certificados se conservan como evidencia exploratoria. No hay un holdout independiente aprobado en los registros revisados. La fuente de evaluación de una etiqueta no es necesariamente fuente de entrenamiento; la procedencia de cada fila se mantiene.

## 6. Reconstrucción y conservación

Se conservan archivos originales, perfiles y disposiciones sin modificación. Los hashes de las fichas identifican bytes leídos; los hashes de manifiestos históricos se conservan como registros, no como recálculo actual de cada dependencia. Una ruta ausente se registra, no se sustituye por otro archivo.

| Evidencia | Ubicación de referencia actual |
|---|---|
| Datos geoquímicos originales | data/raw/model_1 |
| Fuentes dirigidas | data/raw/model_1/research/directed |
| Investigación M2 | data/raw/model_2/research |
| Parches | data/raw/model_2/sentinel2/patches |
| Combinado y manifest histórico | data/processed/model_1, data/processed/model_2 |
| EDA de fuentes | results/model_1/experiments/data_sources/profiles, results/model_2/experiments/data_sources/profiles |
| Retiros M1 | results/model_1/experiments/data_sources/catalog/retired |
| Preparación final M2 | results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea |
| Run final M1 | results/model_1/runs/training_20261201_130918_m0300_c8ab98f4 |
| Run final M2 | results/model_2/runs/training_20261201_222035_m0300_3a5b1f90 |
| Auditorías archivadas | results/packaging/historical |
| Fuentes registradas | src/lithiumscope/datasets/management/registry.py |

La identidad de versión combina hashes de fuente, política, transformación y evidencia. Una fila identificada por posición dentro de un archivo no establece equivalencia entre versiones. Las auditorías de candidatos preservan admitidos, cuarentena y excluidos, además de motivos por fila. El estado READY de un manifest es disponibilidad, no certificación científica. Las bibliotecas no se descargan automáticamente ni se reconstruye una reserva independiente ficticia. Mantener originales de terceros privados cuando su licencia no autorice redistribución.

## 7. Procedencia histórica

Los documentos siguientes recuperan los criterios y los resultados de las investigaciones; se citaron por revisión inmutable para no depender de rutas eliminadas en main. Los documentos individuales conservan el detalle de cada fuente y sus referencias científicas.

- [DATASETS_AND_FEATURES.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/data/DATASETS_AND_FEATURES.md)
- [datasets-quality-and-versioning.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/data/datasets-quality-and-versioning.md)
- [DATA_ADEQUACY_VERIFICATION_2026.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/data/DATA_ADEQUACY_VERIFICATION_2026.md)
- [M1_FUENTES_Y_CIERRE.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_FUENTES_Y_CIERRE.md)
- [M1_CIERRE_DATOS_RESULTADOS.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_CIERRE_DATOS_RESULTADOS.md)
- [M1_EXPANSION.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_EXPANSION.md)
- [M1_SELECCION_REDUCCION_DATOS_20261129.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_SELECCION_REDUCCION_DATOS_20261129.md)
- [M2_EDA_INTEGRAL_20261201.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
- [M2_CAMPANA_DATOS_EXTERNOS_20261112.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_CAMPANA_DATOS_EXTERNOS_20261112.md)
- [GEOCHEMICAL_EVIDENCE_SOURCES.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOCHEMICAL_EVIDENCE_SOURCES.md)
- [GEOCHEMICAL_EXTERNAL_VALIDATION_FINAL.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOCHEMICAL_EXTERNAL_VALIDATION_FINAL.md)
- [SERNAGEOMIN_SOURCE_REVIEW.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/lab/SERNAGEOMIN_SOURCE_REVIEW.md)
