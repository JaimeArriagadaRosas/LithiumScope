# Experiments

## 1. Responsabilidad y alcance

Experiments constituye el laboratorio de investigación y comparación metodológica. Coordina estudios de datos, tratamientos, expansión, representación, generalización, validación y decisión integrada. Los experimentos reutilizan los contratos operativos, pero conservan sus entradas, políticas, resultados y autorizaciones separadas.

No todo estudio conservado es parte del flujo habitual de entrenamiento. Un experimento puede producir evidencia negativa o incompleta que deba preservarse sin convertir su variante en la política canónica. Los resultados se guardan en su ámbito de modelo y estudio, no dentro de docs ni junto al código.

## 2. Organización interna

```text
experiments/
├── data_lab/
│   ├── closure/
│   ├── evaluation/
│   ├── preparation/
│   ├── screening/
│   └── source_studies/
│       └── georoc/
├── generalization/
│   └── targeted_m2/
├── integrated/
│   └── comparison/
├── model_1/
│   ├── data_expansion/
│   ├── evaluation/
│   ├── protocols/
│   ├── studies/
│   ├── training_methods/
│   └── treatments/
├── model_2/
│   ├── calibration/
│   ├── evaluation/
│   ├── external_validation/
│   ├── representation/
│   ├── spatial/
│   ├── studies/
│   └── temporal/
├── reporting/
├── scenarios/
├── shared/
└── validation/
```

El árbol muestra las áreas operativas principales. Pueden existir espacios históricos de resultados fuera de estos subpaquetes; no son puntos de entrada equivalentes. Los mecanismos reutilizables de adquisición están en Tools, los adaptadores en Datasets y la estadística común en Core.

## 3. Laboratorio de datos

### 3.1. Separación de las fases

`data_lab/workflow.py` coordina el análisis canónico y los estudios registrados por modelo. El EDA descriptivo se ejecuta en el propietario M1 o M2; el laboratorio decide si existe evidencia reutilizable, agrega el diagnóstico de candidatos y presenta el estado.

```mermaid
flowchart TD
    A[Modelo y fuente] --> B[Identidad de entrada y configuración]
    B --> C{EDA compatible}
    C -->|No| D[EDA canónico del modelo]
    C -->|Sí| E[Reutilizar evidencia]
    D --> F[Verificar e indexar]
    F --> E
    A --> G[Estudios de fuente registrados]
    E --> H[Diagnóstico descriptivo]
    G --> H
    H --> I[Preparación explícita]
    I --> J[Tratamientos TRAIN y preflight]
    J --> K[Evaluación de tratamientos autorizada]
    K --> L[Decisiones y evidencia de cierre]
```

El EDA no ejecuta fits ni prepara automáticamente planes de tratamientos. Una fuente canónica ausente se identifica como missing; una fuente inválida o bloqueada como blocked. Se conserva el diagnóstico y pueden examinarse los estudios de candidatos sin fingir que existe el dataset operativo.

### 3.2. Identidad y reutilización

El coordinador calcula la clave a partir de grupo, fuente, configuración efectiva, contrato de preparación y código. M1 exige una fuente autorizada; M2 utiliza su identidad científica de representación. Core construye la firma y Results verifica la integridad del EDA antes de devolver una ruta.

Antes de indexar una evidencia nueva se recalcula la clave. Si los inputs cambiaron durante la ejecución, no se publica como compatible. Un snapshot preparado con una referencia histórica de EDA no demuestra por sí solo que el EDA siga siendo vigente.

La preparación requiere evidencia descriptiva compatible según el camino aplicable. La preparación dirigida M2 se delega a su runner particular; el runner M1 del laboratorio conserva sus disposiciones y recuperación de evidencia.

### 3.3. Subcomponentes

| Área | Componentes y responsabilidad |
|---|---|
| screening | Inventario de candidatos, auditoría transversal y criterios de solapamiento. |
| preparation | runner, variantes, disposiciones, preparación por fold, recuperación y conciliación histórica, recopilación de evidencia. |
| evaluation | runner, métricas, checkpoints, reutilización y publicación de evaluación de tratamientos. |
| closure | runner, experimentos, decisiones, bibliografía y archivo de evidencia del cierre de datos. |
| source_studies | Estudios por origen, perfiles descriptivos, catálogo e inventario de fuentes. |

El cierre conserva decisiones de aceptación y exclusión de fuentes y tratamientos. No elimina automáticamente las fuentes descartadas ni convierte la evidencia de un candidato en datos productivos.

## 4. Registro de estudios por fuente

`source_studies/registry.py` declara SourceStudy con clave, modelos aplicables, módulo, entrypoint y autorización de EDA automático. Esta separación permite descubrir estudios sin importarlos todos ni disparar adquisiciones por defecto.

