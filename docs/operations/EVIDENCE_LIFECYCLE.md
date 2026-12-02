# Ciclo de vida de evidencias y empaquetado

Diseño aprobado y aclarado: menú 3 → 6 ejecuta un único flujo secuencial, sin submenú. Actualmente solo se ejecuta la primera etapa (diagnóstico local). En futuras iteraciones se ampliará el mismo flujo con E2 limpieza controlada y E3 organización de evidencias y productores de logs/resultados. Al cerrar E3 se pausa la ampliación hasta que M1 y M2 estén definitivamente seleccionados y validados. Solo en el cierre integral se incorporan E4 empaquetado definitivo (evidencia final e histórica) y E5 verificación de paquetes. No se añadirán opciones separadas. Las operaciones posteriores requieren revisar el inventario, aprobar la política y aplicar las guardas correspondientes. No mover ni borrar archivos, no publicar releases, no iniciar fits.

## Arquitectura prevista

`results/packaging/`: inventory.py (descubrir archivos); provenance.py (relaciones y hashes); classification.py (relevancia); retention.py (plan); cleanup.py (aplicar plan sellado y autorizado); bundles.py (ZIP); verification.py (integridad/restauración); __init__.py. CLI packaging_command.py delega. Reusar core/paths, core/hashing, core/logging/retention, results/evidence, atomic_exports, release y distribution. No duplicar el instalador ni cambiar el bundle existente. Mantener límites 300 líneas/20 módulos.

Inventario dinámico: data/raw, interim, processed; models; results (runs, eda, generalization, simulations, tests, release_candidates); logs/sessions; docs, config. Reconstruir vínculos run_id, session_id, rutas, hashes, manifest, active_models, restore_map y registros históricos; identificar ausentes y conflictos. Conservar versiones finales, evidencia que fundamenta decisiones, negativos científicos relevantes, dependencias activas y recuperadas, archivos tracked y desconocidos. No borrar por antigüedad ni solo por igualdad de hash (las rutas pueden ser contractuales). Los datos de terceros se inventarían pero no se redistribuyen automáticamente.

## Política

Última ejecución integral válida de tests y la más reciente aunque haya fallado; proteger perfiles no equivalentes, ejecuciones activas, referencias históricas y registros vinculados. Los resultados obsoletos pueden proponerse para limpieza, no los módulos fuente tests/. No borrar resultados parciales/resumibles, pesos activos, datos fuente ni checkpoints necesarios. Antes de borrar: plan explícito con hashes, respaldo verificado, revalidación de identidad y actividad, autorización y comprobación posterior. Ante incertidumbre, conservar. La limpieza de releases remotos no está autorizada.

## Diagnóstico inicial

results/packaging/audits/<audit_id>/ con manifest.json, inventory.csv, dependencies.json, duplicates.csv, missing_artifacts.csv, retention_plan.json, cleanup_plan.json, audit_report.md. El informe identifica alcance, cobertura de hashes, estado de lectura y límites; no es una autorización de borrado. Rutas relativas a PROJECT_ROOT y soporte de LITHIUMSCOPE_HOME. No escanear fuera de raíz ni seguir enlaces/reparse points. No publicar logs privados.

## Paquetes futuros

- *-artifacts.zip: bundle instalable M1/M2 y contrato de opción 4, sin cambiarlo.
- *-scientific-evidence.zip: procedencia y preparación reproducible de datos, EDA, entrenamiento, fine-tuning, validación científica, demostración y decisiones en docs/. Excluye datasets, matrices, pesos, código fuente y auditorías generales del software.
- *-development-history.zip: investigaciones, descartes, procedencia histórica, recuperados, releases anteriores y decisiones.

Cada ZIP: manifiesto, inventario, hashes SHA256, procedencia, commit, run_id y comprobación de restauración. Separar paquete público de backup privado, filtrar secretos y derechos de datos, preservar hashes originales; las copias sanitizadas tienen identidad propia. No eliminar releases anteriores antes de verificar recuperación. La nueva generación de logs se diseña después del inventario y limpieza, sin migrar nada durante el diagnóstico.


## Primera implementación

