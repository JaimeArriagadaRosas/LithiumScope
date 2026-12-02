# Model 1 — arquitectura

## 1. Responsabilidad y alcance

El paquete `src/lithiumscope/model_1/` posee el ciclo de preparación, entrenamiento, evaluación, refinamiento e inferencia de la regresión geoquímica. Recibe datos tabulares compatibles y produce estimaciones de concentración de Li en ppm, artefactos entrenados y evidencias de su desempeño.

Se separan las transformaciones deterministas de los procedimientos aprendidos. La preparación puede producir una matriz común para los estimadores, pero la imputación, selección, escalado y optimización que dependan de la población de ajuste se estiman exclusivamente dentro de TRAIN. La unidad de evaluación y la identidad de filas se conservan a lo largo del flujo.

El módulo no adquiere directamente datos por HTTP, no administra el registro activo y no renderiza el informe integrado. Utiliza los propietarios correspondientes.

## 2. Organización interna

```text
model_1/
├── pipeline.py
├── schema.py
├── preparation/
├── eda/
├── validation/
├── training/
│   ├── algorithms/
│   ├── execution/
│   ├── optimization/
│   └── preprocessing/
├── evaluation/
├── diagnostics/
├── methodology/
├── fine_tuning/
│   ├── academic/
│   ├── configuration/
│   ├── diagnostics/
│   ├── execution/
│   ├── extrapolation/
│   ├── outcomes/
│   └── reference_inputs/
└── prediction/
```

| Subpaquete | Responsabilidad |
|---|---|
| preparation | Aplicar contratos deterministas de población, química y características. |
| eda | Describir población, calidad, cobertura y distribución. |
| validation | Verificar identidad, coordenadas, grupos y protocolo previo al ajuste. |
| training | Fábricas, estimadores, transformadores aprendidos, búsqueda y competencia. |
| evaluation | Métricas, baselines, selección y evidencia OOF. |
| diagnostics | Diagnosticar riesgos de datos, error, dominio y estabilidad. |
| methodology | Contratos y comparaciones metodológicas específicas. |
| fine_tuning | Referencias y ajuste acotado, evidencia y comparación de variantes. |
| prediction | Aplicar el artefacto activo a entradas compatibles. |

## 3. Orquestación y preparación

`pipeline.run_training` comprueba el entorno y resuelve la fuente local configurada, o recibe una entrada explícita. Delega en `training.competition.run_model_1_competition`. La adquisición y ensamblado de fuentes se coordinan fuera del cálculo de competencia. Una fuente de investigación no es automáticamente admisible en el flujo operativo.

```mermaid
flowchart TD
    A[Fuente local verificada] --> B[Lectura y preparación]
    B --> C[Auditoría de población]
    C --> D[Esquema X y target y grupos]
    D --> E[Preflight y particiones]
    D --> F[EDA descriptivo]
    F --> G[Evidencia EDA verificable]
    E --> H[Baseline y competencia]
    H --> I[Ranking y guardas]
    I --> J{Candidato elegible}
    J -->|Sí| K[Fit definitivo y bundle]
    J -->|No| L[Conservar resultados y bloqueo]
    K --> M[Registro de candidato]
```

### 3.1. Contrato de preparación

`preparation/training_data.py` devuelve PreparedModel1Data con frame original, frame preparado, target, FeatureSchema, X, y, auditoría, grupos y evidencia de coordenadas. Según el protocolo incorpora particiones, estrategia de validación y límites de dominio.

| Etapa de auditoría | Implementación y efecto |
|---|---|
| 01_load_data | Lectura tabular estricta; conserva copia del original y SHA-256. |
| 02_detection_limits | detection_limits.py interpreta valores censurados y registra evidencia. |
| 03_missing_values | Normaliza faltantes sin convertirlos en mediciones. |
| 04_canonical_coordinates | Concilia aliases de coordenadas y registra validez/ambigüedad. |
| 05_target_validity | target_filtering.py identifica target, valores válidos y política de ceros. |
| 05b_target_domain | Recorte explícito de población cuando se habilita el protocolo reducido. |
| 06_quality_control | quality_control.py aplica balance/calidad según política declarada. |
| 06b_confirmed_duplicates | Retira duplicados confirmados en el protocolo reducido, con causas. |
| 07_category_cleaning | Normalización de categorías y taxonomía; reglas comunes por algoritmo. |
| 08_feature_engineering | Agrega derivados geoquímicos permitidos. |
| 09_validation_inputs | Construye esquema y verifica alineación de X, y y grupos. |

