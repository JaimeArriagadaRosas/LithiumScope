# Manual de utilización

## 1. Inicio y selección de operación

Desde un checkout con el entorno instalado, ejecutar `python main.py` con el intérprete correspondiente. En una instalación independiente, utilizar `lithiumscope`. Comprobar los mensajes de preboot y la raíz efectiva antes de realizar operaciones sobre datos o modelos.

El menú solicita selecciones numéricas. La opción 0 vuelve al nivel anterior o finaliza desde el menú principal. Las operaciones que solicitan archivos pueden cancelarse sin seleccionar uno. No se requiere preparar nuevamente un dataset solo para consultar una ejecución existente.

## 2. Mapa de navegación

| Ruta | Operación |
|---|---|
| 1 → 1 | Predicción completa. |
| 1 → 2 | Demostración integrada automática. |
| 1 → 3 | Predicción individual M1. |
| 1 → 4 | Predicción individual M2. |
| 2 → 1 → 1 | Competencia M1. |
| 2 → 1 → 2 | Competencia M2. |
| 2 → 1 → 3 | Entrenar ambos modelos. |
| 2 → 2 → 1 | Fine-tuning M1. |
| 2 → 2 → 2 | Fine-tuning M2. |
| 2 → 2 → 3 | Refinamiento simultáneo reservado; no ejecuta. |
| 3 → 1 | Visualizar PDF existente. |
| 3 → 2 | Visualizar Excel existente. |
| 3 → 3 | Métricas y estado de modelos. |
| 3 → 4 | Resultados EDA. |
| 3 → 5 | Resultados de tests y simulaciones. |
| 3 → 6 | Empaquetado y limpieza. |
| 4 | Cargar modelo versionado. |
| 5 → 1 → 1/2/3 | EDA M1/M2/ambos. |
| 5 → 2 → 1/2/3 | Preparación M1/M2/ambos. |
| 5 → 3 → 1 | Validación del software. |
| 5 → 3 → 2 → 1/2/3 | Comparaciones M1/M2/ambos. |
| 5 → 3 → 3 → 1/2/3 | Evaluación integral de tratamientos. |
| 5 → 4 | Salud y diagnóstico del entorno. |
| 0 | Salir. |

## 3. Realizar predicción

La inferencia ordinaria utiliza los modelos activos, no el último entrenamiento que aparezca en results. Consulte primero 3 → 3 y, si falta el modelo necesario, instale un release mediante la opción 4. La demostración tiene una selección específica que se explica en 3.4.

### 3.1. Modelo 1 — concentración (1 → 3)

**Requisitos:** tabla CSV, XLSX o XLS reconocida por el lector y un artefacto M1 activo. La disponibilidad efectiva del lector XLS depende de las dependencias del entorno.

1. Seleccionar la operación 1 → 3.
2. Elegir la tabla de muestras.
3. Esperar la lectura, preparación, inferencia y publicación local.
4. Revisar el identificador del modelo, número de casos y advertencias.
5. Abrir la ruta de salida indicada en la consola.

La tabla debe utilizar los nombres, unidades y semántica que espera el esquema del bundle. Li_icpms no es obligatorio para predecir. Si existe, se conserva como referencia, no como predictor. Las variables derivadas las calcula el pipeline.

| Producto | Qué revisar |
|---|---|
| CSV predictivo | Una fila por entrada, concentración en ppm y advertencias. |
| Diagnóstico JSON | Columnas esperadas, ausentes o derivadas, perfil y hashes. |
| Intervalo q90 | Referencia empírica de error OOF, únicamente si el artefacto la proporciona. |

La consola muestra hasta diez casos; esto no limita el tamaño de la tabla producida. Una fila con predicción negativa o no finita se identifica como inválida. Un resultado numérico con advertencia no adquiere validez por encontrarse en un CSV.

### 3.2. Modelo 2 — prospectividad espacial (1 → 4)

**Requisitos:** imagen multibanda TIFF/GeoTIFF o NPY compatible y un artefacto M2 activo. Un archivo RGB de pantalla o fotografía ordinaria no cumple el contrato multiespectral.