Menú 3 → 6 habilitado. Inventario, procedencia, clasificación y publicación de auditoría implementados. Hash de archivos de hasta 64 MiB por defecto; los mayores, enlaces y archivos cambiantes quedan protegidos y se reportan como no verificados. Registros JSON hasta 16 MiB, enlaces por ruta, identidad y hash, mapa de recuperación explícito. No es un grafo exhaustivo (rutas dinámicas, referencias fuera del checkout y formatos no interpretados quedan para revisión); no se borra nada. Los resultados de tests solo pueden proponerse para revisión si el perfil integral con cobertura es compatible, existe una validación exitosa más reciente y los archivos no están protegidos. Las etapas posteriores aún no se ejecutan ni se ofrecen como opciones. Ejecutar solo después de terminar la competencia actual y cambiar a feat/m1-fine-tuning; entregar la carpeta completa de auditoría y consola. No se han ejecutado todavía las pruebas locales de este cambio.


## Portabilidad y privacidad — preparación de fase 6

Los nuevos registros operativos deben almacenar rutas relativas POSIX al workspace y resolverlas mediante core/paths.py. Las rutas absolutas de ejecución no son por sí mismas un defecto; no se deben publicar. Los registros de sesión/training run, el contexto y referencias de candidato M1 usan rutas portables en los nuevos flujos. No modificar retrospectivamente los manifiestos congelados, hashes de preparación, configuración canónica ni modelos. Aún hay productores por revisar (dataset manifests, logs libres, recursos/runtime, otros flujos), y las pruebas locales están pendientes.

El diagnóstico 3 → 6 genera privacy_findings.csv y privacy_summary.json: detección heurística de Windows, Unix/WSL, UNC, file URI, identificadores y posibles secretos, sin repetir valores encontrados. Inspección textual hasta 16 MiB y archivos ZIP/OOXML con límite de contenido descomprimido; PDF solo si pypdf disponible, parcialmente; binarios opacos y archivos no leídos quedan sin verificar. No deserializar joblib/pickle. Los informes son privados hasta revisión. No equivale a certificación de publicación. La prueba de arquitectura inspecciona literales de rutas privadas habituales y reubicación; no es búsqueda exhaustiva.

Script temporal scripts/sanitize_historical_evidence.py: usar solo después de diagnóstico y revisión de un CSV de selección con path, sha256, hash_state. Vista previa por defecto; --apply crea derivados independientes en results/packaging/migrations, nunca cambia originales. --old-root acepta raíces históricas explícitas. Los hashes de originales y copias se registran; no cambia los contratos hash internos ni certifica restauración. Las rutas desconocidas, binarios y hallazgos restantes requieren revisión manual. No ejecutar automáticamente ni borrar el script hasta completar y verificar la migración. El futuro empaquetado público debe tener guardas de privacidad y coherencia de manifiestos; la limpieza de históricos y publicación siguen bloqueadas.

El inventario incluye también src/ y scripts/ para localizar literales privados, además de config/. Excluye auditorías, migraciones previas y cachés Python. La detección de contenido es heurística: ejemplos, expresiones de detección y referencias externas legítimas requieren revisión. No se ejecuta ninguna limpieza de código ni se afirma ausencia de rutas privadas antes del inventario local.


## Dependencia del cierre integral

El empaquetado definitivo no pertenece al cierre de M1. E4/E5 permanecen diferidas hasta finalizar el refinamiento integral de M2 en una rama posterior y verificar ambos modelos. La infraestructura de E1–E3 se reutiliza durante todo el trabajo. Consultar [plan vigente de cierre integral](../scientific/continuity/2026-11-26/PLAN_CIERRE_INTEGRAL.md). Estado actual: E1 implementada, pendiente validación y diagnóstico local; E2 y E3 pendientes; E4/E5 bloqueadas por cierre de ambos modelos.


## Organización aprobada de almacenamiento

Ver [STORAGE_ARCHITECTURE.md](STORAGE_ARCHITECTURE.md). Diagnóstico ampliado a cachés, raíces desconocidas y logs obsoletos; storage_diagnosis.json registra directorios vacíos y sesiones. Centralización inicial de caché implementada. Se conserva el sistema interno de sesiones; limpieza E2 y migración E3 pendientes del inventario. CLI se reorganizará por responsabilidades tras comprobar dependencias. No se ha cambiado la estructura científica de resultados ni generado paquetes definitivos.


## E2.1 — limpieza de caché regenerable