No todos los caminos utilizan las etapas opcionales 05b y 06b. El protocolo efectivo se registra; no se deben confundir filtros de validez general con la delimitación de dominio de una campaña académica.

### 3.2. Propietarios de transformación

| Archivo | Responsabilidad y límite |
|---|---|
| detection_limits.py | Limpieza de censura analítica; no interpretar texto categórico como concentración. |
| missing_values.py | Diagnosticar edad y normalizar predictores numéricos. |
| target_filtering.py | Validar objetivo, recortar dominio explícito y detectar duplicados confirmados. |
| quality_control.py | Aplicar límites de calidad sobre la columna reconocida. |
| category_cleaning.py / rock_taxonomy.py | Homogeneizar nombres y categorías sin perder procedencia. |
| source_reconciliation.py | Contratos de conciliación asociados al modelo. |
| feature_engineering.py | Construir derivados deterministas. |
| policy.py | Resolver políticas de preparación y sus versiones. |
| research_guard.py | Bloquear fuentes no autorizadas para entrenamiento. |
| prediction_data.py | Aplicar a inferencia el contrato de esquema guardado, sin usar el objetivo. |

La cobertura descriptiva de edad no puede seleccionar por sí sola el esquema observando TEST. Si el contrato exige edad y no existe, se bloquea la preparación. Una política de balance analítico revisado exige su snapshot específico con identidad de fuentes. Se comprueba que el hash del dataset no cambió durante la preparación.

## 4. EDA

`eda/pipeline.py` utiliza los procedimientos canónicos de preparación. No ajusta estimadores ni define hiperparámetros.

| Archivo | Función |
|---|---|
| statistics.py | Estadísticas descriptivas de población y características. |
| quality_review.py | Revisión de calidad, censura, exclusiones y faltantes. |
| representativeness.py | Cobertura de fuentes, química, grupos y representatividad. |
| spatial_review.py | Evidencia descriptiva de coordenadas y particiones. |
| visualization.py | Solicitud de representaciones gráficas de la evidencia. |
| artifacts.py | Exportación de tablas y evidencia particular M1. |

La auditoría conserva las etapas y causas de exclusión. Se distinguen frame original y preparado para no interpretar una pérdida de registros como ausencia en la fuente. Core proporciona estadísticas reutilizables y firma de EDA; Results verifica y conserva manifiestos, caché y tablas lógicas.

La identidad de EDA incluye fuente, preparación, configuración y código. Un hit de caché significa reutilización de evidencia descriptiva, no reutilización de transformadores aprendidos ni exención de preflight. Las alertas sobre correlación, faltantes o grupos no demuestran sobreajuste.

## 5. Validación previa

| Componente | Mecanismo |
|---|---|
| validation/training_preflight.py | Contrato de preflight de competencia. |
| validation/spatial.py | Construcción de grupos espaciales y diagnóstico de coordenadas. |
| validation/identity_grouping.py | Agrupación de identidades reportadas cuando aplica. |
| validation/coordinate_preflight.py | Revisión explícita de coordenadas utilizables. |
| validation/conflict_review.py | Evidencia de conflictos de observaciones. |
| validation/observation_audit.py | Auditoría de identidad y réplicas. |
| validation/preflight_evidence.py | Publicación del diagnóstico previo al fit. |
| validation/reference_checkpoint.py | Vinculación con referencia archivada. |
| schema.py | Validación de predictores sin objetivo y perfil de aplicabilidad. |

El contrato distingue el protocolo espacial y el académico aleatorio. Cuando se usa validación agrupada, no se permite que el mismo grupo cruce TRAIN/TEST. La coincidencia de índices y orden es necesaria para vincular predicciones OOF. Un protocolo aleatorio configurado no debe presentarse como una validación espacial.

## 6. Competencia ordinaria

