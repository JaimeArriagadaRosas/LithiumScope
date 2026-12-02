# Tools

## 1. Responsabilidad

El paquete `src/lithiumscope/tools/` concentra capacidades auxiliares de adquisición, diagnóstico e inspección. Una herramienta puede preparar una entrada o producir evidencia de verificación; no posee el ciclo de entrenamiento, promoción o inferencia de los modelos.

Se separa adquisición de adaptación: obtener bytes de un proveedor no demuestra validez de una observación científica. Datasets interpreta fuentes; M1/M2 definen la preparación y admisión específica. Las herramientas de inspección no ajustan estimadores ni ejecutan operaciones por el hecho de importar un módulo.

## 2. Organización

```text
tools/
├── acquisition/
│   ├── georoc/
│   ├── mamani09/
│   ├── sentinel2/
│   ├── publications.py
│   └── tabular.py
├── environment/
│   ├── gpu_probe.py
│   └── lab_preboot.py
└── inspection/
    ├── catalogs/
    ├── development/
    ├── code_size.py
    ├── dependencies.py
    ├── health.py
    ├── pdf_integrity.py
    ├── pipeline_inspect.py
    ├── pipeline_inspection_models.py
    ├── pipeline_inspection_reporting.py
    ├── pipeline_inspection_sources.py
    ├── portability.py
    └── portability_semantics.py
```

## 3. Adquisición tabular y publicaciones

| Componente | Contrato |
|---|---|
| acquisition/tabular.py | Resolución de archivos requeridos y adquisición explícita de conjuntos tabulares. |
| acquisition/mamani09 | Espacio propietario de adquisición asociada a Mamani. |
| acquisition/publications.py | Consulta de referencias DOI y recuperación de documentos públicos cuando corresponde. |

La existencia local de un archivo no acredita procedencia, unidades o compatibilidad. El adaptador posterior verifica el contrato de origen. Los archivos originales deben mantenerse identificados; la extracción no los transforma silenciosamente.

La información bibliográfica contribuye a la trazabilidad. Un DOI o una coincidencia textual no certifica independencia de una muestra. El estado de descarga de un documento no sustituye su interpretación científica.

## 4. GEOROC

### 4.1. Separación del proveedor

El subpaquete georoc contiene los mecanismos de descubrimiento, consulta, descarga y finalización de fuentes. Se distinguen las rutas de Dataverse, consulta filtrada y adquisición para investigación. No se ejecutan todas las rutas por importar el proveedor.

| Componente | Responsabilidad |
|---|---|
| dataverse.py | Recuperación de particiones de una distribución Dataverse. |
| filtered.py | Coordinación de adquisición filtrada. |
| research.py | Descubrimiento y adquisición de fuentes candidatas de investigación. |
| query_contract.py | Identidad de parámetros y contrato de adquisición. |
| query_flow.py | Secuencia de consulta y formularios. |
| source_checkpoint.py | Estado de fuente y continuidad verificable. |
| download_finalize.py | Finalización de descarga y actualización de checkpoint. |

### 4.2. Mecánica de consulta y exportación

| Archivo | Función |
|---|---|
| georoc_query_models.py | Estructuras y parsing de formularios. |
| georoc_query_payload.py | Construcción de parámetros y payload de consulta. |
| georoc_query_html.py | Envío de formularios y seguimiento de enlaces. |
| georoc_query_actions.py | Resolver acción posterior a la respuesta. |
| georoc_query_download.py | Resolver y encontrar enlace de descarga. |
| georoc_query_transfer.py | Solicitar exportación y transferir contenido a archivo. |
| georoc_query_export.py | Identificar, materializar y verificar una exportación descargable. |
| georoc_query_diagnostics.py | Errores de consulta y evidencia diagnóstica. |
| georoc_query_log.py | Registro acotado de la ejecución. |