1. Seleccionar 1 → 4 y elegir la imagen.
2. Comprobar que su orden de bandas, representación y geometría corresponden al modelo.
3. Conservar los archivos de procedencia de escena y calidad cuando el contrato los exige.
4. Revisar el score, categoría de prioridad y estado de aplicabilidad.
5. Abrir el resultado tabular y diagnóstico indicados.

El modelo v4 puede necesitar evidencia red-edge de la misma escena, mediante material local verificado o recuperación compatible. Si no se obtiene la evidencia requerida, debe abstenerse. Un modelo híbrido requiere coordenadas verificadas del parche.

| Resultado | Interpretación |
|---|---|
| Score entre 0 y 1 | Prioridad relativa según el clasificador. |
| Prioridad baja/media/alta | Categoría visual; no equivale a clase operativa. |
| operating_positive | Comparación con el umbral operativo del artefacto. |
| Score ausente y prioridad abstención | Evidencia espectral insuficiente o contrato incompatible. |
| OUT_OF_DOMAIN | Perfil marginal fuera del límite aplicado. |

Un score no es una concentración de litio ni una probabilidad de yacimiento. No convertir una abstención en cero, pues eso confundiría ausencia de evidencia con prioridad baja.

### 3.3. Predicción completa (1 → 1)

**Requisitos:** ambos modelos activos y dos entradas relacionables. M1 acepta una tabla; M2 acepta una imagen individual o manifest tabular.

Para varios casos, proporcionar identificadores case_id únicos y comunes. Aunque la aplicación puede crear identificadores automáticamente y resolver colisiones, dos listas independientes sin identidad explícita pueden emparejar observaciones que no corresponden físicamente.

Ejemplo ilustrativo de tabla M1 (valores ficticios y esquema parcial):

```csv
case_id,SiO2,Al2O3,MgO,Fe2O3,Na2O,K2O
A001,65,15,2,4,3,4
A002,70,14,1,3,3,4
```

Ejemplo de manifest M2 con imágenes locales, relativo a la carpeta del manifest:

```csv
case_id,image_path
A001,patches/A001.tif
A002,patches/A002.tif
```

Los nombres de archivo no prueban que las imágenes tengan bandas, escena o calidad correctas. El ejemplo muestra únicamente la asociación.

1. Elegir la tabla M1.
2. Elegir imagen o manifest M2.
3. Si hay una sola imagen y una sola fila M1, el flujo puede compartir su case_id. Para varios casos utilizar manifest.
4. Si el manifest contiene image_path (también se reconocen image o path), se resuelven imágenes locales. Si no contiene columna de ruta, el flujo intenta preparar imágenes desde la información geográfica de los casos.
5. Revisar la preparación, inferencias, análisis y publicación.
6. Consultar el PDF y Excel generados; comprobar las advertencias y la cobertura de casos.

```mermaid
flowchart LR
    A[Tabla M1] --> B[Inferencia M1]
    C[Imagen o manifest M2] --> D[Inferencia M2]
    B --> E[Unión por case_id]
    D --> E
    E --> F[Análisis y decisión]
    F --> G[PDF, Excel y tablas]
```

La predicción de M1 no se entrega a M2 como feature. El Li observado, cuando está disponible, se utiliza para comprobaciones retrospectivas. Las asociaciones se calculan sobre casos válidos comunes; una ausencia de resultado en uno de los modelos no se rellena con una medición inventada.

### 3.4. Demostración integrada automática (1 → 2)

La demostración utiliza los diez casos de `examples/integrated_demo/cases.csv`, procedentes de Castro et al. 2021 a través del repositorio siwill22/andes_paleoelevation (commit cc00b161ace1be8bd9ed46d306a8ac3b2dc39ecc, archivo datafiles/geoch_Castro++2021.csv, licencia MIT). Conserva las coordenadas, Li observado y procedencia.

