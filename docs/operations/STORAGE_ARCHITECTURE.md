# Organización aprobada del almacenamiento, logging, caché y CLI — 28/11/2026

Estado vigente: A/E1 ejecutada con alcance anterior, nueva auditoría pendiente; A/E2 limpieza de caché parcialmente validada; A/E3.1–E3.4 implementadas y revisión estática focalizada completada, pendientes de validación local. H3–H7 implementadas, sin ZIP real generado. B: refinamiento M1 implementado, ejecución bloqueada hasta revisar mantenimiento. No intervenir un checkout activo, workflows ni M2. E4 y E5 diferidas hasta cierre científico de ambos modelos. Las secciones cronológicas siguientes conservan el estado histórico de cada intervención.

## Caché

Raíz dinámica `.cache/` ignorada por Git, separada de .venv. Subdirectorios pytest/cache, pytest/temporary, ruff, python, matplotlib, test_logs. El runner oficial usa temporales por ejecución y los elimina al salir del contexto; JUnit, cobertura, resumen y logs oficiales permanecen en results/tests y logs/sessions. Pytest invocado directamente recibe un basetemp único dentro de .cache/pytest/temporary mediante tests/conftest.py, con limpieza al cerrar la configuración; un --basetemp explícito conserva prioridad. No depende de permisos del TEMP global de Windows ni comparte basetemp entre procesos. Se respetan variables de entorno explícitas en el arranque normal; el runner oficial aísla sus procesos. El prefijo Python afecta importaciones posteriores a la configuración; no garantiza que importaciones previas no creen __pycache__. La caché antigua no se elimina hasta revisar E1. .github y .venv no son caché desechable del flujo. %DST% y otros directorios no conocidos se protegen hasta identificar su contenido.

## Logs: conservar las sesiones

La raíz final debe contener sessions/, index.json y .gitkeep, no errores, preboot, prediction ni training paralelos. Los productores vigentes examinados ya escriben dentro de sessions. La captura local indica 158 sesiones, tres directorios vacíos y un preboot histórico; falta comprobarlos mediante inventario. E1 ahora reporta storage_diagnosis.json, incluyendo directorios vacíos, marcadores activos, dependencias detectadas y clasificación de raíz. No elimina nada. E2 revisará rutas antiguas, preservará archivo preboot si aporta evidencia y eliminará directorios vacíos autorizados. No mover sesiones completas por razones estéticas. Mantener identidades y trazabilidad, con el nuevo contrato interno aprobado.

Extender session.py, retention.py, operations.py, formatters.py y training.py; catalog.py y session_manifest.py son las únicas nuevas responsabilidades de logging para índice y manifiestos. El cierre normal y Ctrl+C deben liberar recursos, sellar estados y cerrar manejadores antes de limpiar temporales que les pertenezcan; no eliminar checkpoints, resultados, logs científicos ni sesiones activas. Retención ordinaria y de errores se conservará como criterio configurable; la política definitiva de sesiones reemplazadas exige inventario, referencias, respaldo y autorización. La limpieza profunda se realiza por la opción 3 → 6, no al cerrar la aplicación. Se incorpora mantenimiento de temporales propios, no limpieza histórica automática. La retención automática por antigüedad al iniciar queda suspendida hasta revisar el inventario E1; la función de retención se conserva para revisión E2.

## Results y Excel

Mantener results/model_1 y model_2, con eda/, runs/, fine_tuning/, experiments/, validation/ por identidad. Compartidos: predictions, tests, diagnostics, packaging, release_candidates. Las investigaciones antiguas generalization y scientific_simulations se clasifican con E1; no desplazar rutas congeladas. Manifiesto por ejecución, report.xlsx por operación, dashboard si corresponde, evidencia procesable, figuras y checkpoints necesarios. Consolidar hojas por responsabilidad (resumen, ranking, preparación, folds, OOF, parámetros, robustez, extremos, comparación, recursos e integridad), con columnas algorithm/variant_id/row_id/fold para datos compatibles. No perder valores ni formato fuente: CSV/JSON/SQLite/XML/JSONL y modelos pueden ser contratos científicos. Reusar excel_exporter.py y reporting/workbook.py, no duplicar exportadores. Proponer layout.py/manifests.py solo si responsabilidades no pertenecen a los módulos existentes. Mantener las firmas científicas congeladas y evaluar el alcance de sus dependencias antes de alterar identidades.