| Clave registrada | Modelo | Función |
|---|---|---|
| georoc_candidate_eda | M1 | Perfil de candidato GEOROC. |
| m1_source_eda | M1 | EDA secuencial de fuentes; ejecución automática registrada. |
| georoc_external_evidence | M2 | Evaluación externa de GEOROC bajo entradas explícitas. |
| m2_source_eda | M2 | EDA de fuentes delegado al propietario M2; ejecución automática registrada. |
| chen | M1 | Perfil y revisión de fuente Chen. |
| meixner | M1 | Interpretación de tablas del workbook. |
| whole_rock | M1 | Lectura e interpretación de tablas de roca total. |
| directed_intake | M1 | Cribado dirigido de nuevas fuentes. |
| unab | M1/M2 | Auditoría de procedencia y evidencia. |

Los estudios que no tienen automatic_eda no se invocan indiscriminadamente. El catálogo distingue disponibilidad de código, disponibilidad de datos y elegibilidad científica.

### 4.1. GEOROC

El subpaquete georoc separa perfil de candidato, workflow de evidencia externa, procedencia, evaluación de cobertura y diagnósticos. Las operaciones de red reutilizan Tools; la lectura y armonización pertenecen a Datasets. La coincidencia bibliográfica se interpreta como indicador de posible exposición, no prueba de identidad de muestra.

La auditoría bibliográfica utiliza el conjunto de DOI registrados en código; no depende de leer documentos Markdown. Las entradas espectrales o geoquímicas de investigación no se convierten en nuevas observaciones operativas sin admisión explícita.

### 4.2. Fuentes tabulares y espectrales

Chen, Meixner y whole_rock poseen parsers/perfiles específicos de sus tablas. directed_profiles y directed_intake organizan revisiones de fuentes potenciales; local_sources y source_catalog mantienen contexto de disponibilidad. Los adaptadores generales de bibliotecas espectrales permanecen en Datasets; su existencia no implica que se haya ejecutado un estudio científico completo.

## 5. Estudios M1

### 5.1. Expansión y procedencia

| Área | Responsabilidad |
|---|---|
| data_expansion/cohorts.py | Comparar poblaciones y soporte. |
| data_expansion/identity.py, provenance.py, inputs.py | Identidad de fuentes, casos y archivos. |
| data_expansion/chen_overlap.py, meixner_audit.py, whole_rock_audit.py | Evaluar solapamiento, calidad y utilidad de fuentes. |
| data_expansion/feature_audit.py, sensitivity_data.py | Cobertura de características y sensibilidad. |
| data_expansion/raw_recovery.py, linked_recovery.py, transfer_preflight.py | Recuperación verificable y requisitos de transferencia. |

Las campañas de expansión deben distinguir observaciones nuevas de réplicas o reformulaciones de fuentes ya expuestas. No se modifica la población de entrenamiento normal durante una auditoría.

### 5.2. Protocolos, tratamientos y métodos

`protocols/cohorts.py` define poblaciones comparables; `partitions.py` conserva asignaciones; `evidence.py` vincula resultados a su protocolo. Las campañas académicas análogas se distinguen de las espaciales y no se reusan como confirmación independiente.

| Área | Responsabilidad |
|---|---|
| treatments/academic.py, regimes.py, policies.py | Regímenes y políticas declaradas de población y ajuste. |
| treatments/balancing.py, transfer_weights.py | Balance y ponderación bajo contratos TRAIN. |
| treatments/augmentation.py | Hipótesis de aumento; no datos medidos nuevos. |
| treatments/features.py, blend_policy.py | Variantes de características y combinación. |
| training_methods/fitting.py, losses.py, boosting.py | Procedimientos de ajuste y objetivos experimentales. |
| training_methods/calibration.py, stacking.py | Métodos de combinación/calibración bajo particiones. |
| training_methods/academic_analog.py, spatial_support.py | Protocolos de referencia y soporte espacial. |

Los tratamientos se evalúan dentro de la partición permitida. Las alternativas descartadas conservan utilidad como evidencia de decisión, pero no se ejecutan por defecto en la competencia.

### 5.3. Orquestación y evaluación

`studies/` agrupa campañas de augmentation, balanced, expansion, integration, refinement y estudios paired/targeted. Cada runner declara entradas, presupuesto y salida. `evaluation/` conserva diagnósticos de dataset, comparación congelada, contrato de inferencia, métricas focalizadas e incertidumbre.

La comparación de estudios requiere casos e identidades compatibles. El entrenamiento de una hipótesis no puede publicar el candidato activo por sí solo.

## 6. Estudios M2

### 6.1. Representación y calidad