**Selección de modelos:** demonstration.yaml define candidate_models. En la configuración vigente ambos valores son latest_local_candidate, lo que solicita el candidato pendiente local más recientemente guardado y verificado para cada grupo. Esto no demuestra que sea el de mayor desempeño. Una selección explícita de run compatible o la utilización de activos depende de la configuración y del contrato de carga. Si no existen los candidatos solicitados, la demostración puede bloquearse incluso cuando hay modelos activos.

1. Verificar la presencia de los casos y su ruta configurada.
2. Comprobar la selección de candidatos/artefactos de la demostración.
3. Elegir 1 → 2.
4. Revisar recuperación o reutilización de parches Sentinel-2 de los casos.
5. Examinar las inferencias independientes, auditoría de solapamiento y métricas retrospectivas.
6. Conservar los identificadores de los modelos realmente usados y el reporte.

La ventana temporal configurada es 2024-01-01/2025-12-31. No alterar la procedencia de la imagen para resolver un bloqueo. Los diez casos son una referencia conocida durante el desarrollo, no una evaluación ciega nueva.

La demostración no modifica el registro activo ni promueve candidatos. El Li observado nunca se utiliza como predictor y el hierro total feo_tot no debe convertirse silenciosamente en una medición Fe2O3.

### 3.5. Interpretar el entregable conjunto

| Bloque | Qué permite consultar |
|---|---|
| Decisión integrada | Casos priorizados y condiciones de suficiencia. |
| Análisis espacial | Distribución y contexto de las entradas y resultados. |
| Concordancia | Acuerdo relativo y discrepancias entre inferencias. |
| Comprobación retrospectiva | Comparación con Li observado cuando se dispone de él. |
| Perfiles por caso | Resultados, intervalos, score y advertencias individuales. |
| Notas y procedencia | Identidad de modelos, entradas y alcance. |

Una discrepancia entre M1 y M2 es un resultado válido. La selección integrada preselecciona hasta tres casos por M1 y compara M2 entre los casos elegibles bajo la política efectiva. Cuando faltan scores utilizables o existe empate, no se debe forzar una decisión. No interpretar asociaciones como causalidad ni prioridad como certeza de un depósito.

El PDF y workbook se publican junto a la evidencia de su run. La ubicación se informa en consola; en la distribución model-owned se conserva el mismo run_id bajo results/model_1/predictions y results/model_2/predictions. Los artefactos conjuntos se almacenan bajo M1. No combine archivos de ejecuciones diferentes.

## 4. Entrenar modelos

### 4.1. Competencia M1 (2 → 1 → 1)

**Requisitos:** entorno científico completo, fuente local autorizada o recuperable por el procedimiento correspondiente, configuración compatible y recursos suficientes.

1. Verificar la fuente y su integridad. Para diagnóstico descriptivo utilizar 5 → 1; para preparación utilizar 5 → 2.
2. Seleccionar 2 → 1 → 1.
3. Revisar el dispositivo detectado y presupuesto de recursos.
4. Comprobar población preparada, política y particiones que informa el proceso.
5. Revisar el progreso de tratamientos y estimadores.
6. Al finalizar, conservar el run_id y comparar el ranking, guardas y métricas.

El camino ordinario vigente de M1 incluye el protocolo académico reducido configurado. Se comparan tratamientos de TRAIN y familias de regresión (RF, XGBoost, SVM, TabNet, HGB y CatBoost). No confundir la evaluación aleatoria académica con evidencia de generalización espacial.

Las métricas se expresan en la escala original de ppm para errores; R² es adimensional. El ganador de competencia y el candidato persistido no equivalen al modelo activo. Un resultado parcial con ganador tampoco acredita que todas las familias hayan terminado.

### 4.2. Competencia M2 (2 → 1 → 2)

**Requisitos:** manifest autorizado, parches y representación compatibles, evidencia de preparación dirigida cuando se exige, dependencias de clasificación y procesamiento de imágenes.

1. Revisar el manifest, su hash y las referencias de calidad.
2. Si la preparación requerida no está completa, utilizar el laboratorio.
3. Seleccionar 2 → 1 → 2 y revisar el dispositivo.
4. Verificar el alcance de población, features, grupos y folds.
5. Revisar la competencia espacial, calibración y evidencias.
6. Conservar el run_id y revisar ranking, métricas y elegibilidad.

