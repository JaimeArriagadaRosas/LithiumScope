# Storage

## 1. Alcance

Este documento describe la organización física del workspace, las identidades y el ciclo de vida de datos, modelos, resultados, logs y caché. A diferencia de la arquitectura del paquete Results, aquí se describe dónde se materializa cada producto y qué significado tiene su ubicación.

Las rutas son relativas a la raíz efectiva. Los directorios de ejecución pueden existir solo localmente y no se deben crear o versionar como requisito de documentación.

## 2. Raíces físicas

```text
workspace/
├── config/
├── data/
│   ├── raw/
│   ├── interim/
│   ├── processed/
│   └── external/
├── models/
├── results/
├── logs/
│   └── sessions/
└── .cache/
```

| Raíz | Identidad y política |
|---|---|
| config | Archivos editables que gobiernan la ejecución; conservar snapshots efectivos. |
| data/raw | Fuentes obtenidas o curadas de origen; no tratarlas como caché. |
| data/interim | Productos de adaptación y preparación intermedia. |
| data/processed | Matrices y manifests preparados, dependientes de política/identidad. |
| data/external | Fuentes y contratos de evaluación externa. |
| models | Artefactos versionados y registros activos. |
| results | Evidencia y productos técnicos/de presentación. |
| logs | Sesiones y operaciones identificadas. |
| .cache | Recursos regenerables y temporales. |

Core/paths resuelve PROJECT_ROOT o workspace de instalación. Las rutas registradas deben poder interpretarse desde la raíz efectiva. Los nombres descriptivos de fuentes externas no se interpretan como paths locales; su identidad incluye hash cuando corresponde.

## 3. Datos y cachés de características

Los datos se separan por modelo cuando su contrato lo requiere. La procedencia, adaptación y armonización se registran mediante manifests. Las fuentes originales no se sobrescriben al construir un snapshot o una nueva matriz.

M2 conserva archivos de imagen, manifests y cachés espectrales asociados. La caché verificada se indexa por la identidad del manifest, las imágenes y la política de representación. El nombre de un archivo no basta para declarar compatibilidad.

Las entradas red-edge y metadata de escenas pueden utilizar buckets deterministas: los pares cubo/sidecar emplean prefijos hexadecimales y los registros de escena su propio layout. El resolver admite ubicaciones históricas reconocidas y bloquea duplicados ambiguos. No trasladar un cubo sin su evidencia de escena e identidad.

## 4. Artefactos entrenados

```text
models/
├── model_1/
│   ├── trained/<run_id>/
│   └── metadata/
├── model_2/
│   ├── trained/<run_id>/
│   └── metadata/
├── active_models.json
└── installed_release.json
```

Los directorios de modelos pueden contener el peso serializado, metadata, esquema/contrato, configuración y archivos de integridad de acuerdo con su versión. El registro activo identifica la selección explícita. La existencia de un candidato nuevo no modifica el registro.

Los pesos y registros locales no se publican indiscriminadamente con Git. Un release puede contener una selección distinta de la que actualmente utiliza el workspace.

## 5. Resultados por ámbito

```text
results/
├── model_1/
│   ├── eda/
│   ├── data_preparation/
│   ├── runs/
│   ├── fine_tuning/
│   ├── experiments/
│   ├── validation/
│   ├── diagnostics/
│   └── predictions/
├── model_2/
│   ├── eda/
│   ├── data_preparation/
│   ├── runs/
│   ├── fine_tuning/
│   ├── experiments/
│   ├── validation/
│   ├── diagnostics/
│   └── predictions/
├── experiments/
├── tests/
├── diagnostics/
├── packaging/
└── release_candidates/
```

El árbol representa áreas canónicas, no una obligación de materializar carpetas vacías. Las ejecuciones históricas pueden resolverse mediante catálogos de relocación. La ubicación física no sustituye el manifiesto de propietario y estado.

### 5.1. Entrenamiento

```text
results/<modelo>/runs/<run_id>/
├── run.json
├── config/
├── manifests/
├── tables/
├── figures/
├── exports/
├── checkpoints/
└── dashboard.html
```

