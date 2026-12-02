# Results

## 1. Responsabilidad y alcance

Results es el propietario de la organización, integridad, consulta, retención y empaquetado de evidencias generadas. No define la población científica ni calcula las métricas de un estimador. Recibe resultados ya producidos por los propietarios de cálculo y conserva su identidad lógica, su representación física y las relaciones necesarias para consultarlos o reconstruirlos.

Se distinguen productos técnicos (CSV, manifiestos, OOF, checkpoints) de vistas de presentación (Excel, dashboards y PDF). La igualdad de bytes no implica que una ruta sea redundante: una referencia sellada puede requerir una ubicación o un contrato de resolución específico.

## 2. Organización interna

```text
results/
├── organization/
├── packaging/
│   ├── history/
│   ├── logs/
│   ├── maintenance/
│   ├── release/
│   ├── review/
│   └── cache_policy.py
├── atomic_exports.py
├── browser.py
├── catalog.py
├── eda_artifacts.py
├── eda_cache.py
├── eda_verification.py
├── evidence.py
├── excel_exporter.py
├── prediction_artifacts.py
├── prediction_storage.py
├── treatment_verification.py
├── validation_retention.py
└── validation_storage.py
```

El paquete importable `src/lithiumscope/results/` no es el directorio físico `results/` del workspace. El primero implementa productores y consumidores; el segundo almacena evidencia.

## 3. Publicación y consulta

| Módulo | Contrato |
|---|---|
| atomic_exports.py | Escritura atómica de JSON, tablas y texto; compatibilidad explícita para evidencia histórica. |
| excel_exporter.py | Workbooks legibles y exportación CSV a hojas con columnas reales. |
| catalog.py | Registros de runs y candidatos; consulta de identidades. |
| browser.py | Listado y apertura de productos existentes. |
| evidence.py | Descubrir registros y documentos compatibles, identidad y resumen de activos. |

Los productores no deben escribir directamente un destino definitivo si una ejecución incompleta puede dejarlo inconsistente. Una escritura atómica se refiere al archivo publicado; los conjuntos de archivos necesitan manifiesto y guardas de publicación. No confundir un archivo encontrado con evidencia completa de una campaña.

Las consultas seleccionan registros dinámicamente. La vista de un modelo activo debe identificar algoritmo, run y alcance de métricas; no seleccionar automáticamente el resultado con fecha más reciente.

## 4. EDA, preparación y tratamientos

| Módulo | Función |
|---|---|
| eda_artifacts.py | Crear run, comprobar integridad, sellar manifiesto, adjuntar evidencia compatible al entrenamiento y exportar tablas descriptivas. |
| eda_cache.py | Indexar y resolver EDA bajo clave proporcionada por el coordinador. |
| eda_verification.py | Publicar resumen de verificación local por modelo. |
| treatment_verification.py | Registrar referencias de tratamientos sin duplicar sus tablas científicas. |
| organization/eda_tables.py | Compactar tablas descriptivas recuperables y comprobar su catálogo. |

El cálculo estadístico pertenece a los modelos y Core. Reporting genera gráficos; Experiments coordina EDA, preparación y recopilación de evidencia. Results no mantiene un segundo paquete de análisis exploratorio.

```mermaid
flowchart TD
    A[Identidad calculada por coordinador] --> B[Buscar índice]
    B --> C{Manifiesto y hashes válidos}
    C -->|Sí| D[Reutilizar EDA descriptivo]
    C -->|No| E[Solicitar nuevo EDA al propietario]
    E --> F[Recibir evidencia completa]
    F --> G[Verificar identidad vigente]
    G --> H[Indexar]
```

Los resultados EDA no constituyen transformadores ajustados ni autorizan omitir preflight. La caché almacena identidad y referencia; comprueba contenido real, ámbito, estado y fuentes. El índice es reconstruible. Las tablas técnicas requeridas se verifican antes de adjuntar una referencia al run de entrenamiento.

## 5. Organización y rutas lógicas