El camino vigente utiliza las políticas de preparación y representación declaradas, incluyendo la referencia congelada cuando corresponde. No se reconstruye una cohorte histórica faltante a partir de otra población. La configuración contempla seis familias de clasificación; los scores y umbrales se evalúan bajo el protocolo correspondiente.

ROC-AUC y Average Precision describen discriminación/ranking; Balanced Accuracy describe clasificación al umbral correspondiente; Brier aporta información de fiabilidad del score. No comparar puntuaciones de distintas cohortes como si fueran pares equivalentes.

### 4.3. Entrenar ambos (2 → 1 → 3)

Esta ruta ejecuta ambos entrenamientos de forma secuencial. Cada modelo conserva su identidad, estado y resultados. Revisar las dos operaciones y no asumir éxito conjunto a partir del resultado de una de ellas. No existe un estimador conjunto ni se utiliza la salida de M1 como entrada de entrenamiento M2.

### 4.4. Fine-tuning M1 (2 → 2 → 1)

**Requisitos:** fuente local verificada, referencia y evidencias configuradas en fine_tuning.yaml, entorno de entrenamiento y checkpoints compatibles cuando existan.

1. Seleccionar el menú Entrenamiento y luego Fine-tuning.
2. Elegir M1.
3. Revisar el encabezado XGBOOST · DOMINIO ACADÉMICO y la identidad de referencia.
4. Permitir que el flujo verifique las dependencias y ejecute o reutilice el trabajo compatible.
5. Consultar el resultado, las guardas y el candidato obtenido.

El flujo actual ejecuta el dominio académico fijo de 6–43 ppm con asignaciones externas retenidas; no abre submenús ni solicita nuevas adquisiciones. Utiliza CPU. La interpretación del resultado corresponde a ese dominio y no a toda la distribución de concentraciones.

Si la referencia o firma no coincide, resolver el requisito indicado. No editar hashes ni seleccionar arbitrariamente otro run para forzar la continuación. Ante cancelación se conservan checkpoints; volver a la misma ruta verifica compatibilidad.

### 4.5. Fine-tuning M2 (2 → 2 → 2)

**Requisitos:** referencia de competencia completa, datos y preparación compatible, evidencia de folds y scores interiores requeridos.

1. Elegir M2 en el menú Fine-tuning.
2. Revisar la referencia fija y las familias declaradas RF y Extra Trees.
3. Consultar la ejecución o reutilización del ajuste dirigido.
4. Revisar comparación pareada, calibración y evaluación final habilitada.
5. Comprobar si el resultado nominó un nuevo candidato o conservó la referencia.

Se utiliza CPU y no se realizan nuevas adquisiciones. La evaluación final puede utilizar una combinación espectral-geográfica con peso validado dentro del protocolo. Un resultado sin nuevo candidato puede ser completo; un bloqueo no lo es. No se modifica el modelo activo.

La opción 2 → 2 → 3 está reservada y no ejecuta entrenamiento. Para refinar ambos modelos, utilizar las rutas individuales si sus referencias están disponibles.

### 4.6. Interrupciones y resultados

| Mensaje | Acción |
|---|---|
| OK / completed | Revisar métricas, alcance y artefactos. |
| Parcial / incomplete | Identificar familias o evidencias faltantes. |
| Bloqueado | Revisar fuente, dependencias, referencia o identidad. |
| Cancelado | Conservar checkpoints y repetir la misma ruta compatible. |
| Error | Consultar log de operación y estado del run. |

No modificar el dataset ni la configuración durante una ejecución. La reanudación depende del contrato científico, no de que coincida el nombre de carpeta. No borrar un run parcial simplemente para volver a entrenar desde cero.

## 5. Métricas y resultados

Las opciones 3 → 1 a 3 → 5 consultan evidencia existente; no generan nuevas campañas.

### 5.1. PDF y Excel (3 → 1 / 3 → 2)