| Grupo | Contenido |
|---|---|
| run.json | Identidad, estado, eventos, resumen y ganador cuando procede. |
| config | Configuración efectiva capturada. |
| manifests | Dataset, particiones, representación, protocolo y contratos específicos. |
| tables | Métricas, OOF, rankings, diagnósticos y auditorías. |
| figures | Gráficos derivados de evidencia. |
| exports | Workbooks y vistas temáticas. |
| checkpoints | Trabajo reanudable y estudios asociados. |

No todos los runs contienen todos los productos: el estado y el contrato determinan los archivos exigibles. Los checkpoints se agrupan por algoritmo y fold, y los estudios finales tienen su identidad propia. No reescribir un manifest para que parezca compatible con archivos de otro run.

### 5.2. EDA

```text
results/<modelo>/eda/
├── runs/<eda_id>/
│   ├── manifest.json
│   ├── tables/
│   ├── figures/
│   └── exports/
└── index/
```

La raíz runs separa ejecuciones repetibles de índices y diagnósticos. El índice referencia evidencia descriptiva verificada. Las rutas históricas reconocidas siguen siendo resolubles; si hay dos ubicaciones para una misma identidad se bloquea la selección ambigua.

Las tablas EDA compactadas pueden tener catálogo lógico y workbook recuperable. La compacción no transforma evidencia en datos ajustados ni reemplaza el dataset de entrenamiento.

### 5.3. Fine-tuning M1

```text
results/model_1/fine_tuning/
├── preflights/
├── diagnostics/
├── parameters/
├── runs/
│   ├── spatial/
│   └── academic/
└── summaries/
```

Este layout distingue preflight no ajustado, diagnóstico, parámetros verificados, protocolos históricos de desarrollo y consolidaciones. El candidato vigente ejecutado mediante competencia canónica conserva además su identidad bajo runs del modelo. No asumir que todo refinamiento crea necesariamente un directorio dentro del layout histórico fine_tuning.

Los manifiestos antiguos mantienen sus claves lógicas; el resolver comprueba digests y bloquea evidencias no migradas o ambiguas. Las guardas de ruta rechazan enlaces y reparse points.

### 5.4. Predicciones

```text
results/model_1/predictions/<run_id>/
├── manifest.json
├── inputs/
├── tables/
├── figures/
└── joint/

results/model_2/predictions/<run_id>/
├── manifest.json
├── inputs/
├── tables/
└── figures/
```

Las ramas muestran una ejecución integrada típica; los productos disponibles dependen del modo. Ambos manifests comparten run_id y especifican peer_model y shared_owner. La evidencia conjunta se conserva bajo M1. Los grupos de figuras separan prediction, applicability, eda y research según su función; no se obliga a generar todas las categorías en el modo predictivo.

El PDF, Excel e interpretación pertenecen al ámbito conjunto de su ejecución. La reconstrucción temporal verifica las identidades y hashes de ambos propietarios antes de regenerar el reporte. Las rutas antiguas siguen siendo legibles bajo sus contratos, sin mover datos a ciegas.

### 5.5. Experimentos y preparación

Los experimentos por modelo se guardan bajo experiments y sus estudios; los conjuntos integrados tienen ámbito compartido. Preparaciones, matrices y tratamientos conservan población, particiones y representación. Los resúmenes no reemplazan los archivos técnicos sellados.

La expansión M1 distingue expansion/runs de otras evidencias de preparación académica y recuperación. Los manifests M2 de preparación dirigida separan matrices de población y features por partición. Un workbook de revisión no es una copia completa del snapshot.

## 6. Logs

```text
logs/
├── index.json
└── sessions/
    └── <session_id>/
        ├── session.json
        ├── session.log
        ├── errors.log             # Solo cuando existe
        ├── maintenance.json      # Según finalización
        └── operations/
            └── <operation_id>/
                ├── operation.json
                ├── operation.log
                └── resources.jsonl
```

La sesión agrupa eventos de inicio y fin, warnings, errores y operaciones. Cada operation.json registra session_id, operation_id, parent_operation_id cuando existe, categoría, estado y duración al cerrar. Las rutas del manifest son relativas a su directorio. Los entrenamientos y validaciones tienen evidencia técnica adicional vinculada.