```mermaid
flowchart TD
    A[Contrato de consulta] --> B[Formulario y payload]
    B --> C[Respuesta del proveedor]
    C --> D[Resolver acción y enlace]
    D --> E[Transferencia de exportación]
    E --> F[Verificar contenido]
    F --> G[Finalizar y registrar checkpoint]
```

Las páginas HTML de error, enlaces intermedios y respuestas parciales no son automáticamente datasets. El flujo valida que la respuesta corresponda a una exportación antes de consolidarla. La recuperación de una fuente requiere identidad de contrato; no basta con compartir nombre de archivo.

La clasificación de roca, armonización de columnas, normalización analítica y selección de filas pertenecen a Datasets. Los estudios de posibles fuentes GEOROC pertenecen a Experiments. Esta frontera evita una segunda implementación de los adaptadores bajo Tools.

## 5. Sentinel-2

### 5.1. Contrato de proveedor

`acquisition/sentinel2/configuration.py` traduce la configuración admitida a un contrato del proveedor. `provider.py` representa SentinelConfig y Sentinel2Provider, incluyendo la consulta de escenas y acceso a recursos asociados. Los consumidores definen la ventana espacial, bandas y condiciones de calidad que necesitan.

| Archivo | Responsabilidad |
|---|---|
| configuration.py | Carga e interpretación del contrato de adquisición. |
| provider.py | Proveedor STAC y resolución de recursos de escena. |
| http_tiles.py | Extracción por ventanas mediante acceso HTTP compatible. |
| isolated.py | Lectura aislada con límite temporal. |
| raster_worker.py | Proceso trabajador para lectura raster. |
| patch_io.py | Materialización de parches. |
| spatial_batch_worker.py | Extracción de múltiples ventanas de manera acotada. |
| pilot.py | Adquisición piloto y evaluación de máscara SCL. |
| rededge.py | Resolución y reutilización de recursos red-edge. |
| registered_patch.py | Validación de intervalo, escena, máscara y parche registrado. |

### 5.2. Flujo de recuperación

```mermaid
flowchart TD
    A[Identidad de muestra y ventana] --> B[Consulta STAC]
    B --> C[Escena elegible]
    C --> D[Resolver assets y bandas]
    D --> E[Lectura acotada de ventana]
    E --> F[Verificar calidad y máscara]
    F --> G[Parche y evidencia de escena]
    G --> H[Admisión y extracción en propietario M2]
```

La recuperación por ventana reduce transferencia de datos innecesaria. Los timeouts, reintentos y trabajadores aislados limitan bloqueos; un fallo debe registrarse como tal, no producir una matriz sintética de reemplazo.

Los recursos registrados conservan escena, ventana, representación y máscara. El extractor de características M2 interpreta posteriormente las bandas en el orden exigido por el contrato del modelo. La adquisición no cambia la etiqueta geoquímica.

### 5.3. Calidad y reproducibilidad

La cobertura conjunta y la calidad de observación deben registrarse antes de utilizar un parche. Una escena dentro del filtro de nubosidad del catálogo no implica que toda ventana particular sea válida. Se mantienen separados los diagnósticos de adquisición, las reglas de elegibilidad y la preparación científica.

Las variantes de red-edge, adquisición temporal y validación espacial se invocan explícitamente. No se descarga una representación nueva únicamente porque no existe una feature requerida por un bundle histórico.

## 6. Entorno

| Archivo | Función |
|---|---|
| environment/gpu_probe.py | Diagnóstico de acelerador mediante las capacidades de detección de Resources. |
| environment/lab_preboot.py | Comprobación del entorno del laboratorio. |

Estas herramientas no definen una segunda política de asignación de hardware. Runtime controla preboot y Resources decide compatibilidad y presupuestos. El diagnóstico puede describir ausencia de dependencias o acelerador; no debe presentar hardware nominal como backend funcional sin prueba.

## 7. Inspección arquitectónica