Seleccionar el formato. La consola resuelve el último documento compatible, muestra tipo, run y ruta, y solicita abrirlo con el visor disponible. Si no hay documento, informa N/D. Si el visor falla, abrir manualmente la ruta indicada; no ejecutar una nueva predicción únicamente por ese fallo.

Para reconstruir un PDF existente desde evidencia:

```text
python -m lithiumscope.reporting.exports.rebuild_pdf --run RUN_ID
```

Sustituir RUN_ID por la identidad real de una predicción integrada. El comando verifica y reconstruye su vista de evidencia sin recalcular predicciones. Requiere fuentes del reporte completas.

### 5.2. Métricas y estado (3 → 3)

Consultar por modelo:

- Artefacto activo, identidad y métricas disponibles.
- Candidatos locales, estado y métrica principal según su propio protocolo.
- Guardas de selección y elegibilidad cuando se registraron.

La consola muestra un catálogo resumido de candidatos. Para una comparación detallada, revisar las tablas y protocolos del run. No interpretar el primer candidato mostrado como promoción o modelo definitivo.

### 5.3. EDA (3 → 4)

Se consulta el manifiesto descriptivo disponible por modelo. Revisar población, estado y ubicación de evidencia. Su existencia no garantiza compatibilidad con el próximo entrenamiento; para comprobar o ejecutar EDA utilizar el laboratorio.

### 5.4. Tests y simulaciones (3 → 5)

Se consulta el último resumen disponible y las rutas de informes, arquitectura y evidencia de criterios. También aparecen referencias de simulaciones registradas. Distinguir suite integral de prueba focalizada y estado de ejecución de certificación.

### 5.5. Empaquetado y limpieza (3 → 6)

Utilizar únicamente con el workspace inactivo y evidencia seleccionable. Ejecuta el flujo completo de selección, diagnóstico, limpieza protegida, empaquetado y verificación. No es una consulta de solo lectura y puede retirar grupos regenerables o redundantes de manera reversible. Revisar el plan y recibos producidos, y conservar los originales protegidos.

## 6. Cargar modelo versionado (4)

1. Consultar el catálogo de GitHub Releases.
2. Revisar tag, fecha y tamaño del asset compatible.
3. Elegir el release y confirmar la instalación y activación de ambos modelos.
4. Esperar descarga, verificación y deserialización.
5. Comprobar los dos run IDs y el recibo de instalación.
6. Consultar 3 → 3 para verificar la selección activa.

En caso de fallo del catálogo puede aparecer un catálogo local fechado. No tratarlo como confirmación de la última versión remota. El flujo también ofrece instalación de ZIP oficial local: proporcionar la ruta y SHA-256 de una fuente confiable independiente, y confirmar.

Un tag de Git no es un bundle de modelos. No seleccionar los archivos Source code (zip/tar.gz) automáticos de GitHub. El archivo debe corresponder al contrato de modelos instalables y tener procedencia verificable.

## 7. Laboratorio de diagnóstico

### 7.1. Análisis exploratorio (5 → 1)

Seleccionar M1, M2 o ambos. La operación busca fuente local y evidencia descriptiva compatible. Examina población, distribución, faltantes, calidad, coordenadas, grupos, características y procedencia según modelo. Si un EDA vigente es reutilizable, no lo recalcula.

El estado puede ser parcial o bloqueado cuando falta la fuente canónica o algún estudio registrado. La ausencia de una fuente no autoriza reconstruir cohortes congeladas. El análisis descriptivo no prepara tratamientos ni entrena modelos.

### 7.2. Preparación y tratamiento (5 → 2)

Seleccionar M1, M2 o ambos después de resolver las fuentes y evidencia EDA necesaria. Revisar matriz, población, exclusiones, asignaciones y disposiciones del tratamiento. En M2 verificar el cierre de preparación dirigida.

Este flujo conserva evidencia TRAIN-only y no ejecuta la competencia de estimadores. No utilizar un workbook de revisión como sustituto de los datos técnicos preparados.

### 7.3. Validación del software (5 → 3 → 1)

