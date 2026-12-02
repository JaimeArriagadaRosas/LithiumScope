# Reproducibilidad y recuperación

## 1. Alcance

Reproducir una ejecución requiere identificar el código, los datos, la configuración, las particiones y el entorno que produjeron sus resultados. Recuperar una evidencia, reanudar un ajuste y repetir un experimento desde cero son procedimientos diferentes.

| Procedimiento | Objetivo | Requisitos |
|---|---|---|
| Consulta | Leer evidencia ya producida. | Archivos y manifiestos disponibles. |
| Restauración | Recuperar evidencia de un respaldo verificable. | Mapa de archivos, hashes y destino aislado o autorizado. |
| Reanudación | Continuar una ejecución existente. | Firma científica compatible y checkpoints válidos. |
| Reproducción | Reejecutar el protocolo bajo condiciones identificadas. | Código, datos, configuración, particiones y dependencias. |
| Comparación | Contrastar resultados bajo alcance común. | Identidades, casos y métricas comparables. |

La restauración de un ZIP documental no reconstruye automáticamente los estimadores ni los datos excluidos. Una repetición con la misma semilla tampoco garantiza igualdad bit a bit entre plataformas o bibliotecas distintas.

## 2. Identidad de una ejecución

Los entrenamientos conservan un run_id fechado con zona horaria y, en las identidades recientes, un sufijo de unicidad. Por ejemplo, `training_20261130_072318_m0300_4f385550` identifica una ejecución concreta. No reconstruir un identificador a partir de una fecha aproximada.

Las predicciones integradas utilizan identidades complete_ o demonstration_ con fecha y sufijo. La sesión y las operaciones de logging tienen identificadores independientes.

| Identidad | Qué identifica |
|---|---|
| run_id | Ejecución y sus productos. |
| git_commit | Revisión de código registrada. |
| training_signature | Contrato científico de compatibilidad de entrenamiento. |
| dataset_sha256 | Bytes de la fuente o manifest correspondiente. |
| Hash de artefacto | Modelo serializado específico. |
| Identidad EDA | Evidencia descriptiva compatible con preparación y origen. |
| Identidad de fold | Casos, índices y partición del ajuste/evaluación. |
| session_id / operation_id | Contexto de ejecución y logs. |

Un commit identifica código, no por sí solo datos, dependencias ni ajustes. No utilizar el commit actual para atribuirle retrospectivamente un entrenamiento de otra revisión.

### 2.1. Firma científica

El mecanismo general build_training_signature incluye modelo, SHA-256 de dataset, configuración científica efectiva, recursos y hash de código relevante. Los contratos especializados añaden identidades, referencias o requisitos propios.

La firma considera rutas y contenidos científicos; una reorganización física de esos archivos puede cambiarla incluso sin una modificación del algoritmo. Los cambios exclusivamente documentales no forman parte del conjunto general de archivos científicos. No se debe asumir lo mismo de cualquier cambio de configuración, código compartido o entorno.

La identidad de EDA no es la firma del modelo entrenado. Una caché descriptiva compatible permite recuperar estadísticas y figuras; no acredita que el transformador de entrenamiento esté ajustado.

## 3. Evidencia por ejecución

Localizar primero el directorio indicado por la consola y leer run.json. Los entrenamientos ordinarios se conservan en results/<modelo>/runs/<run_id>/; las campañas especializadas pueden tener raíces propias de fine_tuning o experiments.

| Producto | Información que debe conservarse |
|---|---|
| run.json | Identidad, eventos, estado, resumen, contexto y ganador cuando existe. |
| config/ | Snapshots de configuración efectiva y referencias de archivos físicos. |
| manifests/ | Identidades de datos, particiones, representación y contrato. |
| tables/ | Métricas, ranking, OOF, auditorías y diagnósticos. |
| figures/ | Representaciones derivadas. |
| exports/ | Vistas de consulta, incluidos workbooks. |
| checkpoints/ | Ajustes, estudios o evidencia reanudable según el protocolo. |
| dashboard.html | Consulta de resultados cuando existe. |

No todos los productos aparecen en todas las ejecuciones. Revisar el estado y contrato para determinar cuáles son obligatorios. La presencia de un dashboard o Excel no demuestra que estén completas las predicciones OOF.

