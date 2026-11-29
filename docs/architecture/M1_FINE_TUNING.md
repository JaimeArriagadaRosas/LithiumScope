# M1 — arquitectura aprobada de fine-tuning (fase 6)

Estado: diseño aprobado; ejecución científica bloqueada hasta revisar la competencia de fase 5, sus métricas y la referencia persistida. Rama feat/m1-fine-tuning. No modificar la rama de entrenamiento en curso ni M2. CI automática exclusiva de main. No promoción de modelos.

## Responsabilidades

El módulo independiente `model_1/fine_tuning/` concentra política de optimización especializada, no duplica estimadores, preparación, evaluación, logging ni persistencia. Reutiliza training/factory.py, training/algorithms/, training/optimization/optimizer.py, training/preprocessing/, validation/, evaluation/, diagnostics/, core/execution/, core/logging/, resources/, persistence/ y results/. El código productivo no depende de experiments/. Configuración propia propuesta config/model_1_fine_tuning.yaml (no alterar el YAML congelado de M1; integrar defaults del wheel al implementar).

| Archivo previsto | Responsabilidad |
|---|---|
| __init__.py | Paquete |
| pipeline.py | Orquestar etapas y resultados |
| contracts.py | Identidad, presupuesto, configuración congelada |
| reference.py | Verificar candidato, OOF, manifiestos y hashes |
| diagnosis.py | Debilidades, residuos, sensibilidad, evidencia TRAIN |
| search_space.py | Rangos focalizados por familia |
| objective.py | Objetivo y restricciones internas |
| optimization.py | Búsqueda jerárquica, checkpoints, convergencia |
| spatial_protocol.py | Evaluación espacial anidada |
| academic_protocol.py | Protocolo académico separado |
| comparison.py | Comparación pareada y guardas existentes |
| finalization.py | Fit final y persistencia versionada |
| evidence.py | Trazabilidad específica, exportaciones compartidas |

13 módulos previstos, 13–17 si se justifica; máximo 300 líneas y 20 archivos Python por directorio. No crear stubs vacíos de funcionalidades que aún no tienen contrato.

## Estrategias y criterios

TPE/Optuna, espacios locales y jerárquicos, análisis de importancia y sensibilidad, poda, early stopping donde proceda, objetivos múltiples o restricciones declaradas, estabilidad por semillas y reanudación. No ampliar presupuesto ni determinar rangos antes de revisar la fase 5. RF: profundidad, hojas, árboles y max_features; CatBoost: iteraciones, profundidad, tasa y L2; HGB: hojas, iteraciones, L2; XGB: profundidad, subsampling, L1/L2 y tasa; SVM: C, gamma, epsilon; TabNet: arquitectura, atención, regularización, épocas. Las familias no se duplican. En modelos clásicos, el refinamiento es un nuevo ajuste.

Congelar fuente SHA, 3420 filas, 33 predictores, 244 grupos, cinco folds exteriores y cinco interiores; las búsquedas usan solo TRAIN interior. El TEST ya consultado es desarrollo retrospectivo, no evidencia independiente. No inicializar una búsqueda interior con parámetros seleccionados usando su TEST; los históricos pueden orientar hipótesis generales, no introducir fuga de información. Comparar RMSE medio/global, MAE, sesgo, estabilidad, cola >40 ppm y extremos >696 ppm; preservar las guardas aprobadas. Protocolo académico de 3263 filas separado (KFold 5, seed42), nueva selección interna sin reutilizar los parámetros espaciales ni los pesos ajustados a todo el conjunto; objetivo RMSE medio <5.361 y R² medio >.499. No declarar superioridad independiente sin holdout externo. No reabrir D4, ILR, síntesis o fallback descartados sin nueva justificación.

Etapas: diagnóstico del candidato; diseño y congelación; búsqueda; comparación espacial y académica; ajuste final si elegible; verificación de carga/paridad y persistencia sin activar. Si no mejora, conservar referencia anterior. Si fase 5 no produce candidato, revisar bloqueo y definir explícitamente la referencia antes de ejecutar fase 6. El release mejor elegible y el objetivo académico son decisiones separadas; fase 7 valida antes de promoción.

## Menú

