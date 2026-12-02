> **28/11 — validación local fase 5:** commit de ejecución dad0ef4; 18/18 pruebas focalizadas (47.85 s) y preflight real sin ajustes aprobados. Habilitada ejecución local menú 2 -> 1; entregar consola y carpeta de ejecución completa. Si existe candidato, revisar artefacto y evaluar metodología en protocolo académico separado antes de cerrar fase 5. Sin workflows, promoción, cambios en M2 o datos. [Contrato y salida](M1_FASE_5_REFERENCIA_CANONICA.md).

> **28/11 — fase 4B cerrada; fase 5 reformulada y aprobada:** [resultados 4B](M1_RECUPERACION_ESPACIAL.md), [candidato canónico](M1_FASE_5_REFERENCIA_CANONICA.md). 8/8 pruebas, 10 fits, 7/7 hashes; guardas espaciales fallidas. No repetir recuperación. Auditoría inicial RF/CatBoost y demás familias realizada; guarda espacial conectada al flujo 2 -> 1; pendiente preflight local, pruebas y cierre del contrato antes de ejecutar. M2/main/datos/producción congelados. Esta actualización prevalece sobre comandos y estados históricos inferiores.

> **28/11 — preparación final M1 implementada:** [nuevo flujo 5 > 2 > 1](M1_PREPARACION_FINAL_20261128.md), [EDA completado](M1_REFINAMIENTO_FINAL_EDA_DATOS_20261128.md). Decisiones de retiro condicionadas a verificación local, recuperación original y cuatro contratos TRAIN-only. Suite y ejecución local pendientes; no ejecutar campañas históricas ni evaluación hasta revisar resultados. M2, producción y main congelados.

> **Salud del código (prioridad vigente):** refactorización de `datasets` implementada sin carpetas `_legacy`, imports canónicos, validación integral diferida por indicación del usuario. Revisar los siguientes módulos uno por uno. No ejecutar ni consultar workflows; suspender experimentos y mantener main/M2/modelos/datasets congelados. La mejora del menú 5 y la suite completa local quedan para el cierre autorizado de arquitectura. Ver [M1_SALUD_CODIGO_DATASETS.md](M1_SALUD_CODIGO_DATASETS.md).

# Continuidad científica — LithiumScope, 26 de noviembre de 2026

> **Estado vigente M1 — optimización integral:** [Plan](M1_PLAN_OPTIMIZACION_INTEGRAL.md) aprobado; fases 1–3 cerradas. [Integración](M1_INTEGRACION_METODOLOGICA.md): 124 pruebas, 90 ajustes y 6 hashes verificados; ningún candidato elegible. [Recuperación espacial](M1_RECUPERACION_ESPACIAL.md) fase 4B implementada: soporte químico TRAIN y respaldo RF, 10 fits nuevos, 130 pruebas esperadas. Pendiente `lithiumscope.experiments.model_1.integral.spatial_recovery`. Fase 5 bloqueada hasta revisión, fine-tuning no iniciado. [state.json](state.json) → `m1.integral_optimization`. M2, datos, producción y main congelados.

> **Cierre histórico del laboratorio de datos:** [M1_CIERRE_DATOS_RESULTADOS.md](M1_CIERRE_DATOS_RESULTADOS.md) cierra fases 5–6: 85 pruebas, 15 fits, nueve hashes verificados. Mejor descriptivo C2 7.053262/.633404, no cumple objetivo RMSE ni guarda de cola. Conservar A; ninguna fila nueva aprobada. Fase 7 no ejecutada. [Fuentes y metodología](M1_FUENTES_Y_CIERRE.md) y [state.json](state.json). No repetir campañas; M2 congelado.