### 3.1. Evidencia original y vistas

Las tablas técnicas pueden estar almacenadas físicamente o mediante un catálogo de compacción verificable. No copiar valores redondeados de Excel para reconstruir un CSV cuyo hash forma parte de un contrato. Utilizar su representación exacta, codificación, terminadores de línea y catálogo.

### 3.2. Identidad del entorno

Antes de repetir una campaña, revisar el entorno registrado. Comandos útiles de inspección:

```text
git rev-parse HEAD
git status --short
python --version
python -m pip check
python -m pip freeze
```

Utilizar el mismo intérprete que realiza la operación. pip freeze registra versiones instaladas pero no constituye por sí solo un lockfile reproducible para todos los sistemas. Conservar información de sistema operativo, CPU/GPU, versiones y presupuesto real de cómputo.

## 4. Estados de ejecución

| Estado | Interpretación operativa |
|---|---|
| created | Ejecución registrada. |
| running | Operación en curso. |
| completed | Ejecución completa bajo su contrato. |
| partial | Trabajo o evidencia incompleta; puede contener resultados válidos parciales. |
| failed | Fallo registrado. |
| cancelled | Interrupción controlada. |
| crashed | Proceso abandonado sin cierre normal. |

Los estudios particulares pueden utilizar complete, blocked o incomplete. Interpretar el vocabulario según el productor. Un candidato seleccionado en un run parcial no transforma su competencia en completa.

### 4.1. Recuperación de un proceso abandonado

El arranque examina runs registrados como running y puede marcarlos crashed cuando el propietario de proceso local ya no está activo. No interpreta automáticamente una ejecución de otro host como abandonada. El proceso de recuperación conserva checkpoints y registra el evento.

Si el proceso sigue activo, no iniciar una segunda ejecución compatible simultánea. No modificar PID, hostname o estado manualmente para evitar esta guarda.

## 5. Reanudación de entrenamiento y fine-tuning

```mermaid
flowchart TD
    A[Interrupción] --> B[Conservar run y logs]
    B --> C[Restablecer entorno e inputs]
    C --> D[Invocar misma operación]
    D --> E{Firma compatible}
    E -->|Sí| F[Verificar checkpoints]
    F --> G[Reutilizar avances válidos]
    G --> H[Continuar trabajo pendiente]
    E -->|No| I[Nuevo run o bloqueo]
```

1. Identificar el run, la operación exacta y su causa de interrupción.
2. Verificar que ningún proceso anterior siga escribiendo.
3. Conservar configuraciones, tablas, checkpoints y estudios.
4. Resolver únicamente el fallo de entorno o fuente, sin alterar el contrato científico.
5. Ejecutar la misma ruta del menú.
6. Comprobar el run_id y los mensajes de compatibilidad/reutilización.
7. Revisar el estado y la evidencia final.

El buscador general de reanudación admite estados cancelled, partial, crashed y completed cuando coincide la firma; un run running compatible activo bloquea una segunda invocación. La mera coincidencia no elimina las verificaciones de checkpoints y contratos específicos. Los estados failed pueden necesitar tratamiento específico.

### 5.1. Checkpoints y búsquedas

Un fold terminado se puede reutilizar cuando su evidencia, índices, parámetros y hashes son compatibles. Un algoritmo completo puede reconstruir su resumen a partir de checkpoints. No asumir que todos los trials registrados son ajustes completos: los fallidos, podados y abandonados conservan sus estados.

Los estudios Optuna tienen identidades y presupuesto propios. No copiar una base de estudios a otra carpeta de fold ni cambiar manualmente el presupuesto ejecutado. La continuación puede producir una secuencia distinta de propuestas si el algoritmo de búsqueda y su estado no permiten reconstrucción exacta.

### 5.2. Cuándo no reanudar

| Cambio o problema | Tratamiento |
|---|---|
| Fuente con hash distinto | Recuperar la fuente exacta o declarar otra ejecución. |
| Folds distintos | No reutilizar OOF ni checkpoints dependientes de esos índices. |
| Representación o política distinta | Nueva identidad científica. |
| Referencia de refinamiento incompleta | Recuperar evidencia verificada o conservar bloqueo. |
| Checkpoint dañado | Identificar el componente y seguir la guarda de recuperación; no inventar hashes. |
| Run completo compatible | Revisar reutilización y validez de evidencia antes de repetir ajustes. |