2 → 1 → 1/2/3 = entrenamiento ordinario M1/M2/ambos; 2 → 2 → 1/2/3 = fine-tuning. Los tres accesos se muestran, pero permanecen bloqueados hasta implementar su flujo; M2 y ambos corresponden a otra rama. Navegación no crea logs de entrenamiento. No se cambia preparación, algoritmos, fuentes ni modelos activos en esta etapa.

## Orden

1. Documentar y separar menús.
2. Implementar diagnóstico de evidencias 3 → 6 (solo lectura de entradas).
3. Revisar inventario real y competencia en curso.
4. Aprobar limpieza; reorganizar generación futura de logs/resultados.
5. Diseñar y ejecutar búsqueda focalizada con estadísticas reales.
6. Validar y preservar el candidato definitivo de M1; congelar su evidencia.
7. Abrir rama propia para el refinamiento integral de M2 (EDA, datos, metodología, entrenamiento, fine-tuning y validación).
8. Solo tras el cierre de ambos modelos, reanudar E4/E5 del empaquetado definitivo y la validación integrada. Ver [plan de cierre integral](../scientific/continuity/2026-11-26/PLAN_CIERRE_INTEGRAL.md).


## B/6.1–6.2 — diseño inicial posterior al diagnóstico

Recuperar únicamente los parámetros sellados de los cinco folds de fase 5 por familia RF/HGB/CatBoost, verificar identidad y predicciones OOF. No usar algorithm.json/final_params para iniciar búsquedas exteriores. Los centros, elegidos previamente en el TRAIN de cada mismo fold, sirven de referencia de investigación; el TEST externo ya observado no constituye holdout independiente. Reutilizar los espacios originales y sus tratamientos aprobados: restringir enteros/flotantes lineales a ±25% del ancho original, logarítmicos a [centro/2, centro×2], siempre dentro del rango original; preservar categorías. El objetivo interno propuesto es 65% RMSE normalizado, 25% MAE de cola (umbral q90 del TRAIN interno), 10% MAE global, normalizados por error de baseline mediana TRAIN con piso 1 ppm; si no hay cola en VALID, renormalizar los pesos disponibles y reportar soporte cero. No eliminar extremos ni realizar transformaciones a partir del TEST. 16 intentos por familia/fold, cinco folds interiores, máximo 1200 ajustes internos y 15 externos en el primer bloque; presupuesto independiente de extrapolación, estabilidad, protocolo académico y ajuste final, no autorizados aún. Pruning propuesto 4 startup y 2 folds warmup. No se ha conectado todavía el ejecutor. Recuperación de parámetros: python -m lithiumscope.model_1.fine_tuning.parameter_recovery. Los centros reales quedan pendientes de lectura local; no se inventan ni se modifican config/model_1.yaml y los checkpoints. Antes de ejecutar, verificar la salida y congelar la política; nueva búsqueda con contrato propio, sin resumir estudios anteriores. Los resultados externos siguen sujetos a las guardas de fase 5.


## B/6.3 — motor de búsqueda interna

`spatial_protocol.py` valida la alineación y la asignación exterior congelada, impide grupos compartidos y entrega vistas independientes de TRAIN. `optimization.py` recibe solo TRAIN de un fold, materializa cinco particiones internas espaciales y usa la fábrica y el mecanismo de ajuste existentes. TPE serial, poda por mediana, componentes de la función objetivo registrados por fold interno y SQLite dedicado por familia/fold; contrato de identidad incluye datos, grupos, particiones, centro, esquema, dispositivo, política, código y versiones. Se reutiliza `run_bounded_study` sin contar ensayos podados/fallidos como completos ni superar presupuesto. Exclusión de escritores mediante lock; recuperación de locks abandonados y trials RUNNING requiere revisión explícita. Reanudar una búsqueda no garantiza secuencia idéntica de propuestas TPE a ejecución ininterrumpida; conservar la evidencia real. No se ha conectado al menú ni al ejecutor de predicción exterior; no se han iniciado fits de producción ni cambiado guardas. Tests sintéticos agregados, pendientes de ejecución local.


## B/6.3–6.5 — evaluación externa y comparación inicial