Opción 3 → 6: auditoría nueva, plan inmutable en results/packaging/migrations/cache_<id>/plan.json, vista previa y confirmación literal LIMPIAR CACHE. Solo bytecode Python en rutas reconocidas, archivos conocidos de pytest y caché Ruff. Se excluyen temporales ambiguos, logs, results científicos, modelos, datos y duplicados no clasificados. Se comprueban Git, vínculos, hashes, tamaño, mtime, enlaces/junctions y hardlinks. El preflight M1 más reciente se verifica antes y después; todos los preflights inventariados protegen sus entradas. Se añade inputs/preflight.json al descubrimiento de dependencias. Se comprueba actividad local de otros runtimes y procesos hijos (best effort; cerrar procesos externos antes de confirmar). Journal de intención/resultado por archivo, receipt.json con estado y bytes; no reejecutar un plan, ni eliminar automáticamente directorios. La auditoría puede ser partial por referencias históricas ajenas a la allowlist. No se autoriza entrenamiento; E2.2 y E3 pendientes. Validación focalizada local pendiente.


### E2.1.1–E2.1.2: presentación y directorios residuales

La opción 6 limpia la pantalla interactiva, conserva salida redirigida, muestra etapas con Spinner y conteos reales (sin porcentaje inventado cuando no se conoce el total), MB, omitidos, duración y comprobante. La misma confirmación explícita incluye directorios previstos en el plan: raíces residuales conocidas y subdirectorios vacíos de cachés, en orden descendente de profundidad. Solo rmdir; nunca eliminación recursiva. Si aparece un archivo después de la vista previa, se conserva el directorio y queda registrado como omitido. Se preserva .cache y sus raíces canónicas, .github, logs/results y cualquier contenido no autorizado. Los directorios no vacíos de .pytest_tmp y .test_logs requieren revisión posterior. Empaquetado aplazado hasta finalizar ambos modelos. Fine-tuning bloqueado durante mantenimiento.


## E2.2 — semántica de dependencias (primer bloque)

Auditoría 20261128T195633Z_d1caf7ec: 11 hashes de salidas verificados, 10505 archivos, 2374 vínculos, 60 referencias pendientes, 565 grupos duplicados. Diagnóstico: 12 patrones GEOROC M1 con coincidencia directa en el inventario, 8 campos de identidad hash M1 con cuatro archivos existentes por SHA-256 (no nombres de archivo), 6 mensajes históricos de importaciones retiradas en summary de tests, 34 referencias de M2 sobre nueve rutas distintas. Se reconoce el patrón sin seguir enlaces, se resuelve metadata hash de los dos productores concretos conservando ausencia real, y se excluye únicamente el formato diagnóstico exacto de summaries de tests. Las rutas bajo effective_config se etiquetan como configuración y siguen pendientes si faltan; no se presume que sean opcionales ni se restauran datos arbitrariamente. scientific_folds.json acepta lista de objetos histórica sin modificar bytes; los dos registros reales requieren reauditoría. 565 grupos representan 147636070 bytes teóricos, no autorización de borrado. No se modifica ni elimina evidencia histórica. La consola traduce estados, desglosa ausencias y presenta duración total. Validación local pendiente. Limpieza de duplicados y reorganización siguen pendientes; sin empaquetado ni fine-tuning.


### E2.2 segundo bloque y clasificación E2.3

El inventario original contiene 34 referencias M2 a nueve rutas: 20 a las cinco rutas de expansión, 2 al plan prospectivo, 8 a salidas de adquisición (partial/failures), 4 a cohort_783. La configuración actual fija expansión y prospectiva desactivadas y 706 muestras congeladas; esto no demuestra disponibilidad histórica ni elimina las ausencias. dependency_review.json registra clasificación basada en configuración actual verificada y mantiene toda referencia pendiente. duplicate_review.json separa funciones de cada copia, referencias explícitas y coincidencias hash, con cero bytes autorizados; no se elimina evidencia por igualdad de contenido. Los 10 archivos .pytest_tmp (11066 bytes) son fixtures históricos a revisar; .test_logs tiene 84 archivos (714035 bytes) y un marcador activo a reconciliar. No se modifica código científico/configuración M2. Se requiere nueva auditoría local y revisión de productores antes de migrar o eliminar. Empaquetado y fine-tuning aplazados.