No se crean raíces paralelas de logs por cada tipo de tarea. Los registros de procesos trabajadores/test conservan su ámbito. La eliminación de un temporal propio no autoriza la eliminación de una sesión cerrada que contiene evidencia necesaria.

## 7. Caché y temporales

```text
.cache/
├── pytest/
│   ├── cache/
│   └── temporary/
├── ruff/
├── python/
└── matplotlib/
```

El layout efectivo puede incorporar otros espacios regenerables identificados. El runner usa temporales exclusivos por ejecución; las invocaciones directas de pytest reciben un basetemp aislado, salvo que se indique otro explícitamente. La caché de pruebas no contiene los informes oficiales de validación.

Runtime configura las rutas; los consumidores respetan variables de entorno explícitas según el contexto. Los temporales propios se retiran al finalizar. .venv, datos, modelos, .github y directorios desconocidos no se clasifican automáticamente como caché eliminable.

## 8. Validación de software

```text
results/tests/
├── validation/
│   ├── index.json
│   └── runs/<run_id>/
├── focused/
│   ├── index.json
│   └── runs/<run_id>/
└── retention/
```

Los runs oficiales incluyen summary.json, JUnit, cobertura cuando se solicitó, arquitectura, evidencia de criterios y reportes según ejecución. Los logs técnicos quedan asociados a la sesión/operación correspondiente. Los resultados de pytest focalizados no sustituyen el último certificado integral.

La retención conserva resultados vigentes, perfiles no equivalentes, referencias y evidencia de fallos. Los retiros autorizados dejan recibos y referencias verificables. Los módulos fuente de tests no son resultados eliminables.

## 9. Empaquetado

```text
results/packaging/
├── audits/<audit_id>/
├── migrations/
├── historical/
└── packages/<packaging_id>/
```

Inventarios, planes, recibos y verificación se mantienen separados de los grupos científicos seleccionados. historical conserva material local privado; packages contiene productos de empaquetado, no modelos activos. El mapa operativo de restauración pertenece a los scripts que lo consumen, no a docs.

El paquete de evidencia científica no contiene automáticamente pesos, datos brutos o imágenes. Los derivados portables conservan su relación con originales y hashes. La restauración debe verificar contenido y catálogo lógico, no solo que un ZIP pueda abrirse.

## 10. Ciclo de vida de artefactos

```mermaid
flowchart TD
    A[Entrada identificada] --> B[Procesamiento]
    B --> C[Staging y comprobaciones]
    C --> D[Publicación con manifest]
    D --> E[Consulta y reutilización]
    E --> F{Conservación necesaria}
    F -->|Sí| G[Proteger y conservar]
    F -->|Revisión| H[Inventario y plan]
    H --> I[Verificación y copia/restauración]
    I --> J[Retiro autorizado y recibo]
```

| Caso | Política |
|---|---|
| Run activo o parcial | Conservar checkpoints, logs y evidencia; no retirar. |
| Artefacto sellado | Verificar hash y referencias antes de cualquier cambio físico. |
| Caché compatible | Reutilizar bajo identidad; limpiar solo si elegible. |
| Derivado redundante | Compactar solo si la equivalencia está demostrada. |
| Original histórico | Conservar mientras sea necesario o no exista restauración verificada. |
| Directorio desconocido | Revisar; no aplicar borrado automático. |

## 11. Portabilidad y controles

Las rutas relativas se resuelven respecto del workspace o ámbito identificado. Los manifiestos históricos pueden conservar referencias antiguas que requieren un mapa de relocación. No elegir archivos por basename si existe ambigüedad. Los enlaces simbólicos, junctions y rutas fuera del workspace necesitan guardas explícitas.

ARQ-019/039 identifican el almacenamiento por modelo; ARQ-099 a ARQ-106, sesiones, operaciones, recursos y evidencia de pruebas. Los tests de almacenamiento comprueban que la organización no altera bytes de fuentes protegidas, que las referencias lógicas se resuelven y que la restauración recupera los contenidos esperados.