| Área | Responsabilidad |
|---|---|
| representation/augmentation.py | Hipótesis de variaciones de representación. |
| representation/patch_missingness.py, physical.py | Faltantes de parches y propiedades físicas de la entrada. |
| representation/radiometric_comparison.py | Comparación de representaciones radiométricas. |
| representation/site_patch.py, site_patch_inputs.py, site_patch_features.py, site_patch_report.py | Unidad sitio/parche, preparación, descriptores y evidencia. |
| representation/texture.py | Descriptores y análisis de textura experimental. |

El código de estudio conserva una frontera respecto de los extractores operativos. No sustituye parches del manifest histórico ni altera etiquetas a partir de sus predicciones.

### 6.2. Evaluación y calibración

`calibration/` contiene pruebas de ablación y decisión, particiones, evaluación anidada y umbrales. `evaluation/` concentra estrés de descriptores, curvas, recuperación OOF, auditoría de fase, comparación reconstruida y sensibilidad.

Se evalúan cambios de discriminación, calibración y utilidad bajo un protocolo comparable. La recuperación de evidencia OOF debe demostrar identidad; no se reconstruye una validación exterior perturbando inferencias de un modelo final.

### 6.3. Espacio, tiempo y validación externa

| Área | Responsabilidad |
|---|---|
| spatial/batch.py, control.py, generalization.py, leakage_control.py, sensitivity.py | Controles de separación, sensibilidad y generalización espacial. |
| temporal/acquisition.py, comparison.py | Contratos de comparación temporal y escenas. |
| temporal/multiscene.py, multiscene_run.py | Estudios de múltiples escenas. |
| temporal/seasonal.py, seasonal_run.py | Hipótesis estacionales. |
| external_validation/coordinate_coverage.py, label_candidates.py | Cobertura y posibles etiquetas externas. |
| external_validation/physical_label_audit.py, physical_label_contract.py, physical_label_georoc_links.py | Validez física y procedencia de etiquetas. |
| external_validation/imagery/ | Inventarios STAC/SCL, parches y auditorías de calidad satelital. |

Los estudios externos necesitan procedencia y elegibilidad verificables. Obtener una imagen para una coordenada no confirma una etiqueta; una etiqueta geoquímica provisional tampoco confirma independencia. La adquisición de nuevas escenas es una operación explícita y no una consecuencia de la mera consulta de evidencia.

### 6.4. Campañas

`model_2/studies/` contiene entrenamiento agrupado, estudios pareados, refinamiento y cierre de comparaciones. Sus contratos registran protocolo, evidencia y decisión. Los runners históricos de red-edge conservados en scripts no se confunden con el pipeline M2 actual.

## 7. Generalización y experimentación transversal

`generalization/` reúne preparación versionada, preflight de tratamientos, firmas, comparaciones y análisis compartidos; `targeted_m2/` concentra datos, probes, estadísticas, runner y decisiones del estudio focalizado. El trabajo sobre tratamientos mantiene preparados y resultados separados por identidad.

`integrated/comparison/` compara resultados M1 y M2 a posteriori y publica evidencia conjunta. No crea una cadena que use la predicción de M1 como feature de M2. `scenarios/` aloja simulaciones, `shared/` mecanismos comunes, `validation/` guardas de evidencia y `reporting/` presentación de estudios.

## 8. Evidencia, autorización y reanudación

| Elemento | Contrato |
|---|---|
| Entradas | Fuente, manifest, representación y política identificados. |
| Presupuesto | Número de ajustes y ámbito autorizado. |
| Particiones | Asignaciones conservadas, sin exposición TEST durante búsqueda. |
| Checkpoints | Compatibilidad por hash y contrato, no por fecha. |
| Resultados | Tablas, manifiestos, decisiones y limitaciones por estudio. |
| Estado | Completo, parcial, bloqueado o cancelado según evidencia real. |

Los escenarios completos se reutilizan solo si su identidad y artefactos son verificables. La generación de un escenario nuevo requiere una invocación explícita. Las simulaciones científicas no forman parte por defecto de la suite de software. Los informes generados se almacenan en results, no en docs.

## 9. Verificación y fronteras

ARQ-059 a ARQ-065 establecen aislamiento del laboratorio, redistribución de adquisición/adaptación y reutilización de reportes. ARQ-021/041 relacionan los procedimientos experimentales con los diagnósticos de ambos modelos. Los tests de experimentación, preparación, tratamiento, evaluación y reanudación deben demostrar que una hipótesis no altera los modelos activos ni las cohortes congeladas.

El laboratorio no sustituye la evaluación prospectiva independiente. La incorporación de un resultado experimental al flujo operativo requiere decisión explícita y un contrato versionado.