## Excepción aprobada: empaquetado privado del material recuperado

Se adelanta exclusivamente el respaldo histórico de material recuperado de releases anteriores, no E4/E5 definitivas. Script temporal `python -m scripts.package_recovered_history` (vista previa), `python -m scripts.package_recovered_history --apply` (ZIP). Por defecto usa los 14 registros explícitos de restore_map.json (rutas y SHA-256); cualquier ampliación requiere mapa de recuperación revisado mediante --map, no se deduce de antigüedad ni nombre del directorio. El ZIP contiene originales/<nombre>, restore_map.json y manifest.json, compatible con el restaurador existente. Se verifica cada miembro, no se sobrescriben originales, se registra SHA-256 del ZIP en receipt.json, salida results/packaging/historical/recovered_<id>/ excluida del inventario operativo para no contar las copias como duplicados nuevos. Archivo privado: preserva bytes y posibles rutas históricas; no autoriza distribución. Los datos activos y fuentes históricas utilizadas por el preflight permanecen disponibles en sus rutas actuales. No se empaquetan entrenamientos nuevos ni se autoriza retirar originales solo por el respaldo. Validación local pendiente.


### Corrección de alcance H1–H3 (previa al ZIP histórico)

La auditoría audit_20261128T195633Z_d1caf7ec verifica los 14 vínculos de restore_map.json: 11 archivos textuales sin hallazgos, 3 JSON con rutas Windows/posibles UNC e identificadores de equipo (run.json M1, run.json M2 y dataset_manifest.json M2). Los 14 son un alcance inicial explícito, no prueba de que todo el material de releases haya sido identificado. Se modifica el CLI temporal: `python -m scripts.package_recovered_history` ahora hace vista previa de portabilidad; `--apply` solo crea copias corregidas e informe en migrations/history_portable_<id>/, NO ZIP. `--old-root` admite raíces históricas explícitas. Rutas completas reconocidas pasan a relativas POSIX, identificadores del equipo se sustituyen por null (JSON) o vacío (CSV); campos científicos y hashes originales se preservan, las referencias ausentes y hallazgos restantes se registran. Rutas desconocidas, credenciales, claves duplicadas o formatos ambiguos bloquean la copia de ese archivo. El script no adivina raíces antiguas ni publica material. H4 organización, H5 reconciliación de contratos/hash entre derivados, H6 restauración y H7 ZIP quedan pendientes. La función anterior de respaldo privado requiere una autorización explícita de backup por código, no se ofrece en CLI. No editar originales congelados ni sus hashes; las nuevas identidades se distinguen de los originales. Validación local pendiente.


### H4–H5: organización y reconciliación de derivados

La selección inicial de 14 registros se clasifica en cinco conjuntos: dos runs M1/M2 históricos principales, run M2 de comparación, estudio Oasis M1 y metodología Sentinel M2. Se conserva cada ruta relativa dentro de workspace/ y se agrega índice por modelo/categoría/run; no se afirma que los conjuntos sean ejecuciones completas. `python -m scripts.package_recovered_history --organize <directorio_stage>` revisa una etapa H3 completa y sellada; con --apply materializa derivados separados en migrations/history_organized_<id>/. Revalida SHA original y de copia, reconcilia mapas explícitos outputs/artifacts/files/inputs y pares inequívocos ruta/hash, en orden de dependencia; no reemplaza hashes científicos por coincidencia global. Registra bloqueos por ciclos, conflictos, referencias ausentes y hashes no ligados a una ruta que coincidan con un derivado modificado. Dependencias externas verificadas no se incluyen automáticamente; la auditoría histórica detecta dos coincidencias hash hacia training_combined.csv M1. No se cambia ningún original. H5 aún debe ejecutarse y revisarse localmente, H6 restauración aislada y H7 ZIP siguen bloqueados. Reorganización operativa de results pendiente, se mantiene separación entre material de recuperación y nuevos experimentos.


### H6–H7: verificación de restauración y ZIP portable