| Módulo | Función |
|---|---|
| organization/layout.py | Raíces por modelo, estudio, diagnóstico y clasificación. |
| organization/run_paths.py | Rutas de EDA, expansión y categorías de figuras. |
| organization/relocations.py | Resolver referencias históricas sin reescribir manifiestos. |
| organization/inventory.py | Inventario de grupos y disposición lógica. |
| organization/migration.py | Plan conservador de traslado físico. |
| organization/relocation.py | Aplicar traslado verificado y recuperación ante fallo. |
| organization/folder_review.py | Revisar recuentos directos y topología sin borrar. |
| organization/verification.py | Comparar baseline y recibos de mantenimiento. |
| organization/fixtures.py | Conservar fixtures obsoletos como evidencia no operativa. |
| organization/legacy_views.py | Migración de workbooks de presentación antiguos. |

Una referencia lógica puede resolver una ruta física nueva siempre que se compruebe la identidad original. Cuando existen dos destinos potencialmente válidos pero ambiguos, se bloquea la resolución. Los manifiestos sellados no se editan para encubrir el traslado.

La revisión de topología informa directorios mixtos, cadenas y concentración de archivos. Una carpeta que actualmente contiene un run no es necesariamente redundante si el productor puede crear más ejecuciones.

## 6. Compacción y exportaciones

| Mecanismo | Ámbito y contrato |
|---|---|
| organization/eda_tables.py | Consolidar determinados CSV descriptivos con catálogo lógico recuperable. |
| organization/sealed_reports.py | Agrupar informes sellados por tema conservando nombre/hash de CSV. |
| organization/candidate_diagnostics.py | Agrupar diagnósticos homogéneos por familia; registrar source_variant, rangos y codificación. |
| organization/thematic_exports.py | Generar workbooks de presentación con referencia de origen. |
| organization/themes.py | Clasificar tablas por familias temáticas explícitas. |
| packaging/review/compacted_dependencies.py | Resolver dependencias lógicas a archivos físicos verificados. |

### 6.1. CSV técnico y vista Excel

Una tabla técnica puede permanecer física cuando es entrada de evaluación, OOF, métrica por fold, predicción o evidencia de soporte. Las vistas Excel se diseñan con hojas homogéneas, encabezados y columnas reales. Un workbook de presentación no es automáticamente un sustituto exacto de una tabla científica.

La compacción lossless conserva codificación, orden y contenido suficiente para recuperar exactamente los bytes registrados. El catálogo identifica la hoja y rango que representan el CSV original; se verifica su SHA-256 antes de aceptar la dependencia. Los originales sellados que no admiten equivalencia demostrada se conservan.

### 6.2. Diagnósticos de candidatos y preparación

Los diagnósticos con esquema homogéneo pueden almacenarse en candidate_diagnostics.xlsx, con índice y catálogo candidate_diagnostics.json. Los OOF y fold metrics independientes no se agrupan indiscriminadamente. El flujo de reanudación restaura diagnósticos técnicos verificados cuando necesita escribirlos nuevamente.

La vista de preparación de un release proyecta tablas seleccionadas en preparation_review y su catálogo. No modifica el snapshot sellado ni constituye una preparación completa por sí misma. La restauración recupera los CSV originales cuando el consumidor necesita bytes técnicos.

## 7. Predicciones

`prediction_storage.py` publica resultados model-owned bajo `results/model_1/predictions/<run_id>` y el mismo run_id de M2. El staging contiene una vista completa de la ejecución antes de distribuir los archivos.

```mermaid
flowchart TD
    A[Predicción completa en staging] --> B[Verificar manifest y fuentes]
    B --> C[Clasificar propietario por artefacto]
    C --> D[Staging M1 y M2]
    D --> E[Verificar copias y hashes]
    E --> F[Publicar ambas rutas]
    F --> G[Manifiestos con peer y shared_owner]
```

