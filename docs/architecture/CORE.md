# Core

## 1. Responsabilidad y alcance

Core concentra mecanismos e interfaces reutilizables por las distintas operaciones. Un cálculo pertenece aquí si es verdaderamente transversal y no requiere conocer la implementación interna de M1 o M2. No es un depósito de funciones sin propietario: la administración de recursos corresponde a Resources y la adaptación de fuentes a Datasets.

## 2. Organización interna

```text
core/
├── configuration/
├── execution/
├── logging/
├── presentation/
├── reproducibility/
├── scientific/
│   ├── data/
│   ├── evaluation/
│   ├── integration/
│   └── optimization/
├── exceptions.py
├── paths.py
└── states.py
```

| Área | Contrato |
|---|---|
| configuration | Resolver grupos lógicos y archivos físicos de configuración. |
| execution | Contexto de runs, checkpoints, seguimiento y reanudación. |
| logging | Sesiones y operaciones con contexto técnico. |
| presentation | Backend de visualización independiente de cálculo científico. |
| reproducibility | Identidad, hashes, semillas y firmas de compatibilidad. |
| scientific/data | Auditoría de preparación, soporte y estadísticas compartidas. |
| scientific/evaluation | Métricas, particiones, OOF, aplicabilidad y diagnósticos. |
| scientific/integration | Decisión posterior a inferencia y contexto científico de reportes. |
| scientific/optimization | Contratos de búsqueda independientes del estimador. |

## 3. Configuración, rutas y estados

| Módulo | Mecanismo |
|---|---|
| configuration/layout.py | Declara archivos, grupos lógicos, secciones admitidas y defaults empaquetados. |
| configuration/loading.py | Lectura YAML segura, rechazo de claves duplicadas y unión disjunta de grupos. |
| configuration/schema.py | Validación de estructura y esquema. |
| paths.py | Resolución de workspace, rutas relativas y referencias de artefactos. |
| exceptions.py | Excepciones de aplicación, dataset, modelo no listo y entrada inválida. |
| states.py | Estados de datos, modelos y runs. |

El lector de configuración no interpreta algoritmos particulares. Las políticas científicas se validan en sus propietarios. Una instalación solo completa defaults ausentes y bloquea migraciones ambiguas de layouts antiguos. La resolución de paths no depende de que el directorio actual sea la raíz del checkout.

## 4. Ejecución y recuperación

| Archivo | Responsabilidad |
|---|---|
| execution/context.py | RunContext y contexto de ejecución. |
| execution/tracker.py | ExperimentTracker y registro de transiciones. |
| execution/checkpoint_paths.py | Subdirectorios y nombres de recuperación. |
| execution/checkpoints.py | FoldCheckpointStore y lectura verificable de evidencia. |
| execution/resume.py | Firma científica, búsqueda compatible y recuperación de runs abandonados. |

```mermaid
flowchart TD
    A[Datos y configuración] --> B[Firma efectiva]
    B --> C{Run compatible}
    C -->|No| D[Nueva ejecución]
    C -->|Sí| E[Verificar checkpoints]
    E --> F{Evidencia válida}
    F -->|Sí| G[Reutilizar trabajo completo]
    F -->|No| H[Bloqueo o reconciliación]
    D --> I[Ejecutar etapa]
    G --> I
    I --> J[Publicar estado y evidencia]
```

La identidad distingue datos ordenados, parámetros, grupos, configuración, código y dependencias según el contrato. No reanudar únicamente por coincidencia de nombre. Un checkpoint debe corresponder a la misma evaluación; un resultado sin sello o incompatible requiere el tratamiento explícito de su propietario.

Los runs abandonados se registran como interrumpidos/crashed cuando se cumplen las condiciones de recuperación. Un directorio con archivos no es equivalente a una ejecución terminada.

## 5. Logging

| Módulo | Responsabilidad |
|---|---|
| logging/session.py | Dueño de sesión, configuración de handlers y consulta de rutas. |
| logging/session_manifest.py | Inicio, cierre y manifiestos portables de sesión/operación. |
| logging/context.py | Identidades únicas y contexto científico. |
| logging/formatters.py | Registro estructurado y salida concisa de consola. |
| logging/handlers.py | Rotación, archivos de error diferidos, filtros y cierre. |
| logging/operations.py | Contexto de operación y medición de recursos. |
| logging/training.py | Sesiones de entrenamiento y runs asociados. |
| logging/catalog.py | Índice reconstruible de sesiones. |
| logging/retention.py | Retención conservadora de sesiones activas y vinculadas. |

### 5.1. Identidad y contexto

La sesión agrupa operaciones, pero no es idéntica a un run. El contexto científico permite registrar algoritmo, fold, trial y etapa cuando están disponibles. Los mensajes técnicos incluyen identidad y origen; la consola puede ser más concisa sin perder los detalles persistidos.

Los archivos de error se crean cuando corresponde. Los handlers pertenecen a su sesión; se deben cerrar de forma coordinada para no perder eventos ni bloquear archivos. Las operaciones concurrentes no comparten indiscriminadamente un único escritor de evidencia de recursos.

### 5.2. Retención

El catálogo es una vista reconstruible, no una autorización de eliminación. Una sesión puede estar cerrada y seguir siendo necesaria para reconstrucción científica o diagnóstico. La retención debe respetar referencias, operaciones activas, identidad y verificación de copias. No borrar por fecha exclusivamente.