`python -m scripts.package_recovered_history --finalize <history_organized_dir> --stage <history_portable_dir>` reconstruye H5 a partir del stage H3, valida identidad y hashes, bloqueos y privacidad, y ensaya restaurar los archivos seleccionados en una carpeta temporal aislada. Verifica los contratos internos mediante punteros JSON escapados; las dependencias externas se declaran por ruta relativa, con SHA-256 de archivos y existencia de directorios, sin incluir datos operativos ni afirmar reproducción científica completa. `--apply` crea development-history.zip en results/packaging/historical/portable_<id>/ con manifiesto, informe de organización, verificación y payload workspace/, y repite la restauración desde ZIP antes de publicar localmente el comprobante. Sin sobrescritura de originales, sin publicación remota ni borrado. El ZIP contiene únicamente derivados de la selección explícita y no es compatible como reemplazo byte a byte de los originales congelados. El backup crudo previo sigue fuera de CLI. Validación de implementación local pendiente; no se ha generado todavía ningún paquete histórico real. El empaquetado final de ambos modelos sigue aplazado.


### Organización de módulos temporales y tests

La preparación histórica reside en results/packaging/history/; no hay módulos puente. Las pruebas de mantenimiento se ubican en tests/reliability/storage y las de refinamiento M1 en tests/scientific/refinement. La estructura conserva exactamente dos niveles de responsabilidad bajo tests y nombres únicos. Las instrucciones antiguas de ejecución focalizada que mencionen las rutas anteriores quedan sustituidas por estos destinos. La revisión estática focalizada ha concluido; ejecutar los contratos locales en el orden de la sección vigente de validación al final.


### Eliminación de la vía de empaquetado crudo