Requiere checkout con scripts y tests. Ejecuta comprobaciones estáticas, auditoría de arquitectura de pruebas, suite completa y cobertura. Revisar resultado pytest, estado integral, identidad Git, omitidos y evidencia de integridad.

Equivalente desde la raíz:

```text
python scripts/validation/run_tests.py --preflight --coverage -- -q --continue-on-collection-errors tests
```

Una prueba focalizada se puede ejecutar con:

```text
python scripts/validation/run_tests.py -- tests/architecture -q
```

El primer comando puede durar considerablemente más; no ejecutarlo en paralelo a modificaciones del checkout si se necesita una identidad estable. El segundo no certifica la suite completa.

### 7.4. Comparaciones (5 → 3 → 2)

Seleccionar los modelos. La operación compara referencias guardadas y comprueba si existe evidencia de robustez reutilizable. Cuando hay escenarios pendientes, solicita autorización antes de ejecutarlos. Responder n conserva los escenarios sin ejecutar. Las comparaciones no reconstruyen OOF ausentes ni reentrenan modelos productivos.

### 7.5. Evaluación integral de tratamientos (5 → 3 → 3)

Seleccionar los modelos. Se ejecutan estudios de cierre de datos y evaluaciones acotadas, no una competencia de entrenamiento completa. Si faltan fuentes, el camino de tratamiento puede solicitar autorización de adquisición de fuentes configuradas. Revisar la autorización antes de continuar; no sustituir fuentes congeladas.

Consultar el manifest, el estado de cierre y el Excel de revisión cuando está disponible. Una exportación opcional ausente no debe ocultar la evidencia técnica ni el estado real.

### 7.6. Salud del entorno (5 → 4)

Ejecuta un diagnóstico de solo lectura sobre las áreas inspeccionadas y publica un informe. Revisar cada estado y recomendación. No aplica reparaciones de forma automática. Diferenciar falta de dependencias, recursos, fuentes, artefactos y evidencia de una campaña.

## 8. Comandos administrativos

Ejecutar desde el entorno Python que contiene el paquete. Estos comandos no son submenús.

| Comando | Efecto |
|---|---|
| python -m lithiumscope.cli.distribution.candidate_admin evaluate --model model_1 | Evalúa M1 sin promoción. |
| python -m lithiumscope.cli.distribution.candidate_admin evaluate --model model_2 | Evalúa M2 sin promoción. |
| python -m lithiumscope.cli.distribution.candidate_admin bundle | Prepara bundle local bajo sus guardas; no publica. |
| python -m lithiumscope.distribution.demonstration_bundle --run RUN_ID | Empaqueta evidencia de una demostración. |
| python -m lithiumscope.reporting.exports.rebuild_pdf --run RUN_ID | Reconstruye un PDF desde evidencia existente. |
| python -m lithiumscope.evaluation.holdout --help | Consulta fases de evaluación prospectiva. |

La acción administrativa promote permanece bloqueada mientras no se disponga de evaluación independiente conforme al contrato. No modificar los estados de candidato para evitar ese requisito. El comando bundle también puede bloquearse si faltan contratos de selección o elegibilidad.

## 9. Finalizar y diagnosticar

Volver al menú principal y seleccionar 0 para cerrar la sesión de forma controlada. Si se debe interrumpir una operación larga, utilizar la interrupción controlada y revisar sus mensajes. Conservar la ruta de logs y los run IDs.

| Situación | Comprobación |
|---|---|
| No hay modelo activo | Menú 3 → 3 y registro de instalación. |
| Demostración sin candidato | Selección candidate_models y existencia del candidato verificado. |
| Error de input M1 | Formato, encabezados, unidades y perfil del bundle. |
| Abstención M2 | Bandas, escena, cobertura, sidecar, features y coordenadas. |
| Comparación incompleta | Referencias y casos comunes verificables. |
| Run no reanudable | Firma científica, fuente y configuración efectiva. |
| Empaquetado bloqueado | Estado de actividad, selección y dependencia indicada. |

Las rutas y mensajes reales de cada ejecución son la referencia operativa; no seleccionar una salida antigua únicamente porque su nombre coincide con un ejemplo.