## CLI — arquitectura aprobada, migración incremental

Raíz: __init__.py, menu.py. Subpaquetes (con __init__.py):
- shared: display, prompts, file_picker, report_viewer.
- prediction: predict_command.
- training: train_command, fine_tuning_command.
- results: results_command, packaging_command.
- distribution: model_release_command, candidate_admin.
- diagnostics: scientific_lab_command, data_preparation_command, eda_console, eda_verification, model_comparison_command, m1_targeted_command, legacy_simulations (revisar uso antes de trasladar o retirar).

Conservar navegación 2 → 1/2 y 3 → 6 (flujo único). Actualizar imports de código, scripts, tests y documentación, incluidos entrypoints ejecutados por -m; no mantener shims muertos. Antes de mover, obtener búsqueda exhaustiva de dependencias del HEAD de trabajo; el conector de búsqueda devolvió cero referencias y no se dispone de checkout verificable en este entorno. No mover módulos a ciegas. Límites 300 líneas y 20 módulos Python directos por carpeta.

## Migración y empaquetado

E2 limpieza solo tras revisar inventario; E3 migración temporal de logs y resultados, consolidación de tablas, sanitización y comprobación de referencias/hashes; preservar originales y contratos, retirar herramientas temporales al completar. La estructura operativa queda lista para M1/M2. E4/E5 solo en cierre integral, con ambos modelos seleccionados y verificados:
- artifacts.zip: instalable existente.
- scientific-evidence.zip: por modelo, 01_data, 02_eda, 03_training, 04_fine_tuning, 05_validation; incluir logs pertinentes junto con cada etapa, software, integración, documentación, índice y checksums.
- development-history.zip: archivo extraordinario de antecedentes, investigaciones, descartes, recuperación y decisiones. Releases posteriores referencian este paquete por versión/hash, no lo duplican si sigue disponible y verificable.
No publicar rutas privadas, secretos ni datos sin derechos. No eliminar releases anteriores sin decisión explícita.

## Próximo paso

Completar entrenamiento actual y conservar sus evidencias. Cambiar a la rama de trabajo, validar software (opción 5), ejecutar 3 → 6 y revisar inventario real. Continuar en iteraciones pequeñas: E2, E3, cierre M1 y M2; después E4/E5. No se han ejecutado pruebas locales de esta ampliación.


## A/E3.3 — layout de logs aprobado e implementación inicial

```text
logs/
├── sessions/<session_id>/
│   ├── session.json
│   ├── session.log
│   ├── errors.log (si hay errores)
│   ├── operations/<operation_id>/
│   │   ├── operation.json
│   │   ├── operation.log
│   │   └── resources.jsonl (si hay monitorización)
│   └── maintenance.json (cierre de aplicación)
└── index.json
```

Operaciones de entrenamiento conservan además console.log, status.json y runs.json (si hay ejecuciones), y un vínculo de identidad entre operación padre y competiciones. Workers y procesos de tests mantienen subdirectorios aislados; preboot y runner oficial aún requieren adaptación al layout común, sin perder sus evidencias. El índice es reconstruible, con escritura atómica y exclusión entre escritores; un lock huérfano puede dejarlo desactualizado y requiere revisión. El estado closed no implica éxito científico. Se cambia el campo file de logging a referencia portable; mensajes libres y tracebacks siguen sujetos a diagnóstico de privacidad. El cierre de la aplicación registra maintenance.json y limpia exclusivamente temporales registrados por el proceso actual, incluidos los nuevos temporales de descarga de releases; no limpia cachés históricas, sesiones ni resultados. E1/E2 siguen pendientes de inventario y autorización, E3.3 parcialmente implementada y sin pruebas locales. La migración de logs antiguos queda pendiente.