Cada manifest registra grupo, modo, run_id, estado, modelo, métricas, propietario conjunto y relación de archivos. Los artefactos conjuntos se conservan bajo M1 como shared_owner, sin duplicarlos indiscriminadamente. Una colisión o fallo de publicación activa la recuperación de destinos creados durante esa transacción.

`prediction_artifacts.py` verifica rutas relativas a sesión, hashes y fuentes de reporte. `integrated_view` reconstruye temporalmente la vista de ambos propietarios, comprobando sus identidades y archivos, para permitir regeneración del PDF. No ejecuta los predictores. La actualización de un reporte conserva el contrato de evidencia de origen.

## 8. Validación del software

| Módulo | Responsabilidad |
|---|---|
| validation_storage.py | Identidad del workspace, ámbitos validation/focused, resúmenes, perfiles e índices. |
| validation_retention.py | Retención conservadora, referencias externas y recibos verificables. |

El ámbito validation distingue la suite completa de ejecuciones focalizadas. El índice conserva última ejecución, última aprobada, última suite completa aprobada y última validación integral aprobada cuando existen. Un pytest exitoso no equivale al certificado integral si falló una guarda de integridad.

La retención compara perfiles de selección equivalentes, resultado, identidad y evidencia real de JUnit. Si una ejecución falló, no basta con que una posterior tenga igual número de pruebas: deben identificarse los casos reparados. Se conservan ejecuciones vigentes, fallidas relevantes, referencias activas y registros asociados. Los logs no se eliminan al compactar resultados.

## 9. Packaging: auditoría y mantenimiento

### 9.1. Inventario y revisión

| Archivo de packaging/review | Responsabilidad |
|---|---|
| audit.py | Coordinar inventario y publicar diagnóstico; guardas comunes de auditoría. |
| inventory.py | Descubrir archivos acotados, detectar reparse points y archivos Git-tracked. |
| classification.py | Clasificación por rol y recomendación conservadora. |
| provenance.py | Descubrir referencias explícitas de manifiestos y contratos. |
| compacted_dependencies.py | Verificar representación física de dependencias lógicas. |
| dependency_review.py | Revisar rutas históricas y contratos de fuentes. |
| duplicate_review.py | Duplicados por contenido y rol. |
| privacy_audit.py | Detectar categorías de datos sensibles sin revelar valores. |
| storage_diagnosis.py | Caché, logs antiguos, actividad y topología. |
| cli_inventory.py | Inspección estática de referencias de CLI. |

El inventario revisa data, models, results, logs, config y demás ámbitos reconocidos según contrato. Las relaciones se obtienen de IDs, paths y hashes. Un archivo desconocido, una referencia no resuelta o una coincidencia de hash no autoriza retirada.

### 9.2. Clasificación y política

| Categoría | Tratamiento |
|---|---|
| Datos originales | Conservar; no eliminar ni redistribuir automáticamente. |
| Pesos activos o publicados | Proteger y verificar localmente. |
| Evidencia sellada | Conservar identidad, dependencia y capacidad de recuperación. |
| Runs parciales/resumibles | Proteger checkpoints y presupuesto ejecutado. |
| Caché regenerable conocida | Elegible solo bajo allowlist, inventario y ausencia de dependencias. |
| Derivado de presentación | Revisar equivalencia y necesidad antes de compactar. |
| Duplicado físico | Revisar rol, referencias y restauración. |
| Desconocido o enlace inseguro | Bloquear retirada. |

`cache_policy.py` define clasificación estrecha de caché, safe_path, verificación de archivos y estado inactivo. Las operaciones rechazan rutas fuera del workspace, enlaces no autorizados y destinos ambiguos. No eliminar una carpeta recursivamente por ser antigua.

### 9.3. Mantenimiento

| Archivo de packaging/maintenance | Función |
|---|---|
| cache_cleanup.py | Plan y aplicación de limpieza exclusivamente regenerable. |
| operational_repair.py | Reparación de reportes operacionales explícitos, no de originales históricos. |
| operational_retention.py | Compacción reversible de evidencia elegible y recibos. |
| residual_directories.py | Detectar y eliminar únicamente directorios vacíos permitidos. |