### 6.1. Separación de estimadores

`training/algorithms/` conserva implementaciones independientes de Random Forest, XGBoost, SVM-RBF, TabNet, HistGradientBoosting y CatBoost. La fábrica traduce el identificador de familia a su implementación y opciones de dispositivo. Las políticas de preparación comunes no se duplican por familia.

`training/preprocessing/` contiene el esquema tabular y transformaciones asociadas al ajuste. `training/optimization/` administra la búsqueda específica. `training/execution/` coordina la evaluación de candidatos, protocolos y finalización. `competition.py` conserva el punto de entrada de la competencia.

### 6.2. Protocolo de ajuste

1. Comprobar que la fuente está autorizada; cargar configuración y semillas.
2. Identificar familias y variantes del objetivo según política, y construir firma de ejecución.
3. Preparar población común y contrato de validación; ejecutar preflight.
4. Calcular referencias baseline y evaluar candidatos sobre los mismos casos de comparación.
5. Para cada fold exterior, ajustar preprocesamiento y optimización sobre TRAIN interno.
6. Reentrenar con los parámetros elegidos del fold y predecir TEST exterior.
7. Publicar OOF, métricas por fold, ranking y controles de evidencia.
8. Finalizar únicamente el candidato que corresponda al contrato de selección.

Las variantes de transformación del objetivo se evalúan en la unidad original después de invertir la transformación. El ranking no mezcla errores en escala logarítmica con ppm. Los tratamientos de población TRAIN se aplican dentro del ámbito permitido; no se recorta TEST para favorecer una familia.

```mermaid
flowchart TD
    A[Partición exterior] --> B[TRAIN exterior]
    A --> C[TEST exterior reservado]
    B --> D[CV interior]
    D --> E[Fit de transformaciones y búsqueda]
    E --> F[Parámetros elegidos]
    F --> G[Fit sobre TRAIN exterior]
    G --> H[Predicción TEST]
    C --> H
    H --> I[OOF y métricas]
```

La interfaz de entrenamiento no selecciona por la métrica de una sola partición. El presupuesto de búsqueda, las guardas y los criterios de desempate se leen de la configuración efectiva. Las evidencias parciales se conservan, pero no se consideran una competencia completa.

### 6.3. Evaluación

| Módulo | Función |
|---|---|
| evaluation/baseline.py | Controles de referencia, separados de la selección de estimadores competitivos. |
| evaluation/artifacts.py | Evidencia de dataset y evaluación. |
| evaluation/oof_evidence.py | Predicciones exteriores y sus identidades. |
| evaluation/selection.py | Selección según protocolo y configuración. |
| evaluation/development_gate.py | Guardas de desarrollo. |
| evaluation/reference_gate.py | Comparación con referencias verificadas. |
| evaluation/importance.py | Evidencia de relevancia de variables. |
| evaluation/plots.py | Figuras de evaluación a partir de evidencia. |

La comparación académica y espacial mide alcances distintos. Una mejora de RMSE medio no implica una mejora en toda la población ni certificación externa. La publicación de un candidato no sustituye el registro activo.

## 7. Fine-tuning

El refinamiento tiene un espacio propio porque requiere identidad de referencia, presupuesto y evidencia adicionales. No posee copias de estimadores, preprocesamiento o persistencia. La arquitectura conserva las campañas históricas de desarrollo y distingue el camino vigente de la consola.

### 7.1. Entrada vigente

La opción 2 → 2 → 1 llama a `fine_tuning/pipeline.run_candidate_refinement`. Verifica el entorno, resuelve la fuente local y ejecuta `run_model_1_competition` con reference_phase y candidate_refinement habilitados. El contrato de referencia selecciona la variante de refinamiento configurada. En el camino de dominio académico, la variante es xgboost__academic_domain.

```text
Selección M1 -> require_full_training_environment
    -> local_training_source("model_1")
    -> load_candidate_refinement / verificación de referencia
    -> competencia canónica con política de refinamiento
    -> evidencia y candidato, sin activación automática
```

La referencia de una campaña anterior no debe fijarse por nombre de carpeta sin verificar hashes, población y asignación. Los parámetros del ajuste definitivo de cohorte completa no son centros válidos para una búsqueda interior que pretenda evaluar un fold exterior previamente reservado.