### Primera iteración de CLI

Los dos comandos nuevos de esta rama se han trasladado a cli/training/fine_tuning_command.py y cli/results/packaging_command.py, actualizando sus consumidores identificados y pruebas. Se registran las rutas retiradas en el catálogo de reubicación y se extiende la auditoría de imports a CLI. Sin shims. La raíz reduce de 20 a 18 módulos Python directos. Para los 17 comandos/utilidades históricos se requiere búsqueda exhaustiva de consumidores en un checkout (el índice GitHub no devolvió referencias fiables). No se han trasladado todavía. Preboot y la validación oficial generan operaciones bajo sessions/<session_id>/operations; preservan preboot_report.json, progreso, eventos, resultados de tests, preflight y cobertura. Pendiente validación local y ajustes de integración. E1/E2 pendientes de inventario y no se ejecuta limpieza histórica.


### A/E3.5 — primera consolidación de Excel

El exportador común escribe de forma atómica, valida nombres y límites Excel, conserva el archivo previo si falla y permite índice de hojas opcional. El escritor de predicción delega manteniendo sus seis nombres de hojas. El reporte M1 conserva model_1_results.xlsx y sus tablas generales/baselines; unifica folds, predictions, robustness y final_parameters por variant_id/base_algorithm, con índice. No modifica CSV/JSON/OOF/checkpoints ni selección científica; no regenera evidencias congeladas ni autoriza entrenamiento. La migración de históricos y la consolidación de formatos adicionales quedan pendientes de E1/E2. El alcance amplio de firmas científicas/EDA sigue siendo un riesgo a revisar antes de ejecutar nuevas competencias. Pruebas focalizadas escritas, pendientes de ejecución local. Sin acceso a checkout completo ni equipo remoto; reorganización CLI histórica pendiente de inventario de imports.


El diagnóstico 3 → 6 también genera cli_references.json: referencias estáticas a módulos de la raíz CLI, importaciones relativas/absolutas y referencias literales, con archivo y línea. No ejecuta código ni migra módulos; las referencias dinámicas requieren revisión. Se retirará la responsabilidad temporal cuando la reorganización esté validada; la comprobación de imports retirados permanece.


A/E1.3: la prueba focalizada posterior al commit 237171a dio 8 aprobados y 2 errores de setup por WinError 5 en TEMP de Windows; no llegó a ejecutar el test corregido. Se aísla pytest directo en caché local; pendiente revalidación.


### E3.1 — vista previa de importación histórica

El inventario 20261128T195633Z_d1caf7ec confirma 84 archivos de .test_logs, 10 fixtures de .pytest_tmp y un archivo logs/preboot. La opción 6 propone conjuntos indivisibles por contenedor pid histórico, archivo preboot o caso de prueba, comprobando inventario, SHA-256, pertenencia completa, Git, referencias externas, entradas de preflight, marcadores y colisiones. Destino propuesto de logs: logs/sessions/imported_<hash>/original/<ruta original>; el contenedor de importación no equivale a una sesión original y requiere manifiesto de procedencia antes de materializar. Fixtures quedan en revisión, con destino orientativo results/tests/historical_fixtures; no se copian automáticamente. No se borran ni copian originales en esta iteración. El grupo con .active.json queda bloqueado independientemente de antigüedad; conciliación de PID pendiente. La vista previa queda en results/packaging/migrations/log_preview_<id>/plan.json. Validación local pendiente, sin empaquetado ni entrenamiento.


### E3.1 — copia histórica verificada