| Archivo | Contrato |
|---|---|
| inspection/code_size.py | Medición y control de tamaño físico de código. |
| inspection/dependencies.py | Auditoría estática de imports y fronteras. |
| inspection/health.py | Inventario de salud y arquitectura; publicación de informe. |
| inspection/pdf_integrity.py | Comprobación de estructura del PDF. |
| inspection/pipeline_inspect.py | Coordinación de inspecciones y entrada de auditoría. |
| inspection/pipeline_inspection_models.py | Comprobaciones de modelo y preparación. |
| inspection/pipeline_inspection_sources.py | Comprobaciones de fuentes. |
| inspection/pipeline_inspection_reporting.py | Comprobaciones de generación y evidencia documental. |
| inspection/portability.py | Inspección de rutas y referencias del repositorio. |
| inspection/portability_semantics.py | Distinción entre path operativo, literal histórico y referencia portable. |

La auditoría de dependencias distingue imports eager, diferidos y exclusivamente de tipos. Un import local diferido no justifica una dependencia inversa arbitraria. Se verifica la frontera aplicable, no solo la capacidad de importar todos los módulos.

La revisión de tamaño informa archivos fuera del límite y estructura que requiere revisión. No divide ni reescribe código automáticamente. El inspector de PDF comprueba estructura e integridad; no certifica validez de resultados científicos ni sustituye inspección visual de la presentación.

La portabilidad no se consigue sustituyendo cadenas absolutas indiscriminadamente. Las rutas operativas deben resolverse bajo el workspace; las referencias históricas pueden requerir una representación explícita y un contrato de traslado.

## 8. Inspección de desarrollo

| Componente de inspection/development | Responsabilidad |
|---|---|
| criteria.py | Identidad y consulta de criterios técnicos. |
| historical_parity.py | Verificación de paridad histórica. |
| parity_evidence.py | Evidencia de comparaciones y recuperación. |
| inventory.py | Inventario de implementación y estructura. |
| protected.py | Identificación de artefactos protegidos para comprobación. |
| scientific.py | Inspección de contratos científicos. |
| snapshot.py | Snapshot de estado inspeccionado. |
| validation.py | Coordinación de verificaciones de desarrollo. |

Los catálogos module-relocation.json y scientific-script-relocation.json conservan correspondencias de rutas históricas. Se utilizan como datos de auditoría; no constituyen módulos puente ni reexportaciones. Los tests disponen de sus propios catálogos de criterios y traslados.

La comparación de artefactos protegidos antes/después de una validación tiene un alcance explícito. Una comprobación de inventario no equivale a revalidar todo el histórico de datos e imágenes.

## 9. Entradas, salidas y efectos

| Tipo de herramienta | Entrada | Salida | Efecto |
|---|---|---|---|
| Adquisición | Proveedor, fuente, parámetros y destino | Archivo, manifest, checkpoint o fallo | Escritura local explícita. |
| Diagnóstico de entorno | Workspace y entorno disponibles | Estado de dependencias y dispositivo | Inspección. |
| Inspección de código | Raíz y archivos del repositorio | Hallazgos y reporte | Lectura y evidencia. |
| Inspección científica | Referencias y contratos existentes | Diagnóstico verificable | No implica fit. |
| Integridad PDF | Documento existente | Resultado estructural | No altera el documento. |

No se confunde una herramienta con un script del checkout: Tools ofrece componentes reutilizables e importables; scripts proporciona entradas ejecutables específicas. Los artefactos producidos se almacenan según su propietario y no en docs.

## 10. Verificación

ARQ-008 y ARQ-023 identifican la separación de adquisición externa; ARQ-053 a ARQ-058 protegen la frontera de datos; ARQ-059 a ARQ-065, la redistribución de experimentos y mecanismos comunes. Las pruebas de adquisición y arquitectura verifican límites de proveedor, contratos de descarga, ausencia de imports retirados, seguridad de importación y portabilidad.

La disponibilidad de un proveedor real puede depender de red, catálogo y estado de fuentes. Los tests con respuestas controladas comprueban el mecanismo; no demuestran que cualquier consulta remota vaya a producir evidencia científica admisible.