### 7.2. Contratos y referencias

| Archivo | Mecanismo |
|---|---|
| configuration/contracts.py | Política y contrato de refinamiento espacial. |
| configuration/policy.py | Validación de YAML, presupuesto, pesos, búsqueda y variante candidata. |
| reference_inputs/reference.py | Lectura verificada de referencia y alineación OOF. |
| reference_inputs/preflight.py | Firma de código, entorno y entradas; plan no ajustado. |
| reference_inputs/parameter_recovery.py | Recuperación de centros TRAIN por fold y contratos candidato/cola/RMSE. |
| storage_layout.py | Resolución y seguridad de rutas de evidencia. |

Los datos, código y entorno se verifican antes de publicar o reutilizar una campaña. El preflight registra hashes y se identifica por su contenido; no es un ajuste de estimadores. Si existen campañas con una identidad distinta, se conserva su evidencia y se bloquea una reanudación ambigua.

### 7.3. Motor de búsqueda espacial

| Archivo | Responsabilidad |
|---|---|
| execution/spatial_protocol.py | Entregar vistas TRAIN de cada fold exterior, sin TEST al optimizador. |
| execution/search_space.py | Delimitar rangos focalizados sobre centros y política declarada. |
| execution/objective.py | Combinar componentes de error interior normalizados. |
| execution/optimization.py | Estudios Optuna acotados, almacenamiento y reanudación. |
| execution/outer_evaluation.py | Evaluar familia sobre las asignaciones exteriores verificadas. |
| execution/execution_support.py | Recursos, etapas y progreso de la campaña. |

El diseño espacial conserva el estudio previo de RF/HGB/CatBoost y la hipótesis química directa en su ámbito de desarrollo. La función objetivo espacial registra RMSE, error de cola y MAE de acuerdo con pesos de la política; las búsquedas académicas tienen sus propios objetivos y presupuesto. No trasladar automáticamente parámetros o ponderaciones de un protocolo al otro.

Optuna almacena estudios independientes por familia/fold. El lock evita escritores incompatibles; los trials abandonados requieren reconciliación explícita. El presupuesto se contabiliza por estado y no se reinicia arbitrariamente al reanudar. La repetición de un estudio TPE no garantiza idéntica secuencia de propuestas después de una interrupción; se conserva la evidencia efectiva.

### 7.4. Protocolo académico y dominio

| Archivo | Responsabilidad |
|---|---|
| academic/protocol.py | Reconstrucción de población académica y particiones aleatorias. |
| academic/search.py | Búsquedas interiores independientes del protocolo espacial. |
| academic/evaluation.py | Evaluación exterior académica y checkpoints. |
| academic/evidence.py | Comparaciones y referencias académicas separadas. |
| academic/pipeline.py | Orquestación explícita de la campaña académica histórica. |
| academic/rmse_refinement.py | Estudio RMSE acotado sobre control refinado. |
| academic/domain_refinement.py | Población de dominio fijo y folds heredados/restringidos. |
| academic/domain_comparison.py | Comparación sobre observaciones comunes y diagnóstico previo al fit. |

La restricción académica de 6–43 ppm de la política candidata es una decisión de dominio fijada, no una optimización de cortes por error TEST. Los índices de la población restringida se vinculan a las asignaciones heredadas. Se comprueba cobertura y alineación para que la comparación no cambie las observaciones de forma inadvertida.

Los estudios de dominio, cola y RMSE se identifican por sus propios contratos. No declarar una campaña anterior como ruta obligatoria del entrenamiento normal solo porque su código sigue disponible.

### 7.5. Diagnóstico, extrapolación y resultados

`diagnostics/` reúne auditoría de fase, debilidades de folds, residuos, desplazamiento de variables y diagnóstico de control OOF. Estos análisis no ajustan una política usando errores individuales TEST.

`extrapolation/estimator.py` y `protocol.py` preservan la hipótesis de regresión química regularizada directa y su evaluación espacial; no corrigen a posteriori salidas de árboles con datos de TEST.