La opción 6 ofrece COPIAR LOGS tras la vista previa. Se vuelve a construir el conjunto elegible desde el inventario sellado, se comprueban actividad local y pertenencia completa, y se crean destinos sin sobrescritura. Cada archivo se comprueba antes/después en origen y destino; journal exclusivo, manifiesto por grupo con hashes y mapa de origen, session.json con estado imported_historical, índice reconstruido y comprobante. La retención por antigüedad protege los contenedores imported_. Los marcadores se diagnostican por PID e identidad de inicio (ausente, reutilizado, activo o no comprobable), pero no se quitan automáticamente ni se desbloquea el grupo. Los fixtures siguen en revisión. Esta iteración es copia, no traslado definitivo: para retirar originales se necesita comprobar referencias con auditoría posterior y diseñar resolución de rutas históricas; confirmación separada pendiente. No se ejecutaron pruebas locales ni se modificaron archivos locales. Empaquetado y fine-tuning aplazados.


### E3.1 — revisión posterior de originales

La auditoría reconoce rutas de .test_logs y .pytest_tmp. La opción 6 revisa importaciones anteriores presentes en el inventario actual: origen completo, destino sellado, mapa exacto, SHA-256 de cada copia, Git, marcadores y referencias detectadas. La procedencia del manifiesto de importación no se confunde con una dependencia operativa, pero los vínculos desde payloads copiados sí se conservan como bloqueadores. Plan log_retirement_<id>/plan.json solo de revisión; ninguna retirada automática, aún falta verificar rutas dinámicas/consumidores y aprobar los originales concretos. Copias nuevas se revisarán en un inventario posterior. El respaldo privado del material recuperado es una excepción aprobada al aplazamiento de E4/E5; no modifica la política de retención de evidencias operativas.


### E3.2 — catálogo lógico y contrato de rutas de resultados

Auditoría audit_20261128T195633Z_d1caf7ec: 4213 archivos results (746138297 bytes); generalization y scientific_simulations contienen 1905 archivos (382142252 bytes) y 110 referencias entrantes desde otras áreas. Los conjuntos conservan rutas físicas y reciben identidad lógica por modelo/área/ejecución en results_layout.json del inventario. No son alias ni destinos autorizados. Conjuntos históricos y desconocidos quedan protegidos; las rutas congeladas no se trasladan por estética. Se centraliza el contrato model_result_root para creación de RunContext, catálogo y navegador sin cambiar rutas efectivas; no cambia algoritmos ni configura M2. Siguiente: revisión de productores y consumidores de estudios, migración solo de grupos elegibles, conservación de contratos, verificación integral. No se ejecutaron pruebas locales.


### E3.1 — retirada autorizada de logs ya importados

La opción 6 incorpora RETIRAR LOGS COPIADOS, solo para conjuntos previamente sellados y revisados mediante inventario posterior. Revalida el plan, escanea referencias actuales y literales de productores, Git, actividad, origen y copia antes de cada retirada. Solo .test_logs/pid_<id> y preboot histórico ya copiados; fixtures, marcadores y datos científicos fuera de alcance. Journal fsync, comprobante y revalidación de copias y entradas críticas; rmdir solo de directorios vacíos. Las identidades de origen del manifiesto importado se conservan como procedencia y no se cuentan como dependencias operativas. El análisis estático no garantiza ausencia de consumidores dinámicos; requiere confirmación explícita. No se ejecutó en local. Importaciones recién creadas requieren auditoría posterior, no se retiran en la misma pasada.


### E3.2 — traslado físico de conjuntos autónomos

La opción 6 prepara result_relocation_<id>/plan.json solo para grupos históricos identificados por el catálogo lógico. Excluye grupos con vínculos externos entrantes/salientes, referencias de productores/consumidores (incluye nombre de área), entradas protegidas, archivos Git, formatos opacos, privacidad, marcadores, colisiones y hashes no verificables. REORGANIZAR RESULTADOS autoriza únicamente el conjunto de candidatos mostrado; reescaneo y plan equivalente antes de actuar, rename de directorio completo en el mismo filesystem, journal y verificación de hashes, rollback del grupo si falla la comprobación inmediata. No se sobrescribe ni elimina evidencia científica; no se cambia el contenido ni los contratos relativos internos. El análisis dinámico no es exhaustivo y puede dejar cero candidatos, lo cual es una protección, no un fallo. Pendiente validar localmente. Fixtures históricos y verificación integral en bloques separados.