## 6. Repetir una campaña en un workspace aislado

1. Identificar el commit y las configuraciones de cada run de la cadena científica.
2. Crear un checkout separado de la ejecución productiva y preparar un entorno compatible.
3. Recuperar fuentes originales, manifiestos y referencias requeridas, comprobando sus hashes.
4. Reproducir preparación y características; contrastar población y orden de casos.
5. Comprobar asignaciones exteriores/interiores antes de ajustar.
6. Recuperar los estudios y parámetros cuando sean parte del contrato; de lo contrario realizar el ajuste definido.
7. Comparar OOF, métricas, guardas y predicciones.
8. Registrar diferencias de entorno y resultados; no declarar equivalencia sin evidencia.

Para consultar un commit sin modificar el checkout productivo puede utilizarse un worktree separado, previa revisión del destino:

```text
git worktree add --detach RUTA_AISLADA COMMIT_REGISTRADO
```

Sustituir ambos marcadores por una ruta nueva y el commit exacto. No ejecutar la reconstrucción sobre el registro activo del workspace original. Los refinamientos específicos que exigen hashes de evidencia precedente pueden bloquearse hasta recuperar esos archivos; una campaña reconstruida no es automáticamente equivalente a su referencia original.

## 7. Revisión científica de resultados

### 7.1. M1

Revisar población, unidad ppm, transformación efectiva, particiones, métricas por fold y predicciones OOF. Los errores RMSE y MAE deben estar en la escala original. Comparar con las referencias TRAIN-only mean/median bajo los mismos casos y protocolo. Distinguir la competencia académica reducida, el dominio restringido del refinamiento y la evaluación espacial.

### 7.2. M2

Revisar manifest, representación, grupos, cobertura, etiqueta geoquímica y umbral operativo. Comparar ROC-AUC, AP, Balanced Accuracy y fiabilidad bajo las mismas asignaciones. Conservar baseline de prevalencia y referencia geográfica cuando proceda. No confundir diferencia de puntuación con independencia externa.

### 7.3. Comprobaciones transversales

| Guarda | Evidencia esperada |
|---|---|
| Ausencia de target en X | Esquema y controles de fuga. |
| TRAIN/TEST separados | Asignaciones verificables y grupos cuando aplica. |
| Ajuste interior | Evidencia de optimización y preprocesamiento. |
| OOF completo | Correspondencia entre caso, fold y predicción finita o estado explícito. |
| Comparabilidad | Casos comunes, referencia y métricas de igual alcance. |
| Identidad de artefacto | Hash, metadata, esquema y contrato de ajuste. |

Los controles de desarrollo no sustituyen una evaluación prospectiva independiente. La demostración versionada ya es conocida; no utilizarla como holdout ciego.

## 8. Validación local del software

### 8.1. Ejecución integral

Desde un checkout limpio con dependencias de desarrollo:

```text
python scripts/validation/run_tests.py --preflight --coverage -- -q --continue-on-collection-errors tests
```

Es el procedimiento que invoca el menú 5 → 3 → 1. Ejecuta comprobaciones estáticas, auditoría de arquitectura de pruebas, colección y suite, cobertura, comprobación delimitada de artefactos protegidos e identidad Git.

No modificar el checkout durante la ejecución. Los tests pueden requerir dependencias o evidencia local; una omisión no debe contabilizarse como aprobación.

### 8.2. Ejecución focalizada

```text
python scripts/validation/run_tests.py -- tests/architecture -q
python scripts/validation/run_tests.py -- -m scientific -q
python scripts/validation/run_tests.py -- -k checkpoint -q
```

Los marcadores y expresiones limitan el alcance. No comparar el total de una ejecución focalizada con el total esperado de la suite completa.

Para consultar resultado estructurado por stdout:

```text
python scripts/validation/run_tests.py --json --preflight --coverage -- -q --continue-on-collection-errors tests
```

### 8.3. Interpretar el resultado

