# Empaquetado, mantenimiento y distribución

## 1. Alcance

Este manual distingue los productos de distribución, el mantenimiento de evidencia y la restauración. La creación de un archivo ZIP o de una distribución Python no autoriza la publicación de modelos ni sustituye sus criterios científicos.

| Producto | Finalidad | Incluye pesos entrenados |
|---|---|---|
| Wheel / sdist | Instalar el software. | No. |
| Bundle de modelos | Instalar dos artefactos compatibles. | Sí, únicamente los artefactos seleccionados para distribución. |
| scientific-evidence.zip | Conservar evidencia científica del desarrollo seleccionado. | No. |
| development-history.zip | Preservar histórico de desarrollo y recuperación. | No forma parte del bundle de modelos; comprobar su inventario privado. |
| Demostración integrada | Distribuir resultados predictivos de un run identificado. | No es un paquete de pesos. |

Los pesos no se incorporan al historial Git del código. Los datasets originales, imágenes, registros privados y material no seleccionado no deben publicarse indiscriminadamente. El histórico privado y la evidencia científica tienen finalidades distintas.

## 2. Preparación del mantenimiento

Antes de ejecutar una operación que modifica resultados:

1. Finalizar entrenamientos, adquisiciones, validaciones y otras operaciones que escriban en el workspace.
2. Comprobar la raíz efectiva y que Git permite establecer los archivos versionados.
3. Identificar modelos, evidencias seleccionadas, referencias congeladas y estado de sus archivos.
4. Comprobar espacio libre para empaquetado, verificación y retirada reversible.
5. Conservar respaldos originales y no utilizar una copia no verificada como autorización de borrado.
6. Revisar primero el diagnóstico sin mutaciones cuando corresponda.

No limpiar toda la carpeta results ni logs para empezar una distribución. Las operaciones activas, dependencias, archivos versionados y rutas inseguras se protegen mediante guardas.

### 2.1. Vista previa

Desde el checkout y el intérprete instalado, se puede invocar explícitamente la variante de diagnóstico:

```text
python -c "from lithiumscope.results.packaging.release.workflow import run; run(preview_only=True)"
```

La vista previa verifica selección e inventario y calcula el plan de limpieza y revisión de carpetas. No aplica limpieza ni genera el paquete definitivo. Puede bloquearse si no están disponibles los candidatos o las dependencias requeridas.

El menú 3 → 6 ejecuta el flujo real, no una vista previa. No debe utilizarse como diagnóstico inocuo.

## 3. Empaquetado científico (3 → 6)

### 3.1. Selección

El flujo busca ejecuciones completas que satisfacen los contratos finales:

| Modelo | Condición |
|---|---|
| M1 | Comparación académica de dominio completa, artefacto verificable y academic_target_met en metadata. |
| M2 | Evaluación final registrada y final_decision: candidate_for_review, con artefacto verificable. |

Entre los runs que cumplen el contrato de selección se identifica el correspondiente por fecha de finalización e identidad. No se elige cualquier modelo reciente ni se utiliza automáticamente el registro activo.

La selección sigue las referencias explícitas de entrenamientos, refinamientos y controles necesarios. Comprueba los hashes de los pesos locales sin incluirlos en el ZIP. M2 exige las dependencias congeladas de final_evaluation_inputs.json; M1 exige su contrato académico. Si un elemento requerido no está disponible o su hash difiere, el flujo se bloquea.

### 3.2. Secuencia de ejecución

```mermaid
flowchart TD
    A[Workspace inactivo] --> B[Selección e inventario]
    B --> C[Diagnóstico de limpieza]
    C --> D{Vista previa}
    D -->|Sí| E[Devolver diagnóstico]
    D -->|No| F[Crear operación y plan]
    F --> G[Limpieza protegida]
    G --> H[Construir archivo]
    H --> I[Restauración aislada]
    I --> J{Verificación completa}
    J -->|Sí| K[Paquete y comprobante]
    J -->|No| L[Registrar fallo]
```

| Etapa | Resultado esperado |
|---|---|
| 1. Selección e inventario científico | Identidades finales, lineage y conjunto protegido. |
| 2. Diagnóstico de limpieza | Grupos elegibles, referencias protegidas y revisión de organización. |
| 3. Limpieza protegida | Retiro reversible, actualización de índices y recibo. |
| 4. Empaquetado | scientific-evidence.zip y catálogos internos. |
| 5. Verificación y restauración | Comprobación de miembros, paths y catálogos recuperables. |

Si no hay grupos elegibles para retirar, el empaquetado puede continuar. Una revisión de organización no bloqueante no autoriza eliminar carpetas.

### 3.3. Protección y retirada reversible