`outer_evaluation.py` recibe el cohort verificado y la asignación original; reconstruye y compara los índices exactos antes de ajustar. Usa exclusivamente los parámetros seleccionados por la búsqueda interna del mismo fold, ajusta en TRAIN y predice TEST una sola vez por checkpoint válido. Registra intención antes del fit; un checkpoint inválido o intención sin resultado requiere reconciliación explícita, no un fit automático adicional. Se reusan checkpoints sellados con identidad de datos, política, centros, esquema y dispositivo. El resultado no contiene hiperparámetros finales de cohorte completa. `comparison.py` exige las tres familias, comprueba ambos baselines regenerados contra la fase 5, conserva predicciones y ranking completos, diferencias SSE pareadas frente a fase 5, y aplica las tres guardas originales sin relajar condiciones. El resultado es evidencia de desarrollo, no release. Pendientes orquestación, exportación/manifest de ejecución, validación de recuperación local, diagnóstico de robustez/estrategias extrapolativas y protocolo académico; sin fits de producción ni activación. No se altera config/model_1.yaml.


## B/6.3–6.5 — orquestación y preparación interactiva

`preflight.py` verifica la competencia, diagnóstico, 15 checkpoints de parámetros, fuente/config M1 congeladas, snapshot, EDA y referencias; compara la evidencia viva con fase 5 y valida los centros contra el espacio local. `pipeline.py` publica la preparación de cero fits en results/model_1/fine_tuning/preflight_*/preflight.json. Menú 2 → 2 → 1 ejecuta solo esa preparación con log de operación; M2/ambos siguen pendientes. El ejecutor espacial queda implementado pero bloqueado por el contrato execution_authorized=false. Identidad del run ligada a preflight, código y dispositivo; checkpoints exclusivos, comparación de las tres familias y exportación consolidada CSV/Excel/JSON con hashes y sin persistir estimador. Sin ajuste global ni promoción. Las pruebas nuevas y la ejecución de la preparación están pendientes de validación local; extrapolación/robustez y protocolo académico aún no implementados.


## B/6.4 — hipótesis de extrapolación química directa

Fase 4/4B ya ensayó corrección Ridge acotada sobre HGB/XGB y fallback RF con soporte químico. La referencia ridge_high_support no superó todas las guardas; no se reabre ni se copia como candidato elegible. Nueva hipótesis de desarrollo: una relación regularizada directa entre los 22 predictores químicos originales (óxidos y trazas, sin coordenadas ni categorías) y Li puede extrapolar fuera del rango de etiquetas TRAIN. No implica mecanismo geoquímico causal ni garantiza transferencia. Se usan mediana, indicadores de ausencia y escalado ajustados en TRAIN; columnas constantes/no observadas se excluyen en cada ajuste. Se comparan seis perfiles declarados (Ridge alpha 1/10/100 × objetivo identidad/log1p) mediante el objetivo interno de B/6 y GroupKFold. Presupuesto separado: 150 ajustes internos y 5 externos como máximo; no se usan observaciones sintéticas, no se cambia fuente/partición, no se reutiliza el TEST para seleccionar perfiles. Se proyectan negativos a cero, se rechazan predicciones no finitas y no se limita artificialmente al máximo TRAIN. Evidencia por fila de cobertura química, rangos marginales, extrapolación de etiqueta y proyección; no equivale a soporte multivariado ni incertidumbre calibrada. El candidato es experimental separado de las tres familias prioritarias; faltan persistencia/guardas integradas y revisión de robustez antes de habilitar ejecución. Sin fits reales, sin promoción. El preflight registra el contrato adicional.


## B/6.4–6.5 — integración del candidato químico

El candidato Ridge químico se integra como cuarto candidato experimental, no reemplaza RF/HGB/CatBoost. Checkpoints sellados por fold con identidad de datos, partición y política; la intención se escribe antes de iniciar la rejilla, y una interrupción sin resultado completo bloquea la repetición automática del fold. Se conservan perfiles, soporte por fila, predicciones y métricas. La comparación exige las cuatro familias y aplica las tres guardas originales; Ridge se compara de forma pareada con RF de fase 5 (control explícito, no predecesor de la misma familia). Se exportan además checks de referencia descriptivos de todos los candidatos, incluso los rechazados en guardas anteriores, y atribución de errores por fold, grupo, fuente, cola y peores filas. Es un análisis de robustez descriptivo; no constituye prueba multisemilla, perturbaciones físicas ni incertidumbre calibrada. Presupuesto total: 1350 ajustes internos y 20 externos como máximo; sin fit final ni activación. Ejecución sigue bloqueada hasta validación local. Los checkpoints de Ridge recuperan folds completos, no trials individuales.


## B/6.6 — protocolo académico separado