### E3.2 — fixtures históricos

ARCHIVAR FIXTURES tras plan explícito: conserva conjuntos completos de .pytest_tmp/test_* en results/tests/historical_fixtures/fixture_<id>/original/<ruta>. Sin borrar contenido, solo traslado de directorio en el mismo sistema de archivos, hashes antes/después, journal, manifiesto de procedencia y protección Git/entradas/preflight/marcadores/referencias entrantes. Es archivo privado no operativo, no se incluye en paquetes publicables; los manifiestos internos se preservan como historia, no se afirma que sean reutilizables como fixtures vivos. Los grupos ambiguos quedan en origen. Los módulos de mantenimiento y sus dos pruebas de reubicación se excluyen de la búsqueda de consumidores científicos para evitar autorreferencias artificiales. Pruebas locales pendientes.


### E3.4 — verificación posterior a la opción 6

Etapa 5 compara inventario posterior con el inventario inicial sellado, revalida comprobantes y sus planes, copias/traslados, todos los archivos estables verificables de datos, modelos, results, configuración, código, documentos y temporales históricos relevantes, y entradas críticas del preflight. Reporta cambios/desapariciones, ausencias nuevas frente a históricas, registros problemáticos y archivos sin hash. Se conserva la naturaleza mutable de logs de ejecución/caché. Estado blocked ante cambios inesperados, nuevas ausencias, incidencias, Git no verificable o comprobante no completo; partial por ausencias antiguas o límites de inventario. El informe closure_<id>/verification.json no autoriza automáticamente fine-tuning, publicación ni empaquetado final. Validación local aún pendiente; si se interrumpe una operación se requiere revisar su journal antes de continuar.


### E3.3 — productores de EDA y workbook M2

Los nuevos EDA de M1/M2 usan model_result_root para el destino canónico y source_reference para la fuente: ruta relativa al workspace cuando existe dentro de él, o source_path null con nombre descriptivo y scope external si está fuera. El hash de contenido se conserva. No se modifican manifiestos EDA congelados ni se regeneran ejecuciones anteriores. El workbook M2 mantiene ranking/baseline y comparaciones científicas, agrupa folds y predicciones por algorithm y row_position con índice de hojas; no cambia probabilidades, etiquetas, umbral de visualización 0.5 ni CSV originales. Las firmas de nuevas ejecuciones pueden cambiar por modificaciones de código; el preflight de referencia sigue verificando la evidencia congelada por su firma registrada. Pendiente auditoría de productores adicionales y validación local; no se ejecutó entrenamiento ni pruebas.


### Control de estructura de E3.3

Se corrige exceso de módulos directos en results/packaging, tests/reliability/persistence y tests/scientific/evaluation. El trabajo histórico se separa como subpaquete history, y las pruebas se clasifican en responsabilidades storage y refinement dentro de las categorías existentes, respetando la profundidad de scripts/test_reporting/architecture.py. Se actualizan referencias explícitas de los catálogos canónicos cuando corresponde. Sin shims; no se ejecutaron pruebas.


### Cierre de revisión estática focalizada de E3

Se revisaron productores de EDA M1/M2, manifiestos de EDA, workbook compartido, sesiones/operaciones y reporte de preboot, así como inventario y consumidores de reubicación. Se incorporan archivos operativos directos de la raíz, incluyendo main.py y scripts de lanzamiento; no se incluye automáticamente .env. El análisis estático no cubre todas las rutas dinámicas ni contenido externo.

Las operaciones de copia, retirada y traslado revalidan pertenencia completa antes de actuar, protección Git cuando corresponde y hashes de destino. La verificación de cierre rechaza comprobantes incompletos, inconsistentes y no ligados al inventario; detecta adiciones estables inesperadas y no declara completo un flujo interrumpido. Un rollback inmediato es best-effort, no una transacción durable frente a terminación abrupta.