| Grupo | Tratamiento |
|---|---|
| Runs del lineage seleccionado | Proteger. |
| Datos originales y modelos | No eliminar como parte de la selección de grupos de resultados. |
| Runs anteriores | Evaluar estado, ausencia de actividad y referencias. |
| EDA anterior | Considerar solo evidencia completa no protegida. |
| Experimentos superados | Exigir histórico que acredite sus contenidos. |
| Resultados de validación | Preservar referencias representativas y resultados requeridos por perfil. |
| Sesiones antiguas | Evaluar actividad y asociación con operaciones retenidas. |
| Archivos Git-tracked | Excluir de la retirada. |
| Enlaces, reparse points y rutas ambiguas | Bloquear. |

El plan registra hashes de los archivos de cada grupo. La retirada vuelve a comprobar archivos versionados y hashes, traslada grupos elegibles fuera del checkout y verifica sus contenidos. Se actualizan índices reconstruibles. No se considera equivalente una carpeta por tener el mismo nombre.

La ubicación de retirada tiene la forma `<nombre_checkout>-retired-<packaging_id>/`, junto al checkout. Conserva journal.json y receipt.json cuando corresponde. No eliminarla únicamente porque el ZIP se construyó.

Si falla la fase de traslado, se intenta restaurar los grupos movidos y los índices originales. Un fallo posterior al traslado, por ejemplo durante la construcción del ZIP, no implica que toda la operación haya sido revertida; revisar el recibo, diario y directorio de retirada antes de continuar.

### 3.4. Productos locales

```text
results/packaging/
├── historical/
│   └── development-history.zip
└── packages/
    └── packaging_<id>/
        ├── cleanup_plan.json
        ├── organization_review.json
        ├── cleanup_receipt.json
        ├── scientific-evidence.zip
        ├── manifest.json
        ├── verification.json
        └── failure.json             # Si la operación queda incompleta
```

Los archivos presentes dependen de la etapa alcanzada. No utilizar un ZIP parcial porque sea legible. El identificador de empaquetado se genera de forma independiente de los run IDs científicos.

## 4. Contenido de scientific-evidence.zip

El archivo conserva evidencia seleccionada, no una copia integral del workspace.

```text
scientific-evidence.zip
├── model_1/
│   ├── 01_data/
│   ├── 02_eda/
│   ├── 03_training/
│   ├── 04_fine_tuning/
│   └── 05_validation/
├── model_2/
│   ├── 01_data/
│   ├── 02_eda/
│   ├── 03_training/
│   ├── 04_fine_tuning/
│   └── 05_validation/
├── integration/
├── docs/SELECTION.md
├── README.md
├── manifest.json
├── history_index.xlsx
├── workspace_map.json
├── hash_reconciliation.json
└── verification.json
```

Solo se incluyen las secciones y archivos aplicables. Los Markdown generados dentro del archivo son documentación del paquete, no nuevos documentos del repositorio.

| Grupo | Evidencia |
|---|---|
| Datos | Decisiones de fuentes, población, preparación y manifests seleccionados. |
| EDA | Evidencia descriptiva, tablas, catálogos y figuras admitidas. |
| Entrenamiento | Configuración efectiva, manifest, tablas, estudios y checkpoints seleccionados. |
| Fine-tuning | Referencias, ajustes, controles y comparaciones pertinentes. |
| Validación | OOF, métricas, figuras y diagnósticos finales. |
| Integración | Configuración y evidencia de demostración que corresponda exactamente a la pareja seleccionada. |

La demostración integrada solo se incorpora cuando coinciden ambos run IDs y hashes de modelos. Una demostración antigua no sirve como reemplazo. El PDF publicable se distribuye por separado. El flujo actual excluye auditorías generales de software del archivo científico.

### 4.1. Exclusiones

No se incluyen pesos, fuentes brutas o datasets completos de entrenamiento, matrices de características, píxeles satelitales, paquetes anidados ni copias indiscriminadas de todos los experimentos. Se conservan registros de población y manifests de preparación que permiten identificar y recuperar fuentes, sin que eso equivalga a archivar todas las matrices.

No agregar archivos excluidos manualmente al ZIP para hacerlo parecer una distribución ejecutable. La reconstrucción de modelos requiere obtener las entradas y artefactos omitidos por sus mecanismos correspondientes.

### 4.2. Deduplicación y portabilidad

Cada entrada del manifest identifica source_path, logical_path, stored_path, original_sha256, portable_sha256, tamaños y si se modificó la representación. Dos contenidos portables idénticos pueden compartir un miembro físico.

La normalización de textos retira raíces locales y ciertos identificadores de máquina. Los hashes originales no se reemplazan por los portables. La representación portable no es un original byte a byte si fue transformada. La existencia de saneamiento automático no sustituye una revisión de privacidad previa a publicar.

