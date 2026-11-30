# M1 — decisión aprobada: selección y reducción de datos

Fecha: 29/11/2026 (Chile). Rama: feat/m1-fine-tuning. Base de revisión: d424a1b. Estado: **plan aprobado y documentado; implementación y entrenamiento pendientes**. Esta decisión sustituye la prioridad de expansión B08 de los registros previos; sus evidencias siguen siendo históricas.

## Evidencia y diagnóstico

- Memoria OASIS, §§7.3.3–7.3.4 y 7.5: 2635 registros iniciales, 787 con Li válido, 681 finales; recorte Q2.5–Q97.5 del objetivo y SUM(no water) 94–102; KFold aleatorio anidado 5×5. RF: RMSE medio 5.361 ppm, R² medio .499. No se dispone de datos/splits originales suficientes para replicación exacta. El recorte previo restringe la población evaluada; la partición aleatoria puede compartir dependencias geológicas. No calificar fuga comprobada ni atribuir toda la brecha a estas diferencias. Fuente documental interna, no bibliografía pública del proyecto.
- LithiumScope: histórico interno 1120 muestras, máximo 597.1 ppm; ampliado 3420, 2744 GEOROC y 676 Mamani09, mediana 15, Q75 21.6, Q95 44, Q99 240, máximo 4160 ppm. La heterogeneidad y la cola hacen que cantidad no equivalga a información.
- B07: 9/9 extremos Macusani y 47/48 del grupo del fold 3 fuera del soporte químico TRAIN. B11: 40/40 fits verificados; RF A RMSE OOF global 75.353906, R² .787320, MAE 12.508429; RF C RMSE 75.522281, D 80.597004. Dos grupos (25+48 filas, no 73 errores individuales seleccionados) concentran 94.89% SSE; 89 filas Li>=100 concentran 92.50%. Macusani [30009] repartido entre folds 4/5; independencia por depósito no certificada.
- Campaña académica anterior (3263 filas): HGB combinado RMSE medio 7.074911, R² .631231, MAE 3.892598; 130 predictores frente a 33 reducen RMSE 2.28% respecto al canónico. Objetivo R² superado numéricamente, RMSE no; reducción requerida ~24.2% respecto de 7.074911. No comparar métricas globales espaciales con promedios académicos ni declarar superioridad entre poblaciones distintas.

Fuentes internas: [B07](M1_FASE6_DIAGNOSTICO_QUIMICO_B07_20261129.md), [B11](M1_AUDITORIA_CICLO_DATOS_B11_20261129.md), [expansión y campaña académica](M1_EXPANSION.md), comparación histórica de la biblioteca y memoria original.

## Cierre de adquisición ratificado

La búsqueda y ampliación ya se cerraron el 26/11: [catálogo y cierre](M1_FUENTES_Y_CIERRE.md), [resultados verificados](M1_CIERRE_DATOS_RESULTADOS.md) y [augmentación](M1_AUGMENTATION.md). Se agotó la línea de adquisición útil investigada para este proyecto (no una afirmación de inexistencia universal de datos). La política C2 mejoró RMSE medio de 7.074911 a 7.053262 ppm (~0.31%), empeoró RMSE de cola de 24.888575 a 25.093647 ppm y no superó las guardas; cero filas nuevas aprobadas. La reapertura posterior con McDermitt, Dutt y Leinster queda rechazada como línea de trabajo vigente, no simplemente pausada. Sus archivos y resultados se conservan como historial; no completar descarga, mapeo, licencias ni admisión como pendientes. Esto no implica que cada archivo no inspeccionado haya sido demostrado incompatible. La reducción usa los datos ya disponibles; no depende de nuevas adquisiciones.

## Decisión operativa