El árbol Git del bloque 912519d contiene 330 módulos test_*.py, 18 módulos directos de storage, ninguna carpeta src/tests con más de 20 módulos Python directos, ningún nombre test_*.py duplicado y ninguna profundidad incorrecta. Los módulos modificados fueron comprobados por conteo estático de líneas; el comprobador global, Ruff y pytest quedan pendientes. CI mantiene push exclusivo a main; commits de trabajo con [skip ci]. No se ejecutaron entrenamientos, migraciones ni empaquetado real.

### Diagnosticos locales: distribucion por responsabilidad

Los diagnosticos compartidos se clasifican en results/diagnostics/software, resources, inference y training. Los diagnosticos exclusivos pertenecen a results/model_1/diagnostics o results/model_2/diagnostics; el EDA de linaje queda bajo results/model_1/eda/coordinate_lineage. Las importaciones pertenecen a results/packaging/imports y los logs de consola a logs/sessions. Salud y desarrollo publican atomicamente latest; un error se registra en last_failed sin sustituir el informe vigente. Las rutas originales en documentos historicos conservan su procedencia; el mapeo y hashes constan en results/packaging/migrations/diagnostics_reorganization_b3a0d54e0211483190c59930e9bf7e45/receipt.json. Las auditorias cientificas con --output explicito deben usar su destino canonico y no sobrescribir evidencia congelada automaticamente. No se modifican metricas ni se ejecutan ajustes durante la migracion.

### Evaluacion de candidatos entrenados

Las comparaciones de candidatos se guardan por modelo bajo results/model_1/validation/candidates o results/model_2/validation/candidates, con un manifiesto evaluation.json y predicciones por ejecucion. No se crean carpetas sin candidatos evaluables. El coordinador CLI candidate_admin evaluate permite --model model_1 o --model model_2; sin seleccion evalua ambos de forma separada. La demostracion sigue siendo comparativa y no autoriza promocion. release_candidates conserva exclusivamente la responsabilidad de empaquetado/publicacion conjunta. Los candidatos de datos (candidate_audit, candidate_eda) no se modifican en esta intervencion.

### Retencion local de resultados M1

Se conserva la ultima EDA completa por cohorte y fuente, junto con ejecuciones anteriores referenciadas por entrenamiento, preparacion, auditorias o contratos. Los indices derivados del EDA M1 se ubican en results/model_1/eda/index. Los intentos fallidos y catalogos parciales se retiran solo si hay sustituto verificado y no hay referencias activas. Los resultados de fine-tuning y las referencias congeladas no se modifican. La auditoria de candidatos de datos se genera en results/model_1/experiments/data_sources/screening.

### Predicciones por modelo

Cada prediccion se publica en results/model_1/predictions/<run_id> o results/model_2/predictions/<run_id>. La ejecucion integrada comparte run_id, con evidencia conjunta unica en joint del M1; ambos manifiestos identifican el par. El informe y bundle reconstruyen una vista temporal verificada. La demostracion es un modo. El cache espectral M2 se guarda en .cache/model_2/spectral_v4. Las rutas de archivos historicos externos permanecen como contratos de lectura explicitos.

### Arquitectura M1: fuentes y preparacion

- results/model_1/candidate_eda -> results/model_1/experiments/data_sources/profiles
- results/model_1/source_catalog -> results/model_1/experiments/data_sources/catalog
- results/model_1/expansion -> results/model_1/experiments/expansion
- results/model_1/final_data_preparation -> results/model_1/data_preparation/preparation
- results/model_1/final_treatment_evaluation -> results/model_1/data_preparation/evaluation
- results/model_1/final_data_closure -> results/model_1/data_preparation/closure

Los manifiestos congelados conservan su identidad logica y se resuelven a la ubicacion canonica. La verificacion acepta exclusivamente los hashes originales o la revision exacta de rutas. No se crean carpetas legacy ni se modifican metricas.

### Verificacion EDA y preparacion por modelo

Cada modelo publica sus informes en eda/verification o data_preparation/verification; la verificacion combinada historica se guarda en data_preparation/verification/combined. Se mantiene latest_complete y, cuando corresponde, latest_incomplete sin sobreescribir el informe completo. Una nueva ejecucion completa retira el informe incompleto anterior. El menu coordinador muestra cada ruta. No se crea results/eda_verification.