> **Registro histórico — cierre de refinamiento M1:** [M1_EXPANSION.md](M1_EXPANSION.md) (última sección) y [state.json](state.json) prevalecen sobre las notas históricas siguientes. Campaña académica final completa: 47/47 pruebas focalizadas, 35 ajustes de árboles y 20 estimadores locales, siete hashes verificados. Mejor RMSE medio académico 7.074911 ppm, R² medio .631231 (HGB combinado); objetivo OASIS parcialmente alcanzado (RMSE <5.361 pendiente; R² >.499 superado). CatBoost H lidera RMSE espacial experimental 111.579554 ppm. No repetir campañas históricas ni promover modelos. Siguiente línea: evaluar adquisición dirigida de datos independientes y congelar protocolo antes de nuevos ajustes. M2 congelado. Última suite completa anterior a expansión: 1002 aprobadas, 3 omitidas, 0 fallos, cobertura 57.05%; no equivale a una suite completa posterior. No hay nueva ejecución local requerida por el cierre documental.

**Entrada canónica para retomar el trabajo en otro chat.** Leer este documento, 
RESULTADOS.md, PLAN_CIERRE.md y EVIDENCIAS.md antes de modificar el código.
Rama: `feat/m1-targeted-data-refinement`. Base de esta documentación: 
`f97a2daf9266e6dae2206870988bfea122892ebf`. Main permanece en 
`a3b77a02d98e626558b81163d94fcf92da1ddfb5`. No fusionar ni publicar sin aprobación.

## Actualización de cierre anterior (26/11; registro histórico)

**[CIERRE_EXPERIMENTAL.md](CIERRE_EXPERIMENTAL.md) registra el cierre anterior; el estado vigente de M1 está en la actualización superior.** Fases 0 y 1 completas; fase 2 cerrada como cribado validado y decisión aprobada de no incorporar datos. Fases 3 y 4 cerradas sin ejecución ni fit adicional; se conservan los RF de 25/11. Suite: 1001/1004 aprobadas, 3 omitidas, cero fallos/errores, cobertura 57.02%. Comparador global complete. Página 2 validada. Restan PDF final con evidencia recuperada, reconstrucción y cierre operativo de fase 6. No publicar ni fusionar.

## Decisiones vigentes

- Objetivo principal: superar descriptivamente el release con validación espacial
  defendible y evidencias reproducibles. OASIS es una referencia académica, no
  un test compartido. No perseguir mejoras indefinidas.
- M2: conservar candidato Random Forest de 25/11, 706 muestras y 170 predictores.
  No reentrenar ni buscar nuevos tratamientos. Completar posprocesamiento de
  evidencia histórica y SCL sin ajustar modelos.
- M1: mantener la cohorte real de 3420 filas y 244 grupos como referencia congelada.
  El RF actual está guardado; balanceo 2700 y selección interna son alternativas
  experimentales, no artefactos de producción. Mantener 2043 filas reales
  equivalentes como mínimo propuesto, no requisito oficial.
- La adquisición de GEOROC, EDA y preparación son responsabilidades independientes.
  Reutilizar caché validada. No descargar ni repetir análisis completos sin necesidad.
  No mezclar automáticamente candidatos con el dataset de entrenamiento.
- No alterar archivos originales, no reconstruir OOF inventando identidades,
  no sustituir evidencia de desarrollo por validación externa independiente.
- No ejecutar otra vez campañas 45/21 configuraciones ni piloto OASIS completado.
  Conservar resultados desfavorables, no solo los mejores.
- Mantener arquitectura por módulos, máximo 300 líneas por archivo Python
  y 20 archivos Python por directorio; pruebas y documentación sincronizadas.
- Consola: conservar resumen aprobado, progreso de pytest en una línea y
  limpieza previa al resumen. Último test completo: 987/984 aprobados/0 fallos/
  0 errores/3 omitidos; cobertura 57.08%, commit b964ab3. La revisión f97a2da
  de línea dinámica no se ha validado todavía en CMD real.
- El release se reinstaló localmente durante la búsqueda de OOF; no asumir que
  la versión activa coincide con los candidatos. La demo debe mostrar identidad
  de cada modelo, estado y hash. No activar automáticamente candidatos.

## Rutas del menú actuales

| Ruta | Operación |
| --- | --- |
| 5 > 1 > 1 | EDA M1 y perfiles secuenciales de fuentes locales; no adquisición |
| 5 > 2 > 1 | Preparación y tratamientos M1 |
| 5 > 3 > 1 | Tests completos |
| 5 > 3 > 2 | Comparación de versiones guardadas |
| 5 > 3 > 3 | Evaluación de tratamientos; no repetir campañas cerradas |
| 1 > 2 | Demostración integrada y PDF |