Se retira la función temporal package(..., private_backup=True) y su verificador de ZIP crudo. No quedan disponibles como alternativa al flujo H3–H7. Se conserva el restaurador de releases originales por su función independiente. El script de preparación solo valida la selección explícita y delega a history/*.py, con ZIP exclusivamente en --finalize --stage ... --apply. Los documentos anteriores describen decisiones históricas, no una interfaz vigente.


## Revisión estática adicional E3.4 y H3–H7

- La CLI registra operaciones antes de aplicar cambios y detiene mutaciones posteriores ante comprobantes distintos de complete. Ante interrupción intenta un diagnóstico posterior; no constituye rollback automático.
- La verificación de cierre conserva diagnósticos de comprobantes inválidos y bloquea el resultado. Los journals y comprobantes originales deben conservarse para reconciliación manual.
- La organización histórica acepta rutas relativas al workspace, comprueba ancestros sin resolver enlaces previamente y exige igualdad de hashes para archivos declarados unchanged_verified.
- La reutilización de ZIP histórico exige comprobante completo, tamaño y checksum verificados, restauración aislada y reverificación de fuentes y dependencias. Directorios incompletos requieren revisión manual; no se sobrescriben.
- Regresión: tests/reliability/storage/test_maintenance_interruption_contract.py. Código y tests incorporados; ejecución local pendiente. No se autoriza fine-tuning, borrado científico, publicación ni E4/E5.


## Validación local vigente — después de la revisión estática focalizada

El bloque de mantenimiento 7ddd291, db5010f y 912519d refuerza inventario de productores, contratos de pertenencia de grupos, cierre por interrupciones y derivación H3 desde originales. Se comprueba que las transformaciones de portabilidad preserven valores científicos incluso si un informe de etapa fue reescrito; las raíces históricas se infieren solo para reproducir la derivación, sin persistir rutas privadas. Esto no acredita autenticidad criptográfica del informe ni certificación exhaustiva de privacidad. Los originales se conservan. No se ha ejecutado el paquete histórico real.

Se incorporaron 36 casos de regresión desde el inicio de la revisión de interrupciones, incluidos 20 en test_maintenance_interruption_contract.py; dos casos anteriores se extendieron para comprobar cierre de traslado. No se han ejecutado. El intento de clonar un checkout aislado no pudo resolver el host de GitHub; no se activó CI para sustituir esta validación.

1. Desde el checkout local, confirmar que no hay entrenamiento activo ni cambios propios que deban preservarse. `git status --short`; cambiar a feat/m1-fine-tuning y `git pull --ff-only`. Verificar el HEAD.
2. Ejecutar comprobaciones y pruebas focalizadas con el entorno local habitual:

```powershell
python -m ruff check src tests main.py
python scripts/check_code_size.py --check
python -m pytest tests/reliability/storage tests/reliability/logging tests/architecture/contracts/test_portable_artifact_paths.py tests/architecture/contracts/test_refactor_menu_contract.py tests/scientific/eda/test_eda_protocol.py -q
python -m pytest tests/scientific/refinement -k "m1_refinement or m1_academic_refinement or m1_chemical_extrapolation or m1_fold_diagnosis" -q
```

3. Si las pruebas pasan, iniciar la aplicación y recorrer 3 → 6. Primera pasada: omitir todas las confirmaciones de mutación, conservar inventario, planes y verification.json. Revisar candidatos, incidencias nuevas, entradas críticas, marcadores y referencias. Solo después autorizar individualmente las operaciones aplicables (LIMPIAR CACHE, COPIAR LOGS, RETIRAR LOGS COPIADOS, ARCHIVAR FIXTURES, REORGANIZAR RESULTADOS). Las copias nuevas requieren una auditoría posterior antes de retirar originales. Un estado partial por incidencias históricas no implica autorización automática; un blocked exige detenerse y revisar journals/comprobantes.
4. H3: `python -m scripts.package_recovered_history` en vista previa; si faltan raíces históricas, proporcionar solo raíces antiguas conocidas mediante --old-root. Con revisión satisfactoria, repetir añadiendo --apply. H4–H5: `python -m scripts.package_recovered_history --organize <directorio_portable>` y, solo tras revisar ausencia de bloqueos, --apply. H6–H7: `python -m scripts.package_recovered_history --finalize <directorio_organizado> --stage <directorio_portable>`; revisar restauración y dependencias externas; --apply únicamente con autorización del paquete privado. No retirar originales.
5. Revisar resultados de mantenimiento y recuperación histórica; validar software de forma integral con la opción 5 del menú correspondiente antes del cierre. Después, si se autoriza, 2 → 2 → 1 solo para preflight M1. Ninguna ejecución de fine-tuning, publicación, E4/E5 o modificación M2 queda autorizada por este documento.

## Validación focalizada y política de mantenimiento automático

El usuario validó localmente 49c7305: Ruff y tamaño aprobados (1249 archivos, cero sobre 300 líneas); 136 pruebas aprobadas, una omitida, seis advertencias de sklearn; 33 pruebas de refinamiento M1 aprobadas. La pasada diagnóstica audit_20261128T222548Z_3185c1e1 verificó 102/102 entradas críticas y 7302 archivos estables, sin cambios ni dependencias/incidencias nuevas. Cierre parcial por 36 dependencias existentes; no se ejecutaron mutaciones.

Por preferencia del usuario, la opción 3 → 6 ejecuta ahora un flujo no interactivo conservador: limpieza regenerable, copia de logs con originales intactos y archivo privado de fixtures elegibles. Cada etapa conserva planes, guardas, hashes, journals y comprobantes; ante error o comprobante incompleto se detiene. La retirada de originales de logs y reubicación científica quedan solo en revisión, con autorización específica separada; no se habilita eliminación de duplicados. El modo programático run(preview_only=True) mantiene diagnóstico sin mutaciones. No hay submenú ni confirmaciones repetidas. Esta modificación de CLI requiere pruebas locales antes de aplicar el mantenimiento; no autoriza fine-tuning ni paquetes finales.

### Respaldo historico extraordinario ejecutado

H3-H7 completados para la seleccion explicita de 14 archivos. ZIP local: results/packaging/historical/portable_faeac00c7a05e65f30ae/development-history.zip (309702 bytes; SHA-256 da831fa4803dc378a911dc8105bc4eeb01e6122d5a5a108f03d9f392f5218605). Restauracion aislada verificada; 5 dependencias externas, entre ellas el manifiesto M2 recuperado por hash y el recibo que declara la sesion antigua M1 vacia. No es una reproduccion integral de entrenamientos ni de todas las sesiones. Los originales, el ZIP y las dependencias privadas permanecen locales. E4/E5 de la opcion 6 continuan diferidas hasta el cierre cientifico de ambos modelos. La retirada del CLI temporal y sus modulos requiere revision de dependencias y aprobacion separada.

### Histórico ampliado manual — comprobación pendiente

Se inició un ZIP privado independiente del empaquetador temporal en `results/packaging/historical/manual_<id>/development-history.zip`, con `receipt.json` previsto. Selección: 17.260 ocurrencias, 1.106.411.667 bytes, proyecto actual y dos clones históricos; último avance observable: 16.000. La conexión remota agotó su cuota antes de confirmar la publicación local y la verificación. No declarar el ZIP completo hasta comprobar existencia, recibo state=complete, tamaño, SHA-256 y hashes de miembros; el proceso pudo haber continuado localmente. Se excluyen repositorios de datos brutos, fine-tuning vigente, credenciales potenciales y tipos no seleccionados; los originales permanecen intactos. El respaldo portable de 14 archivos ya verificado no se sustituye. La revisión de privacidad de este snapshot privado es limitada; no se autoriza redistribución ni eliminación de fuentes. La retirada de scripts exclusivos H3–H7 y generalización de utilidades de empaquetado se posponen hasta comprobar el histórico manual. La opción 6 conserva E1–E3 y E4/E5 diferidas; el histórico manual no es el cierre integral. No se inicia ningún fit por esta actualización.


## Mantenimiento operativo temporal — 2026-11-30

La opción **3 → 6 (Empaquetado y limpieza)** mantiene aplazado el paquete final hasta cerrar M2. Las antiguas etapas de migración y copia histórica quedan fuera del recorrido automático; los directorios de desarrollo histórico y sus originales no se reorganizan.

El recorrido actual inventaría, limpia cachés regenerables, selecciona ejecuciones canónicas recientes por responsabilidad, reconstruye libros Excel y compacta diagnósticos elegibles. Los libros se publican en `results/packaging/current/<modelo>/<responsabilidad>/<rol>.xlsx` con índice, diccionario, fuentes y manifest de hashes. Se seleccionan la última ejecución terminal y la última satisfactoria si difieren; los tests se agrupan por perfil equivalente. Se incluye explícitamente el entrenamiento fuente del fine-tuning M1.

En el entrenamiento M1 revisado, las familias de diagnósticos high_lithium_confusion, high_lithium_residuals, robustness y preprocessing pueden consolidarse por variante cuando no existen dependencias detectadas, conflictos, destinos previos, archivos versionados o entradas sin verificar. No se retiran predicciones OOF, métricas por fold, manifiestos, checkpoints, ranking, modelos ni entradas exigidas por candidate.evidence. Los originales exactos de los archivos compactados se conservan en `results/packaging/migrations/operational_compact_<id>/retired_operational.zip`, con plan y recibo verificables. Ante fallo de traslado se revierte; no se toca un archivo bloqueado. Los tests solo se compactan si existe sustitución válida equivalente y no hay referencias, índices u operaciones asociados. Los resultados no elegibles permanecen donde están.

La reparación no implica certificación científica ni autorización de entrenar. Se retira este puente temporal tras estabilizar los productores de resultados y cerrar el empaquetado de ambos modelos; se mantienen las utilidades de exportación normal y los comprobantes. Pendiente: validación local en Windows de los ocho contratos ajustados y de las pruebas de reparación, compactación y reversión. Revisar `git status --short` antes de actualizar; no descartar cambios locales.


## Thematic result presentation

- EDA descriptive tables eligible for exact CSV reconstruction may be stored in
  thematic XLSX workbooks under the original run's tables directory. The
  table_catalog.json records the original SHA-256, encoding, dimensions and
  line ending. Existing sealed manifests keep their original identity. Read
  compacted descriptive tables through the logical reader, not a direct CSV
  path. Fitted inputs and unsupported tables remain physical CSVs.
- Training and preparation presentation exports use thematic workbooks with
  source provenance and clickable indexes. Homogeneous variant tables can
  share one sheet; distinct schemas remain separate. These views do not
  replace OOF, fold, or training-input contracts.
- Resource plans are indexed by candidate in resource_plans.json. Migrated
  historical records retain information for exact original-byte restoration.
- The packaging preview reports directories containing more than ten direct
  files. This is an advisory review, not a deletion criterion. Binary states,
  satellite imagery, and independent scientific artifacts are not considered
  disposable merely because a directory exceeds the threshold.
- Release evidence restoration independently validates descriptive table
  catalogs in addition to the physical payload hashes. Existing release ZIPs
  are not implicitly replaced by local layout changes.


## Execution directory topology

Ordinary model EDA executions live in model_1/eda/runs and model_2/eda/runs
under the results root. Both models use eda/index for cache records; verification
remains independent. Existing immutable EDA references resolve to their new
location without changing their manifests. Coordinate-lineage studies remain
separate from ordinary EDA executions.

Fold recovery records, study databases and related diagnostics use a fold
directory within each algorithm checkpoint directory; final studies have their
own directory. Historical sealed references remain readable without renaming
their source files. Prepared M2 treatment matrices are separated by partition
and by population or features; the original sealed inventory is resolved to
physical paths and verified by SHA-256.

Treatment review workbooks live under the execution's own exports directory.
The packaging review flags mixed execution containers and possible singleton
chains without applying automatic flattening. A directory containing only one
existing run is not evidence that its producer cannot create further runs.

Expansion preparation runs are separated from academic and recovery studies
under expansion/runs. Satellite cache entries use a single deterministic
bucket: two hexadecimal characters for red-edge cube/sidecar pairs, one for
scene metadata. Existing flat entries remain readable, while ambiguous
duplicates are rejected. Bucket file counts are advisory rather than a hard
limit; no acquisition or recomputation is required to relocate existing
bytes. The offline red-edge verification continues to validate each sample,
its exact scene and the original patch hashes.


## Sealed refinement reports and prediction figures

The spatial and academic refinement reports and posthoc diagnoses publish
thematic workbooks, with report_tables.json mapping logical CSV identities
to exact recoverable sheets. The original output names and hashes remain
the verification contract. Historical workbooks that are themselves sealed
remain unchanged; future runs use the thematic reports directly. Detailed
prediction, baseline OOF, seed-prediction and Ridge support tables remain
physical CSVs. Dependency audits protect the actual workbook and catalog
after verifying the logical table; a missing or mismatched table is not
treated as a verified dependency.

Integrated prediction storage organizes model-owned plots by prediction,
applicability, EDA or research. Historical manifests retain their original
paths and hashes; transient report assembly resolves the new physical paths
and validates the original bytes. New predictive demonstrations retain model
selection metadata but no longer copy research or EDA figures that are not
used by the predictive deliverable.


Candidate-specific diagnostic CSVs with identical schemas may be grouped
in candidate_diagnostics.xlsx, with source_variant and a clickable index.
The candidate_diagnostics.json catalog records the exact source row spans,
encoding and original hashes. OOF predictions, fold metrics and sealed
inputs remain independent technical artifacts. A resumed M2 competition
restores the verified diagnostic inputs before writing replacement results.
The release archive verifies these catalogs on restoration; the dashboard
links directly to the workbook. Previously archived development history is
not rewritten to match a new release's presentation.

Selected M2 preparation summaries may be projected into a release-only
preparation_review workbook and catalog. The sealed preparation bundle,
its physical CSVs and its identity are not modified. Restore the indexed
original CSV bytes before using a restored preparation as technical input;
the release view itself is not a complete preparation bundle. The archive
excludes raw data, fitted weights and satellite pixels as before.


## Software validation scope

The main software validation does not run comparisons of real historical
models or historical prediction parity. These scientific operations are
explicit/manual; synthetic tests still check the comparison interfaces,
identity guards and mathematics without loading real historical runs.
One-off diagnostic script tests for superseded experiments and the obsolete
783-row real-data integration check are no longer part of the suite.
The current M2 preparation source has a single real 706-row spectral and QA
check; the targeted preparation and training contracts are independently
covered with bounded fixtures. This does not change production training or
the archived evidence.

Repository-wide dependency boundaries are checked once by the software
preflight (and by the CI lint job). Pytest exercises the auditor on synthetic
repositories rather than rescanning the whole checkout. The existing global
300-line source-size gate replaces the redundant fixed-list test. The
external-link inventory check uses a Windows directory junction when
symlink privileges are unavailable.


## Prediction console

The four prediction routes use a dedicated execution screen. Scoped progress
events describe real preparation, model loading, inference, analysis, figure
generation, export and publication operations. Case counters advance only
after processing; unavailable imagery or abstentions remain explicit
warnings. Batch inference and PDF rendering use an activity indicator rather
than an estimated percentage. Redirected output prints stage start and
completion without terminal escape sequences. The final console summary
uses recorded metrics and the same deterministic decision rule as the PDF;
complete scientific evidence remains in the original files and logs.