### Estudios de generalizacion por responsabilidad

Los productores y consumidores utilizan el espacio experiments del modelo propietario. Se mantienen las identidades de estudios y los manifiestos congelados. El mapa de ubicaciones canonicas esta en results/organization/relocations.py. No se crea una raiz results/generalization. Las ejecuciones comparables se retiran solo previa comprobacion de sustitucion y dependencias.

### Simulaciones: evidencia espectral M2

- results/scientific_simulations/m2_rededge_v4_20261113 -> results/model_2/experiments/representation/rededge_v4
- results/scientific_simulations/sentinel_methodology_20261112 -> results/model_2/experiments/representation/sentinel_methodology
- results/scientific_simulations/m2_phase_a_20261111 -> results/model_2/diagnostics/training/phase_a
- results/scientific_simulations/m2_phase_d_20261112 -> results/model_2/validation/external/physical_labels

Los parches y metadatos originales se conservan byte a byte; no se clasifican como cache descartable. Los manifiestos congelados conservan sus referencias historicas.

### Simulaciones: evidencia integrada y validacion externa

- results/scientific_simulations/academic_evidence -> results/experiments/integrated/academic_evidence
- results/scientific_simulations/final_scope_closure -> results/experiments/integrated/scope_closure
- results/scientific_simulations/external_geochemistry_audit -> results/model_2/validation/external/geochemistry
- results/scientific_simulations/leakage_safe_m2 -> results/model_2/validation/leakage_control

Los 17 archivos previamente rastreados mantienen su visibilidad mediante excepciones exactas de .gitignore; no se ha modificado el indice de Git.

### Comparaciones, robustez y tratamientos

La ejecucion de ambos modelos utiliza un identificador comun y manifiestos independientes en validation/version_comparisons y experiments/robustness. Los informes de tratamientos apuntan a los archivos originales por ruta relativa y SHA256, sin copiar tablas. Los registros parciales no sustituyen la ultima verificacion completa.

Los destinos de campanas historicas no disponibles tambien se actualizaron, sin recrear datos ni ejecutar adquisiciones. La campana integrada vnext conserva su jerarquia bajo experiments/integrated/vnext_20261106. No se garantiza disponibilidad de sus insumos archivados.

### Resultados de tests y retencion

Los resultados de la suite completa se guardan en results/tests/validation/runs y los focalizados en results/tests/focused/runs. Los indices no duplican evidencia. Los resultados se vinculan con su sesion y huella del codigo local; un pytest aprobado no implica una validacion integral aprobada. Los resultados previos sustituidos se retiran con recibos de resumen y hashes, manteniendo los logs. Las referencias activas protegen la evidencia. Baseline y historical_fixtures permanecen sellados mientras subsista su contexto historico.

### Estado vigente después de la reorganización local (d76e6e9)

La arquitectura física de results y logs se migró y publicó el código correspondiente; se conservaron 102 entradas críticas verificadas y los manifiestos congelados. Las últimas comprobaciones focalizadas previas al push aprobaron 44 pruebas, no una suite integral. Pendientes: nueva validación integral, diagnóstico de opción 6 y preflight M1 sin fits. Histórico ampliado privado manual iniciado, cierre/recibo sin confirmar; no retirar originales ni código temporal de recuperación hasta comprobarlo. E4/E5 no se habilitan. Ver la actualización vigente de EVIDENCE_LIFECYCLE.md y PLAN_CIERRE_INTEGRAL.md; las descripciones cronológicas anteriores no son el estado actual.

## CLI - reorganizacion completada (02/12/2026)