## Estado de la evidencia

El archivo ZIP de respaldo conserva 158 adjuntos originales disponibles en la
sesión de trabajo, con SHA-256 individual, 191321208 bytes originales.
El ZIP pesa 30459757 bytes. SHA-256:
`275890d4065cc409579a2ea45aec2d130a6a07295304693a36d22836f91fba0b`.
El inventario dentro del ZIP tiene SHA-256
`07d73a023c56f6381ab13d238bc892984ad1f6cf243889b204064e36e82d2861`.

**El ZIP no está subido a GitHub.** El repositorio es público; los originales
incluyen datos de terceros, rutas locales e información de entorno. La conexión
remota estaba desconectada y el conector GitHub no acepta un archivo del entorno
de trabajo directamente. Se entregó el ZIP verificable al usuario. Conservarlo
en almacenamiento privado; no publicar datos brutos sin revisar permisos.
Aquí quedan los resultados agregados, hashes críticos y plan de restauración.
No afirmar que un archivo está disponible en el repositorio solo porque aparece
en el inventario. No solicitar de nuevo lo ya archivado si el ZIP está accesible.

## Referencias de implementación

- [Ciclo de datos](../../../models/DATA_LAB_LIFECYCLE.md)
- [Refinamiento focalizado](../../../models/M1_REFINAMIENTO_FOCALIZADO.md)
- [Consola de tests](../../../models/TEST_CONSOLE.md)

Siguiente paso: restauración verificada, comparador por identidad y recuperación
de informes M2. Las fases 1–6 fueron aprobadas posteriormente, con precisión de fase 5:
recuperar ambas etapas de decisión aun con dominio insuficiente y mantener
etiquetas de alcance breves. Fase 6 es solo validación. Publicación, promoción
y merge no autorizados. Experimentos y fit final siguen condicionados a evidencia.

## Implementación posterior a la aprobación

- Decisión integrada: selección exploratoria y segunda etapa siempre visible.
- Comparador M1: identidad congelada completa y resultados por fold; R² global
  e intervalo agrupado. Comparador M2: referencia reconstruida a corte 21.6 ppm
  separada de métricas publicadas de protocolo propio.
- Restaurador de los 14 archivos críticos a resultados locales, sin sobrescribir.
- Anexo dinámico: comparación reconstruida y piloto académico recalculado
  desde predicciones, sujeto a identidad.
- Sin reentrenamiento, merge o release. Queda probar el código y recuperar
  posprocesamiento M2 en el entorno local. No se ha ejecutado en ese equipo.

## Ejecución local pendiente del cierre anterior (registro histórico; no repetir por defecto)

1. Actualizar la rama con `git pull --ff-only`.
2. Menú 1 > 2: regenerar PDF con las comparaciones restauradas (run 20261126T141852_5f6cc5d4) y verificar los anexos y la página 2.
3. Comprobar reconstrucción a partir de artefactos congelados y cerrar fase 6. Revisar resultados y decidir release por separado.

Las restauraciones, suite, comparación y auditoría de candidatos ya se ejecutaron. No repetir por defecto. El detalle de los skips, los hashes y las limitaciones está en CIERRE_EXPERIMENTAL.md.

**28/11 — evaluación integral de tratamientos:** [protocolo final M1](M1_PREPARACION_FINAL_20261128.md). Menú 5 > 3 > 3 > 1, sin modos intermedios; 240 ajustes diagnósticos HGB/RF previstos sobre 120 contratos. Resultados pendientes. M2 y producción sin cambios.

**28/11 — cierre científico de datos M1:** [protocolo e implementación](M1_CIERRE_CIENTIFICO_DATOS_20261128.md). 240 ajustes anteriores reutilizados, 90–100 nuevos previstos, auditoría bibliográfica y recomendaciones por familia. Ejecutar 5 > 3 > 3 > 1. Integración y 4B aún pendientes.