Se reconstruye la población académica histórica de 3263 filas (rango objetivo percentiles 2.5–97.5 antes de QC, definido previamente sobre la fuente congelada). Se verifica su identidad contra la cohorte canónica y el piloto académico, y se alinean por fila/verdad/grupo/fold las referencias académicas HGB y ridge_high_support del archivo 4B sellado. KFold aleatorio 5×5, shuffle=True, semilla exterior 42 e interior 42+fold. No se utilizan hiperparámetros de folds espaciales: nuevas búsquedas TPE de RF/HGB/CatBoost con espacios originales y tratamientos TRAIN, objetivo RMSE medio interno y 16 intentos por fold exterior (1200 ajustes internos, 15 exteriores como máximo); SQLite separado por familia y fold. Es un presupuesto inicial distinto de los 100 trials del benchmark publicado. El benchmark registrado OASIS usa 681 filas, RMSE 5.361 y R² 0.499; no hay predicciones originales disponibles, por tanto no hay comparabilidad directa ni superioridad estadística demostrada. Se reporta superposición espacial y selección histórica de cohorte por objetivo, sin presentarla como holdout independiente. No se conecta todavía al ejecutor exterior ni al menú; falta integrar resultados, validación local y congelar autorización. No se usa Ridge químico en este bloque inicial académico; se mantiene como hipótesis espacial independiente. Sin fits reales ni promoción.


## B/6.6 — evaluación y evidencia académica

Se integra la preparación académica en el preflight sin fits. `academic/evaluation.py` verifica el KFold congelado, optimiza solo el TRAIN exterior, y guarda cada predicción exterior en checkpoints sellados ligados a la selección interna; la intención de fit impide repetir automáticamente ajustes interrumpidos. `academic/evidence.py` compara los tres candidatos con piloto, HGB canónico y ridge_high_support mediante identidades pareadas y conserva controles/candidatos, métricas, parámetros y el benchmark publicado separado. `academic/pipeline.py` mantiene una ejecución independiente, con manifiesto y Excel/CSV/JSON en results/model_1/fine_tuning/academic_<id>/evidence. Ambos puntos de entrada permanecen bloqueados por autorización. La firma específica de preflight añade hashes de los módulos fine_tuning y dependencias académicas/exportadores sin modificar la firma histórica de entrenamiento. No se usa la evidencia académica para autorizar release espacial ni se presenta superioridad estadística directa. Pendientes pruebas locales, estabilidad multisemilla, sensibilidad física y decisión B/6.7; cero ajustes de producción.


## B/6.7 — estabilidad, sensibilidad y nominación de desarrollo

Semillas fijadas 42, 43 y 44 para RF/HGB/CatBoost con los parámetros ya seleccionados en cada TRAIN exterior; Ridge determinista se repite solo una vez. Se realizan como máximo 50 ajustes adicionales (45 árboles + 5 Ridge), sin reoptimización. La semilla 42 comprueba reproducción numérica (rtol/atol 1e-8) y ejecuta las 16 perturbaciones físicas sintéticas existentes por fold/candidato (320 evaluaciones de predicción, sin ajustes adicionales). Checkpoints sellados con intención y parámetros, separados de búsqueda original. Se aplican las guardas originales a cada repetición; se requiere reproducción de la semilla base y evidencia física completa, no un umbral de tolerancia física inventado. Se conservan fallos/unavailable y no se confunde una prueba ejecutada con robustez física certificada. Nominación de desarrollo: ordenar candidatos que pasen todas las guardas y comprobaciones por RMSE medio original, MAE medio, R² descendente e identidad. Ridge no se presenta como multisemilla. Académico no habilita selección espacial. Sin candidato elegible, no hay nominado. Presupuesto acumulado 2550 internos + 35 exteriores + 50 robustez = 2635 ajustes máximos, sin ajuste final. Menú sigue solo preflight, autorización falsa; validación local y consolidación de ambos informes pendientes. No se autoriza release ni fit final sin revisión y validación independiente.


La consolidación B/6.7 verifica los conjuntos completos de archivos y sus hashes de ambos protocolos, fuente/firma de código/preparación/dispositivo compartidos y la coherencia de la nominación espacial. Publica summary_<id>/summary.json, development_report.xlsx y manifest.json, sin reentrenar ni modificar las conclusiones de cada protocolo. Los objetivos numéricos académicos se informan por separado. El orquestador de campaña completa exige autorización explícita en ambos contratos (actualmente false). Sigue pendiente validación local del código, preflight real, evaluación de sensibilidad y posterior B/7. No se autoriza entrenamiento final ni promoción.