## 6. Reproducibilidad

| Módulo | Mecanismo |
|---|---|
| reproducibility/hashing.py | SHA-256 de archivos, directorios, conjuntos y JSON canónico. |
| reproducibility/checkpoint_identity.py | Identidad de evaluación y particiones ordenadas. |
| reproducibility/fingerprint.py | Contexto de librerías, entorno y recursos. |
| reproducibility/seeding.py | Configuración de semillas. |
| reproducibility/cache_layout.py | Buckets físicos estables para cachés. |
| reproducibility/eda_identity.py | Firmas de EDA y clave de reutilización descriptiva. |

### 6.1. Diferencias de identidad

La firma EDA y la firma de entrenamiento cumplen finalidades diferentes. La primera permite reutilizar evidencia descriptiva, no un transformador ajustado. La segunda vincula el cálculo que realmente utiliza el estimador. Las identidades de checkpoint distinguen índices, etiquetas, grupos y contrato de evaluación.

| Cambio | Implicación |
|---|---|
| Dataset o manifest | Revisar identidad de preparación y ajuste. |
| Orden o particiones | Invalidar checkpoints dependientes de índices. |
| Features/política científica | Comprobar matrices y artefactos compatibles. |
| Código relevante | Invalidar evidencia cuya firma incluye ese código. |
| Dispositivo/versión/semilla | Registrar contexto y comprobar contrato. |
| Traslado físico | Preservar identidad lógica y hash. |

## 7. Scientific

### 7.1. Datos y EDA

`pipeline_audit.py` registra identidad de filas, etapas, bajas y causas; la contabilidad debe permitir explicar por qué una muestra dejó de integrar la población. `eda_statistics.py` calcula perfiles, frecuencias, correlaciones, composición y faltantes sin aprender transformaciones.

`chemical_support.py` caracteriza soporte químico a partir de TRAIN. `feature_selection.py` realiza filtrado de correlaciones sobre la matriz suministrada; el caller debe limitar dicha selección a la partición de ajuste. Un EDA completo no certifica por sí mismo ausencia de fuga, sobreajuste o independencia.

### 7.2. Evaluación

| Archivo | Contrato |
|---|---|
| regression_metrics.py | Métricas de regresión bajo entradas válidas. |
| classification_metrics.py | Etiquetas, scores, métricas binarias y fiabilidad. |
| scientific_checks.py | Fuga del objetivo, cobertura OOF y aislamiento de grupos. |
| nested_protocol.py | Auditoría de folds exteriores e interiores previa al ajuste. |
| fold_profiles.py | Perfil descriptivo de TRAIN y contrato de partición EDA. |
| spatial_audit.py | Coordenadas y distancias entre conjuntos. |
| applicability.py | Perfil marginal completo; falta de perfil no demuestra dominio. |
| training_diagnostics.py | Diagnósticos OOF vinculados a la evaluación. |
| learning_curves.py | Curvas anidadas con grupos completos. |
| candidate_evidence.py | Evidencia esencial y visual opcional de candidatos. |

Las pruebas de cobertura exigen que las observaciones correspondan a su evaluación exterior. La separación por grupo no demuestra independencia física; el análisis de distancias cuantifica ese riesgo. Las métricas no deben convertir NaN, clases ausentes o scores inválidos en resultados favorables.

### 7.3. Integración

`scientific/integration/decision.py` calcula la decisión a partir de inferencias independientes y estados de aplicabilidad. `report_context.py` prepara casos, estadísticas y evidencia de selección. `report_values.py` concentra contratos escalares de intervalos y clasificación. Ninguno depende del renderizador ni ejecuta inferencia.

La separación permite regenerar un PDF con los mismos valores sin modificar la decisión científica. El contexto de reporte no sustituye el registro de origen.

### 7.4. Optimización

`optuna_contract.py` construye y vincula contratos de estudios, registra folds, valida splits y ejecuta búsquedas acotadas. La poda, los fallos y las cancelaciones se contabilizan según su estado real; no se presentan como trials completos.

`optuna_batch.py` habilita evaluación por lotes explícita. El proceso padre conserva propiedad de Optuna y orden de comunicación de resultados. El algoritmo, espacio de búsqueda y objetivo específico pertenecen a M1 o M2. No se amplían los presupuestos ni se altera una partición debido a una decisión de paralelismo.

## 8. Dependencias y verificación

Core no importa M1/M2 directamente. Resources administra hardware; Datasets adquiere mediante los proveedores y adapta fuentes; Results publica artefactos; los modelos poseen cálculo específico. No introducir reexportaciones de rutas retiradas para ocultar errores de dependencias.

| Criterios | Contratos |
|---|---|
| ARQ-066 a ARQ-073 | Infraestructura compartida, separación de recursos y controles científicos. |
| ARQ-099 a ARQ-105 | Logging, identidades, observabilidad, concurrencia y retención. |
| ARQ-020 y ARQ-040 | Reutilización sin un paquete adicional redundante. |

Las verificaciones estáticas comprueban fronteras e imports; las pruebas de logging y checkpoints comprueban comportamiento ante fallos. Los tests sintéticos de métricas y particiones verifican cálculos y errores explícitos, no validez de una campaña real.