`outcomes/comparison.py` verifica métricas pareadas y guardas; `robustness.py` comprueba repetibilidad y sensibilidad; `decision.py` nomina bajo condiciones; `evidence.py` publica reportes; `finalization.py` consolida evidencia de desarrollo sin activar modelos. En el flujo de candidato vigente, el ajuste final y persistencia pertenecen a la competencia canónica.

### 7.6. Recuperación

Una ejecución compatible puede continuar desde checkpoints verificables. Un resultado completo se reutiliza bajo identidad; un resultado parcial debe conservar los registros de intento. No crear nuevos presupuestos o sobrescribir evidencia sellada para ocultar un error. No volver a adquirir datos como efecto implícito del refinamiento.

## 8. Diagnósticos y metodología

| Familia | Responsabilidad |
|---|---|
| domain, group_intervals, high_lithium | Aplicabilidad, incertidumbre por grupos y errores de cola. |
| learning_curves, robustness, dual_release_metrics | Generalización, sensibilidad y métricas de referencia. |
| source_overlap, mamani_reconciliation | Solapamientos y conciliación de fuentes. |
| analytical_policy_review, primary_qc, csv_policy_review | Revisión de reglas analíticas y entrada. |
| grouping_policy_review, lithology_review, preparation_policy_review, data_lifecycle | Diagnóstico de políticas y trazabilidad de población. |
| methodology/dataset_comparison, feature_comparison, comparison_inputs, comparison_diagnostics | Comparación de datasets, características y protocolos. |
| methodology/feot_expansion, qc_protocols, reference_benchmarks | Contratos de expansión química, calidad y referencias académicas. |

La experimentación que requiere una campaña separada se aloja en Experiments. Los diagnósticos específicos de M1 permanecen aquí cuando son parte del contrato de análisis del modelo.

## 9. Inferencia

`prediction/predictor.py` recibe un frame o archivo y el bundle explícito o activo. Recupera FeatureSchema, prepara el frame según algoritmo y esquema, ejecuta predict y comprueba una salida por fila. La concentración observada, si existe, no entra al estimador.

| Salida | Contrato |
|---|---|
| Li_icpms_predicted | Concentración estimada en ppm. |
| Li_icpms_interval_low_q90 / high_q90 | Intervalo empírico cuando el bundle contiene q90 de residuos válido. |
| out_of_training_range_fraction | Fracción de predictores fuera de perfil marginal completo. |
| applicability_warning | OK, OUT_OF_DOMAIN, INSUFFICIENT_PROFILE u otras insuficiencias/fallos físicos según evidencia. |
| coordinate_status y advertencias multivariadas | Cuando la configuración y artefacto lo requieren. |
| Diagnóstico | Algoritmo, columnas esperadas/faltantes/derivadas, política, identidad y procedencia. |

La ausencia de perfil no equivale a OK. Una predicción no finita o negativa se identifica como inválida; una fila sin valores numéricos suficientes o coordenadas requeridas conserva advertencias. El intervalo empírico no es garantía de cobertura externa.

## 10. Evidencia y límites

Los artefactos de ejecución incluyen manifest de datos, configuración efectiva, esquemas, métricas, OOF, checkpoints, tablas y figuras. Results organiza sus rutas por modelo y run; Persistence conserva el bundle y su contrato de ajuste. La selección de un candidato no cambia automáticamente el modelo activo.

| Criterios de arquitectura | Contrato |
|---|---|
| ARQ-007 a ARQ-011 | Separación de preparación y EDA, reutilización de transformaciones. |
| ARQ-012 a ARQ-018 | Validación, entrenamiento, evaluación, diagnóstico, inferencia y orquestación. |
| ARQ-019 a ARQ-021 | Evidencias por modelo, recursos compartidos y trazabilidad de diagnósticos. |
| ARQ-074 a ARQ-076 | Algoritmos independientes y contratos compartidos adecuados a regresión. |
| M1-01 a M1-27 | Diagnósticos originales de datos, modelamiento, validación e inferencia; asociación de tests en catálogo. |

La comprobación documental no asigna estado de cierre a estos criterios. La evaluación independiente utiliza el workflow explícito de holdout y no sustituye sus fases por una comparación retrospectiva.