### 4.3. Catálogos de tablas

Algunas tablas descriptivas y diagnósticos homogéneos se conservan en workbooks con índices y catálogos. Estos catálogos permiten recuperar las tablas lógicas verificando codificación, orden, terminadores de línea y hash. Los CSV técnicos necesarios se mantienen según el contrato.

La vista de preparación incluida puede ser una representación documental compacta, no el snapshot completo. No utilizar un Excel de revisión como matriz de entrenamiento ni reconstruir CSV a partir del texto redondeado de una celda.

## 5. Verificación y restauración del paquete científico

| Archivo | Función |
|---|---|
| manifest.json | Inventario, modelos seleccionados, lineage, procedencia y limitaciones. |
| history_index.xlsx | Índice navegable de archivos y runs. |
| workspace_map.json | Relación entre miembro almacenado y ruta de restauración. |
| hash_reconciliation.json | Identidad original frente a portable. |
| verification.json | Resultado de restauración y verificaciones. |
| docs/SELECTION.md | Decisiones de selección y guardas registradas. |

El empaquetador verifica nombres únicos, CRC del ZIP, SHA-256 de payloads, restauración temporal de cada ruta y catálogos de tablas. El verification.json externo incluye además hash y tamaño del archivo final. Verificar que su estado sea complete y que corresponda al ZIP que se está consultando.

Para verificar el SHA-256 externo en Windows:

```powershell
Get-FileHash -Algorithm SHA256 .\scientific-evidence.zip
```

En Linux:

```bash
sha256sum scientific-evidence.zip
```

En macOS:

```bash
shasum -a 256 scientific-evidence.zip
```

### 5.1. Restauración manual aislada

1. Crear un directorio independiente y vacío.
2. Comprobar el hash del ZIP contra su comprobante.
3. Leer workspace_map.json y verificar que todas las rutas sean relativas y permanezcan dentro del destino.
4. Copiar cada stored_path a su source_path bajo el destino.
5. Comprobar el campo sha256 de cada copia (identidad portable).
6. Revisar los catálogos de tablas y recuperar los CSV originales cuando corresponda.
7. Registrar las limitaciones y archivos no incluidos.

No utilizar una extracción indiscriminada de archivos no confiables ni sobrescribir un workspace activo. El flujo integrado ejecuta una restauración temporal de comprobación; no instala los resultados restaurados sobre el workspace productivo.

El éxito de esta comprobación no constituye reentrenamiento ni prueba paridad de inferencia de modelos omitidos. Los hashes originales sirven para identificar las entradas que deberán recuperarse de manera independiente.

## 6. Histórico privado y recuperación

El histórico conserva evidencia de campañas anteriores y material recuperado que no debe duplicarse en el archivo científico seleccionado. El procedimiento histórico y su mapa de recuperación tienen contratos propios. No asumir que todo archivo del histórico es publicable.

El script `scripts/maintenance/recovery/restore_scientific_evidence.py` verifica los miembros originales/ del respaldo frente a restore_map.json y no sobrescribe destinos en conflicto. Ejecutarlo sin --apply para diagnóstico:

```text
python scripts/maintenance/recovery/restore_scientific_evidence.py RUTA_RESPALDO.zip
```

Una vez identificados los destinos elegibles y autorizado el cambio, la opción --apply permite restaurar los archivos listos. No se aplica al scientific-evidence.zip portable, que tiene otro contrato. Conservar los hashes originales y las referencias de reconstrucción; no eliminar la única copia de una campaña por reducir peso.

Los scripts de package_recovered_history y saneamiento histórico se reservan a sus fases explícitas. Consultar --help y sus contratos antes de ejecutarlos; no usar un script de recuperación histórica como procedimiento de limpieza general.

## 7. Distribución del software

Desde un checkout aislado y con los defaults canónicos presentes:

```text
python -m pip install build
python -m build
```

Se generan wheel y sdist. La instalación del software no instala los pesos. Comprobar:

- Contenido y metadata del wheel/sdist, licencia y dependencias declaradas.
- Inclusión de defaults YAML/JSON y marca gráfica de portada.
- Ausencia de datasets, logs, pesos y archivos privados no destinados a distribución.
- Instalación en un entorno virtual fuera del checkout.
- Arranque, lectura de configuración y resolución del workspace.
- Instalación de un bundle confiable e inferencia compatible sin reentrenar.

No declarar un artefacto instalable únicamente porque la construcción terminó. La verificación de instalación fuera del checkout debe realizarse sobre el archivo realmente construido.

## 8. Bundle de modelos

### 8.1. Construcción local

```text
python -m lithiumscope.cli.distribution.candidate_admin bundle
```