1. Ratificar el cierre de B08 y rechazar su reapertura: no buscar, descargar, armonizar ni admitir nuevas fuentes para M1 en este plan. No hay tamaño mínimo de entrenamiento; no es necesario mantener 3420 filas ni alcanzar ninguna cuota.
2. Reutilizar EDA y correcciones verificadas B07/B11, sin repetir auditorías completas. Selección efectiva sobre datos existentes: eliminar duplicados confirmados y registros inválidos; excluir dominios incompatibles con el objetivo principal; recortar extremos con criterio declarado; reducir redundancia de concentración, geología y espacio, priorizando calidad/completitud y diversidad. No confundir concentración extrema válida con error analítico. No borrar originales, históricos o releases; exclusión de entrenamiento es una decisión de población, no una eliminación física.
3. Depósitos mineralizados fuera del dominio ordinario (incluidos Macusani/San Rafael cuando corresponda por criterios geológicos y soporte, no por error observado) pasan a evaluación separada o exclusión explícita del entrenamiento principal. No excluir automáticamente los 73 registros solo por SSE. Resolver identidad por depósito/publicación relacionada, y agrupar coincidencias sin unión indiscriminada de códigos. No imputar metadatos desconocidos.
4. Despriorizar sobremuestreo, sintéticos, ponderación de cola, ingeniería adicional y búsqueda intensiva; log1p queda como opción de tratamiento TRAIN. No se necesitan nuevas campañas exhaustivas para justificar las decisiones de depuración.

## Secuencia de implementación (pendiente)

| Fase | Trabajo y aceptación |
|---|---|
| 1. Selección | Reusar row_audit, soporte químico, metadatos restaurados, QC/censura, identidad y litología B11. Definir población objetivo y regla de dominio antes de ajustar; materializar ledger por fila con conservar/excluir, motivo, fuente y política, recuentos por grupo, litología, fuente y bandas Li, y huellas. No alterar cohortes congeladas. |
| 2. Cohortes | D0 control 3420; D1 criterios de memoria Q2.5–Q97.5 y QC 94–102 con base analítica compatible; D2–D5 selección híbrida con tamaños orientativos 2000, 1500, 1000, 681–800. No son cuotas ni mínimos: conservar el tamaño informativo que resulte. La selección aprendida se recalcula en TRAIN de cada split, incluido inner CV; no usar targets/errores de TEST para escoger filas, umbrales o configuraciones. |
| 3. Evaluación acotada | RF y HGB primero, parámetros fijos. Comparar tratamientos en idénticos TEST predeclarados para cada objetivo, con folds/grupos comunes, RMSE/MAE/R², sesgo, bandas, cobertura, dominio y recursos. Control histórico completo para medir impacto y evaluación académica restringida predeclarada separada; conservar también evaluación espacial amplia y reportar abstenciones/errores fuera de dominio. Usar validación interna para selección; no optimizar sobre OOF histórica ya examinada. Evaluación final reservada por depósito/grupo, reconocer si no hay reserva independiente. |
| 4. Fine-tuning | Una vez elegido el tratamiento, integrar al pipeline ordinario con paridad de inferencia, configuración y firma versionadas; pruebas de exclusiones, reproducibilidad, aislamiento TRAIN/TEST, grupos y contratos. Competencia/fine-tuning posterior sobre la población elegida, sin presupuesto exhaustivo inicial. Metas académicas RMSE medio <5.361 ppm y R² medio >.499 bajo condiciones comparables; no confundir con 5% relativo. Validación espacial y dominio declarado antes de promoción. |

Los tamaños y técnicas son decisiones de diseño aprobadas como plan, no resultados medidos. Falta inspección por fila y listado real de exclusiones. No se ha creado dataset nuevo, ni autorizado una ejecución concreta o un release con este registro documental.

## Fuentes descargadas: estado al cierre

- McDermitt: consola del usuario muestra XLSX y DOCX descargados e inspeccionados, no mapeados; cero filas aprobadas.
- Dutt: usuario informa descarga de all_dataset_4498.tar.gz. El intake no admite .tar.gz ni subdirectorios; extracción del XLS de roca total no requerida: B08 cerrado y reapertura rechazada. Ubicación final y contenido no verificados.
- Leinster: PDF del artículo (no tabla S1); suplemento enlazado devuelve 404 según captura del usuario. No insistir en obtenerlo. Mantener referencia, sin admitir datos.
- Intake d424a1b: 8/8 pruebas focalizadas aprobadas según consola. No ejecutar más intake ni solicitar evidencias de estas fuentes. No son pendientes ni bloqueantes de M1.

## Pendientes vigentes

B07 reutilizar diagnóstico; B08 cerrado; reapertura rechazada; B09 selección/reducción prioritaria; B10 optimización posterior; B11 reutilizar políticas verificadas y resolver únicamente dependencias necesarias para selección y evaluación; fase 7 pendiente. M2 congelado. No ejecutar workflows, merge, release ni entrenamientos por esta actualización. Mantener el historial y los resultados negativos.