| Evidencia | Qué verificar |
|---|---|
| Estado general | passed, failed, incomplete u otro estado registrado. |
| Código pytest | Resultado de ejecución, distinto de la certificación integral. |
| Comprobaciones | Sintaxis, imports, dependencias, tamaño, portabilidad, arranque y lint. |
| Arquitectura de tests | Clasificación y organización de la suite. |
| Colección/JUnit | Reconciliación de casos, fallos, errores y omitidos. |
| Cobertura | Evidencia solicitada, obtenida y alcance. |
| Integridad | Comparación delimitada de artefactos protegidos. |
| Identidad Git | Commit, rama y estado antes/después. |
| Criterios | Asociaciones de M1, M2 y ARQ con pruebas observadas. |

Cero fallos en pytest no basta si la colección, cobertura o identidad están incompletas. Los 166 criterios asociados a tests no equivalen a 166 aprobaciones científicas.

### 8.4. Archivos de verificación

Los resultados integrales se conservan bajo results/tests/validation/runs/<run_id>/ y las ejecuciones focalizadas bajo results/tests/focused/runs/<run_id>/. Consultar summary.json, junit.xml, coverage.xml y .coverage cuando existen, architecture.json, criterion_evidence.json, verification_report.md y vistas tabulares generadas.

La evidencia técnica y el progreso se conservan en la operación asociada de logs/sessions. Los índices permiten recuperar referencias de última ejecución, aprobación y validación integral. No sobrescribir un resumen anterior para convertir una nueva ejecución focalizada en certificación integral.

## 9. Observabilidad y diagnóstico

### 9.1. Sesión y operación

El registro de sesión conserva inicio, fin, warnings, errores y operaciones. Los logs de errores se crean cuando corresponde; una sesión sin error no necesita un archivo vacío.

| Archivo habitual | Función |
|---|---|
| session.json | Identidad y estado de sesión. |
| session.log | Registro de eventos de aplicación. |
| operation.json | Identidad, categoría, estado y contexto de operación. |
| operation.log | Detalle técnico de la operación. |
| resources.jsonl | Muestreo de recursos cuando se genera. |
| errors.log | Errores registrados, cuando existe. |

Los archivos de una operación se localizan desde su manifest y ruta mostrada. La consola puede utilizar una línea dinámica; el log técnico conserva el contexto. El resumen de cierre no reemplaza la traza.

### 9.2. Diagnóstico

| Síntoma | Evidencia que debe consultarse |
|---|---|
| Entrenamiento detenido | Estado, evento más reciente y log de operación. |
| Alto uso de memoria | Plan de recursos y muestras de RAM/VRAM. |
| Falta de evidencia | Manifest, hash y ruta del archivo esperado. |
| Predicciones inconsistentes | Identidad de artefacto, input, esquema y perfil. |
| Test incompleto | summary, JUnit, colección y checks. |
| Resultado no comparable | Identidad de población, folds y protocolo. |

No eliminar logs, modificar estados ni borrar checkpoints como primera respuesta a un error. Conservar evidencia antes de aplicar cualquier mantenimiento.

## 10. Recuperación histórica

Los respaldos privados y paquetes de evidencia tienen contratos distintos. El script de recuperación de respaldo original utiliza el mapa de scripts/maintenance/recovery/restore_map.json y verifica los hashes de los archivos bajo originales/ del ZIP.

Vista previa desde el checkout correspondiente:

```text
python scripts/maintenance/recovery/restore_scientific_evidence.py RUTA_RESPALDO.zip
```

El comando sin --apply identifica ready, verified y conflict. El modo de aplicación explícito solo restaura destinos elegibles que no existen; no sobrescribe originales en conflicto. Antes de aplicarlo, comprobar que el respaldo corresponde al mapa y al workspace correcto.

La restauración del paquete científico portable se verifica por su propio mapa y hashes portables, no por el contrato de este script histórico. Una representación normalizada no satisface automáticamente el hash de bytes originales.

## 11. Criterio de cierre

Una reproducción queda documentada cuando se identifican fuentes, contratos, revisión, entorno y resultados comparables. Si falta evidencia, registrar la diferencia y el alcance de lo recuperado. No confundir integridad de archivos restaurados con reproducción de todos los ajustes, ni aprobación técnica de pruebas con aceptación científica.