**28/11 — campaña de cierre revisada:** 100/100 ajustes nuevos y 240 reutilizados, 13/13 hashes íntegros. Mantener los 33 predictores de referencia; no hay nuevos tratamientos admitidos. Sensibilidad bibliográfica completada con limitación de independencia. Siguiente: validación integral del software y revisión de compatibilidad de 4B; no repetir campañas de datos.

**28/11 — validación posterior al cierre:** 1324/1327 aprobados, 0 fallos/errores, 3 omisiones conocidas, 8/8 comprobaciones. Fuente: consola local. Cierre de datos mantenido; siguiente acción: revisar compatibilidad 4B, sin reabrir tratamientos.

**28/11 — transición al entrenamiento 4B:** [protocolo de recuperación espacial actualizado](M1_RECUPERACION_ESPACIAL.md). Preflight de contrato y cierre exactos, RF reciente como control adicional, diagnóstico bibliográfico sin nuevos predictores. Diez ajustes previstos; ejecución local pendiente. Sin reabrir datos.


## Rama de preparación de fase 6 (28/11)

`feat/m1-fine-tuning` deriva del merge de la fase 5 a main (beba274). La competencia que sigue en curso pertenece a feat/training-refinement; no cambiar el checkout hasta que finalice. En la rama nueva se documentaron la [arquitectura M1](../../../architecture/M1_FINE_TUNING.md) y el [ciclo de vida de evidencias](../../../operations/EVIDENCE_LIFECYCLE.md), se separaron los menús (2 → 1 entrenamiento / 2 → 2 fine-tuning), y se habilitó el diagnóstico local 3 → 6. El diagnóstico no borra, mueve ni entrena. Las operaciones destructivas y el fine-tuning están bloqueados. Los resultados de fase 5 aún no se han recibido; la definición científica de fase 6 sigue pendiente. Sin workflows en ramas de trabajo. Pruebas focalizadas escritas, pendientes de ejecución local.


**Precisión aprobada 28/11 — [plan vigente de cierre integral](PLAN_CIERRE_INTEGRAL.md):** hito A/E1 diagnóstico implementado, pendiente validación e inventario local; hito B/fase 5.4 competencia M1 en curso según usuario, resultado aún no recibido. E2 limpieza y E3 organización después de revisar inventario; detener la ampliación del flujo tras E3. Fases 6 y 7 de M1, luego hito C refinamiento integral de M2 en rama propia, y finalmente hito D validación integrada, E4 empaquetado definitivo, E5 verificación y release autorizado. Informar siempre etapa actual y evidencia, sin confundir implementación con validación.


**Arquitectura de almacenamiento aprobada:** [STORAGE_ARCHITECTURE.md](../../../operations/STORAGE_ARCHITECTURE.md). A/E1: inventario ampliado a raíces antiguas, cachés y directorios desconocidos; incluye diagnóstico de sesiones. Centralización inicial de caché implementada, pruebas pendientes. Reorganización CLI aprobada pero pendiente de verificar imports; limpieza y migración pendientes del diagnóstico local. B/5.4 sigue en curso según último reporte. Sin ejecución de workflows ni modificación de la rama de entrenamiento.


**A/E3.3 — layout de logging aprobado:** nuevas sesiones y operaciones con manifiestos, índice reconstruible, errors.log bajo sesión, y recursos por operación. A/E3.2: cierre con maintenance.json y temporales propios; migración histórica, retención E2, preboot y runner de tests pendientes. Pruebas locales pendientes. A/E1 y B/5.4 permanecen abiertos.


### Evidencias locales recibidas — 28/11/2026