Se exige inventario vigente, verificación de identidad y ausencia de actividad incompatible. Ante discrepancia entre plan y contenido actual, se bloquea la aplicación. El recibo registra el efecto y permite verificar que los grupos protegidos conservan su estado.

### 9.4. Logs históricos

`packaging/logs/activity_review.py` interpreta marcadores históricos sin modificarlos. `log_migration.py` planifica migración; `log_copy.py` materializa copias verificadas; `log_retirement.py` evalúa y aplica retirada explícita de originales únicamente después de verificar las copias y referencias. Copiar no equivale a autorizar borrado. El contrato de sesión vigente pertenece a Core/logging.

## 10. Empaquetado histórico

```mermaid
flowchart TD
    A[Selección explícita de evidencia] --> B[Verificar originales]
    B --> C[Derivados portables en staging]
    C --> D[Reconciliar rutas y hashes]
    D --> E[Verificar restauración independiente]
    E --> F[Construir ZIP histórico]
    F --> G[Comprobar miembros y recibo]
```

| Archivo de packaging/history | Función |
|---|---|
| historical_portability.py | Preparar derivados portables, sin sustituir originales. |
| history_reconciliation.py | Organizar staging y reconciliar contratos de hash. |
| history_verification.py | Verificar restauración, organización y evidencia externa. |
| history_archive.py | Construir archivo de derivados verificados y realizar ensayo de restauración. |

Los scripts de recuperación consumen un mapa explícito junto a sus implementaciones. La documentación no es fuente de selección. La reconciliación conserva distinción entre original, derivado y restaurado; no elimina una ruta histórica solo porque existe una copia con nombre similar. Los archivos privados de respaldo no se publican automáticamente.

## 11. Empaquetado de evidencia del release

El flujo de `packaging/release/workflow.py` es la operación secuencial de la opción 3 → 6. No crea submenús por cada etapa. El modo preview_only calcula inventario y plan sin aplicar limpieza ni construir el ZIP definitivo.

| Etapa | Mecanismo |
|---|---|
| 1. Selección e inventario | selection.py resuelve candidatos y lineage; evidence.py identifica fuentes protegidas. |
| 2. Diagnóstico de limpieza | cleanup.py calcula grupos elegibles y revisión de organización. |
| 3. Limpieza protegida | Aplicar plan y registrar recibo, con retiro reversible y guardas. |
| 4. Empaquetado | archive.py construye evidencia deduplicada, índice y vistas. |
| 5. Restauración/verificación | archive.py y catalog_verification.py comprueban miembros y tablas lógicas. |

`preparation_views.py` genera una vista release-only de preparación sin reescribir evidencia sellada. El paquete excluye pesos entrenados, datos brutos y píxeles satelitales según el contrato de evidencia. No es un bundle de instalación ni un mecanismo de publicación de GitHub Releases.

El archivo se construye para candidatos y dependencias identificados, no para cualquier carpeta reciente. El workflow conserva plan, revisión, recibo y resultado de verificación dentro de su directorio de operación. Si una etapa falla, se registra incomplete y no se declara paquete verificado.

## 12. Invariantes y verificación

- Preservar identidad lógica y bytes sellados.
- No confundir igualdad de hash con autorización de borrado.
- Verificar dependencias compactadas y originales antes de retirar.
- Rechazar rutas ambiguas, enlaces inseguros y cambios posteriores al inventario.
- Separar resultados por propietario, ámbito y ejecución.
- Distinguir vista de presentación, evidencia técnica y artefacto entrenado.

ARQ-019/039 establecen resultados por modelo; ARQ-050 y ARQ-064, exportación reutilizable; ARQ-100 a ARQ-106, conservación de logs y evidencia de tests. Las pruebas de almacenamiento, integridad, recuperación y empaquetado verifican estas guardas con archivos controlados. No se considera una restauración histórica real verificada hasta ejecutar el contrato sobre los bytes reales.