El comando construye un manifest de publicación local y ZIP a partir de los artefactos activos verificables que resuelve el constructor. No empaqueta automáticamente los candidatos elegidos por la opción 3 → 6, pues esta última es una selección de evidencia científica, no activación de modelos.

El manifest conserva git_commits por modelo, mixed_training_commits, run IDs, hashes, metadata y tag sugerido. Los artefactos pueden provenir de entrenamientos diferentes; registrar cada origen sin falsear commits. El ZIP contiene release_manifest.json y los directorios de los artefactos seleccionados.

La salida se guarda bajo results/release_candidates/. Este comando no crea tags, no sube archivos ni publica releases. Revisar elegibilidad y contenido antes de cualquier publicación.

### 8.2. Instalación y verificación

La opción 4 consulta releases con assets compatibles. Los tags identifican código fuente y los archivos Source code automáticos de GitHub no contienen necesariamente modelos entrenados. El instalador busca assets con el sufijo configurado -artifacts.zip.

1. Seleccionar y confirmar el release.
2. Verificar descarga, digest publicado cuando existe y límites.
3. Comprobar extracción segura y manifest.
4. Comprobar integridad y deserialización compatible de ambos artefactos.
5. Instalar y actualizar el registro activo solo tras completar la transacción.
6. Verificar los dos run IDs y realizar una inferencia con entradas compatibles.

Para instalación local utilizar un ZIP oficial y SHA-256 confiable obtenido independientemente. No utilizar un hash calculado sobre un archivo de procedencia desconocida como prueba de confianza. Joblib/pickle requiere artefactos confiables.

### 8.3. Referencia histórica publicada

La documentación recuperada registra el release lithiumscope-training_20261106_111653_m0300, publicado el 14-11-2026, con M1 SVM (training_20261106_111653_m0300), M2 CatBoost (training_20260920_195933_m0300) y un PDF de demostración separado. Esta es una referencia histórica, no una verificación actual del último release remoto ni del registro activo local.

No confundir esta pareja con los candidatos finales de desarrollo seleccionados por el empaquetado científico actual.

## 9. Distribución de demostraciones

A partir de una demostración integrada existente y completa:

```text
python -m lithiumscope.distribution.demonstration_bundle --run RUN_ID
```

Sustituir RUN_ID por la identidad real de demostración. El comando resuelve los manifiestos de ambos propietarios, reconstruye la vista integrada verificada, exige report.pdf y genera un ZIP de demostración y su archivo .sha256 bajo results/release_candidates/.

Conserva las identidades de modelos, entradas y resultados y crea un release_manifest.json saneado. Revisar manualmente datos, paths, licencias y contenido antes de publicar. La demostración no activa modelos ni certifica independencia externa.

Si únicamente se necesita el PDF, localizar el documento de la ejecución y verificar su manifest. No reconstruir una demostración nueva para publicar un informe anterior.

## 10. Publicación y versionado

La publicación es una operación separada de la construcción de paquetes. Un tag de Git apunta a un commit de código; los pesos se distribuyen como assets, no como archivos agregados indiscriminadamente al historial. Los tags históricos se conservan; no modificarlos para cambiar documentación o métricas retrospectivamente.

Antes de publicar, comprobar la selección científica, elegibilidad, evidencia independiente exigida, procedencia de modelos, integridad, instalación e inferencia y alcance de la distribución. El comando administrativo promote permanece bloqueado en la implementación actual por el requisito de holdout independiente.

La activación de workflows de CI y la publicación definitiva se reservan para la etapa final autorizada. El mantenimiento local y la documentación no deben disparar esas acciones. Un commit de documentación no es un nuevo release científico.

## 11. Resolución de bloqueos

| Mensaje o situación | Comprobación |
|---|---|
| No completed scientific selection | Contratos finales de M1/M2 y metadata requerida. |
| Selected model hash mismatch | Identidad real del artefacto; recuperar original, no editar hash. |
| Frozen input changed | Dependencias de referencia de evaluación final. |
| Missing EDA | Evidencia descriptiva completa y compatible. |
| Prepared population hash differs | Identidad de manifest de preparación M2. |
| Workspace activo | Finalizar procesos propietarios; no eliminar marcadores para forzar. |
| Retirement candidate changed | Rehacer inventario; no reutilizar un plan desactualizado. |
| ZIP incompleto / restauración fallida | Revisar failure, comprobantes y retirada; no publicar. |
| Bundle sin activos | Instalar o identificar artefactos verificables; no promover arbitrariamente. |
| Demostración sin PDF | Verificar evidencia del run y reconstrucción compatible. |

El empaquetado es satisfactorio cuando los productos requeridos y las verificaciones corresponden al mismo conjunto de identidades. No asumir que el histórico está reproducido, el software certificado o los modelos promovidos solo porque existe un archivo comprimido.