La raiz de src/lithiumscope/cli contiene exclusivamente __init__.py y menu.py.
Los seis subpaquetes son shared, prediction, training, results, distribution y
diagnostics. Se preservan las opciones 1-5 y 0, sus submenus y las operaciones.
training/training_summary.py contiene la presentacion compartida de entrenamiento
y fine-tuning. La recopilacion y publicacion de evidencia EDA reside en
src/lithiumscope/results/eda_verification.py; el flujo cientifico no importa CLI.
Las rutas historicas de los comandos permanecen documentadas en las secciones
fechadas, pero las rutas vigentes para ejecucion directa son:

- python -m lithiumscope.cli.distribution.candidate_admin bundle
- python -m lithiumscope.cli.distribution.candidate_admin evaluate
- python -m lithiumscope.cli.distribution.candidate_admin promote --confirm (bloqueado segun contrato vigente)
- python -m lithiumscope.cli.diagnostics.simulations_command
- python -m lithiumscope.cli.training.refinement_summary

No se mantienen modulos puente para las rutas retiradas. El inventario de
referencias CLI reconoce los subpaquetes; el catalogo de reubicaciones registra
las nuevas ubicaciones. No se cambian algoritmos, modelos, datos ni releases.



### Responsabilidades del codigo fuente

Los resultados EDA pertenecen a cada modelo; no se introduce un paquete duplicado de analisis en Results. Los modelos conservan sus pipelines, estadisticas y revisiones particulares. Core concentra la identidad reproducible del EDA (`core/reproducibility/eda_identity.py`) y los contratos cientificos de folds (`core/scientific/evaluation/fold_profiles.py`). Reporting genera las figuras descriptivas (`reporting/figures/eda_profiles.py`) y el dashboard HTML (`reporting/exports/dashboard.py`). Experiments coordina el EDA y la preparacion y recopila sus evidencias; Results conserva exclusivamente sus operaciones de almacenamiento, integridad, exportacion y cache. La clave del cache se calcula en el coordinador y se comprueba de nuevo antes de indexar una ejecucion.

La construccion del paquete distribuible de modelos reside en `distribution/model_bundle.py`; la seleccion de entradas no importa de vuelta al orquestador. `results/packaging/release/` conserva el empaquetado de evidencias cientificas, que es un proceso diferente. El almacenamiento de predicciones y la retencion de validaciones de software permanecen en Results. Los modulos puente de GEOROC se retiran en favor de sus implementaciones canonicas en Tools y Datasets.

Las firmas nuevas incorporan las ubicaciones canonicas actualizadas; los manifiestos historicos no se reescriben ni se eliminan. Una evidencia EDA anterior puede requerir regeneracion para entrar en el cache actual.



### Organizacion interna de Packaging y fine-tuning M1

Packaging mantiene la responsabilidad de conservar, verificar y empaquetar evidencias locales. El inventario y las revisiones quedan en `results/packaging/review/`, las migraciones y retiros verificados de logs en `results/packaging/logs/` y la limpieza regenerable y reparacion operacional en `results/packaging/maintenance/`. Se conservan `history/` y `release/` como flujos independientes. Las guardas comunes de auditoria se concentran en `review/audit.py`; la politica compartida de rutas seguras permanece en `cache_policy.py`. Las rutas fisicas de las evidencias no cambian.

M1 mantiene el pipeline de fine-tuning como unico orquestador de su campana. Sus contratos quedan en `configuration/`, sus referencias y preflight en `reference_inputs/`, la optimizacion y evaluacion externa por fold en `execution/`, y la comparacion, robustez, nominacion y publicacion de evidencia en `outcomes/`. Se conservan `academic/`, `diagnostics/` y `extrapolation/`; las guardas de rutas residen en `storage_layout.py`. No se alteran hiperparametros, objetivos, particiones ni criterios de promocion.

Distribution concentra la transaccion de instalacion en `installer.py`, con validacion de bundles en `bundle_validation.py`. El evaluador de candidatos coordina la comparacion en `evaluation/candidates/evaluator.py` y publica su evidencia en `publication.py`. Runtime conserva `preboot.py` como orquestador y separa los chequeos y el contrato/reporte en `preboot_checks.py` y `preboot_report.py`. Ninguno de estos colaboradores requiere importar de vuelta a su orquestador.