B/5.4: competencia `training_20261128_113054_m0300_84bb154a` (commit `6e409ffe`), seis familias evaluadas, 3420 filas y 244 grupos; preflight aprobado; estado parcial con cero candidatos elegibles. RF es ganador relativo (RMSE medio 82.310168), CatBoost menor RMSE global (143.397312) de la competencia. Pendiente auditoría de OOF, guardas, hiperparámetros y checkpoints con carpeta completa; no activar modelo ni relajar guardas. A/E1.3: validación `20261128T173441Z_b2118ece784b4d349a15f3ff779b6318` del commit `81893f9`: 1374 aprobados, un fallo unitario y cuatro omitidos de 1379, 306 módulos, ocho comprobaciones aprobadas, 57.74% cobertura, 27 rutas protegidas sin cambios. El fallo se origina en doble de export_workbook sin argumento include_index; se corrige el doble y se verifica explícitamente el índice, sin cambiar lógica científica. Reejecución pendiente. E1 inventario 3 → 6 aún no recibido; preservar ejecución M1, sesión y validación. E2/E3 sujetos a inventario; E4/E5 diferidos.


### Diagnóstico posterior a competencia — B/5.4

En las predicciones archivadas de 4B, los cinco folds tienen 684 observaciones; las nueve concentraciones >696 ppm se concentran en fold 5 (máximo 4160 ppm). La referencia RF histórica atribuye 98.59% del SSE al fold 5; igualdad de métricas recientes no acredita identidad de predicciones. Se implementa diagnóstico sin fit, alineado por fila/posición/grupo/fold/verdad con el snapshot y archivo 4B verificados. Recalcula métricas del ranking, atribuye SSE por fold/grupo/fuente y rango de Li, compara predicciones con referencias y describe desplazamientos de variables TRAIN/TEST. No altera particiones ni guardas. Ejecutar desde raíz: `python -m lithiumscope.model_1.fine_tuning.diagnostics.diagnosis --run-id training_20261128_113054_m0300_84bb154a`. Salida en results/model_1/fine_tuning/diagnosis_*/ con Excel, CSV y manifiesto. Pendiente ejecución local; evidencia exploratoria del TEST externo de desarrollo, no holdout independiente ni autorización de selección basada en TEST. A/E1.3: inventario reportado partial, 14673 archivos, 2229 vínculos, 0 tests propuestos; falta recibir carpeta de auditoría. Prueba focalizada con 8 aprobados y 2 errores de setup por TEMP Windows; corrección 3b60d5e pendiente de validación.


### Diagnóstico de folds verificado — 28/11/2026

La ejecución `diagnosis_20261128T181658Z_b30f7f5e` está completa: se verificaron los 11 hashes de salida entregados; los 16 hashes de entrada están registrados en el manifiesto (no se han recibido todos los insumos originales para volver a verificarlos independientemente). 13/13 tests focalizados aprobados. Los cinco folds tienen 684 TEST y 2736 TRAIN; fold 5 tiene máximo TRAIN 696 ppm y TEST 4160 ppm, nueve observaciones >696 ppm de GEOROC en dos grupos (8 en g_151_218 y 1 en g_152_218). RF: fold 5 concentra 98.5858% del SSE, las nueve observaciones 97.5763%, los dos grupos completos 98.2033%. RF reciente coincide numéricamente con archived_rf (máxima diferencia 1.705303e-13 ppm), sin prueba de reutilización de checkpoints. HGB y CatBoost son candidatos de investigación complementarios, no modelos elegibles. CatBoost reduce RMSE global a 143.397312 pero excede referencia 141.510029; RF tiene mejor RMSE medio 82.310168 y MAE 15.303595. No modificar el protocolo ni eliminar extremos; objetivo de ajuste solo con TRAIN/validación interna, diagnóstico externo exploratorio, sin holdout independiente. A/E1: inventario recibido, 11 hashes de salida verificados, estado parcial, 52 referencias no resueltas, dos incidencias de registros; no autorizar limpieza aún. Próximo: fijar plan B/6 antes de nuevos fits y resolver inventario/CLI en A. Validación integral posterior a la corrección pendiente.

**Continuidad vigente (29/11/2026):** [Registro de pendientes](PENDIENTES_VIGENTES.md), [plan integral](PLAN_CIERRE_INTEGRAL.md) y [auditoría de configuración](../../../operations/CONFIGURATION_AUDIT.md). Las tareas pospuestas tienen condición explícita de desbloqueo; no actualizar el checkout mientras se ejecuta fase 6 M1.