## Auditoría de implementación — bloque 1

La recuperación de un fold ya completado carga el estudio existente con `load_study` y valida su contrato, presupuesto consumido y evidencia interna sin invocar `run_bounded_study`; una base ausente, vacía o incompleta no puede generar nuevos trials. Aplica a ambos protocolos. El preflight registra hashes de todos los artefactos del EDA revisado, archivo 4B y snapshot, además de app/resources actuales (no se exige que coincidan con configuración operativa histórica). Identidad de ejecución incluye versiones, Python y presupuesto de CPU; antes de cada familia y publicación se verifica código/entorno/insumos. Se bloquea también la entrada interna de ejecución espacial. Pruebas pendientes de ejecución local; no se inicia entrenamiento ni se cambian las guardas.


## Auditoría de implementación — bloque 2

`execution_support.py` integra el planificador central por familia y por semilla de robustez, con ejecución secuencial, estimación de memoria (incluye margen de copia TRAIN de tratamientos) y conteos reales del presupuesto contractual, sin incluir optimización final inexistente. Ridge tiene estimación propia de matriz química e indicadores. El plan es una estimación, no un límite físico de RAM/VRAM. Los logs de operación existentes monitorizan recursos; los runs guardan rutas relativas hacia operation.log y resources.jsonl. Progreso explícito de familia, fold, trials terminales, perfiles Ridge y semilla; no equiparar trials terminales a fits realizados. Locks exclusivos registran PID, host y hora UTC; se conservan tras caída abrupta, no hay desbloqueo automático ni repetición de ajustes inciertos. En cancelación se propaga la excepción y se libera el scope/lock propio; checkpoints e intenciones permanecen. Se añaden pruebas sintéticas de presupuesto, cancelación y progreso. Ejecución sigue bloqueada; falta comprobar preflight y pruebas locales, reconciliación manual documentada y revisar los contratos de evidencia publicados.


## Auditoría de implementación — bloque 3

Las métricas espaciales de ranking se recalculan a partir de las predicciones OOF antes de aplicar guardas; un valor finito pero incompatible se rechaza. La publicación exige cardinalidades/identidades únicas de candidatos, folds, OOF, baselines, referencias, repeticiones, sensibilidad, soporte Ridge y nominación; el protocolo académico verifica población, controles, folds y comparaciones. Los reportes de búsqueda se validan contra el presupuesto declarado, estados terminales y soporte de validación interna. No se escribe un manifiesto completo si faltan estas evidencias. Se registra release_eligible=false explícitamente también en el manifiesto espacial. Pruebas focalizadas agregadas; no ejecutadas. Pendiente validación local integral del fine-tuning y preflight de cero fits; autorización permanece falsa.


### Validación local antes de autorizar ejecución

En feat/m1-fine-tuning, actualizar mediante git pull --ff-only. Ejecutar primero `python -m pytest tests/scientific/evaluation -k "m1_refinement or m1_academic_refinement or m1_chemical_extrapolation or m1_fold_diagnosis" -q` y `python -m pytest tests/architecture/contracts/test_refactor_menu_contract.py -q`. Si ambas pruebas pasan, ejecutar menú 2 → 2 → 1 y conservar el preflight.json o reportar el error exacto. El menú informa incompatibilidades sin activar entrenamiento y puede generar un informe de preparación y logs. Las pruebas usan fixtures sintéticos y no sustituyen la validación completa mediante opción 5. No se habilita la campaña ni se repite la competencia histórica. La revisión estática inicial no certifica ejecución funcional.

## Layout v2 y continuidad posterior a fase 6

Campaña original concluida. Productores usan storage_layout.py y referencias históricas mediante canonical_reference. Preflights, diagnostics, parameters, runs/spatial, runs/academic y summaries separados; mutex estable. Configuración especializada externa y validada, preflight registra contenido/hash. Ridge directo experimental, sin nominación. Ver [cierre, hallazgos y migración](../scientific/continuity/2026-11-26/M1_FASE6_CIERRE_Y_CONTINUIDAD_20261129.md). No lanzar otra campaña sin nueva identidad revisada.
