# Modelo 1 — regresión geoquímica

## Objetivo y método

Estimar Li_icpms (ppm) a partir de los predictores compatibles con el esquema del artefacto. La preparación aplica contratos de censura, faltantes, taxonomía, calidad, identidad y features; imputación, codificación y escalamiento aprendidos se ajustan dentro de TRAIN. La comparación académica aleatoria y la evaluación espacial responden a preguntas distintas.

La competencia ordinaria compara Random Forest, HistGradientBoosting, XGBoost, CatBoost, SVM-RBF y TabNet, con baseline de media como control. Los árboles representan interacciones no lineales, boosting corrige errores secuencialmente, SVM usa un kernel y TabNet aprende máscaras de atención tabular. El ranking y optimización se realizan según el protocolo y configuración de la campaña; la complejidad no garantiza generalización.

## Decisiones de preparación y ajuste

Se priorizó incorporar mediciones reales trazables antes que aumento sintético sin respaldo. El cribado no justificó forzar una reducción a 2.700 o 2.400 filas frente a trim_only. La competencia ordinaria del 30/11 seleccionó XGBoost sobre 3.263 filas. El ajuste posterior probó ponderación, objetivos y transformaciones; las mejoras no se aceptan sin comparación pareada y controles espaciales.

La última campaña delimitó un dominio académico inclusivo de 6–43 ppm, aproximado de los gráficos de la referencia, no un límite publicado exacto. Se retuvieron 3.028 de 3.263 muestras (92,80 %), 33 predictores y 229 grupos espaciales; 235 excluidas por dominio (141 inferiores y 94 superiores). No elegir esta restricción basándose en errores individuales TEST ni extrapolar el resultado fuera de ese dominio.

## Cierre científico documentado (01/12/2026)

Candidato seleccionado para próximo release: XGBoost academic_domain, run training_20261201_130918_m0300_c8ab98f4. No equivale a activación o publicación; el manifiesto mantenía release_gate_pass false.

| Comparación sobre desarrollo | RMSE medio (ppm) | MAE medio (ppm) | R² medio |
|---|---:|---:|---:|
| Control refinado histórico, 3.028 TEST comunes | 5,137018 | 3,310945 | 0,590430 |
| Identidad histórica RMSE, 3.028 TEST comunes | 5,226931 | 3,337118 | 0,576277 |
| XGBoost final, 3.028 TEST comunes | 4,700720 | 3,126058 | 0,656599 |

RMSE global OOF 4,703078 ppm, MAE 3,125875, R² 0,657453; mediana de error absoluto 1,891740 ppm y P90 7,890058 ppm. Como referencia académica de comparación (no nueva fuente bibliográfica), RF de OASIS reportó RMSE medio 5,361 ppm y R² medio 0,499 con 681 muestras; los objetivos numéricos se alcanzan, pero poblaciones y folds no son idénticos.

La comparación espacial interna sobre 3.028 casos comunes obtuvo RMSE global 5,676760 frente a 8,100972 del release de referencia archivado, MAE 4,049919 frente a 5,164533 y R² 0,500935 frente a −0,016321. Es desarrollo espacial retrospectivo, no holdout externo. La reducción de error no garantiza superioridad en todos los estratos ni fuera de 6–43 ppm.

## Aplicabilidad y limitaciones

Los perfiles de entrada, valores ausentes y límites empíricos permiten advertir extrapolación. El intervalo basado en q90 de residuos es una referencia empírica, no cobertura externa certificada. La preparación y las métricas de la campaña deben estar vinculadas a su artefacto y firma. No declarar promoción por ranking académico ni volver a ejecutar campañas descartadas como requisito de inferencia.

[Arquitectura M1](../architecture/MODEL_1.md) · [Validación](VALIDATION.md).

## Evidencia de origen

- [Cierre, métricas, firmas y tablas](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_CIERRE_CIENTIFICO_20261201.md)
- [Familias y diagnóstico de entrenamiento](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_AUDITORIA_ENTRENAMIENTO.md)
- [Calibración y postentrenamiento](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_AUDITORIA_POSTENTRENAMIENTO.md)
- [Tratamientos y comparaciones](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_SELECCION_REDUCCION_DATOS_20261129.md)
- [Decisiones de adquisición](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/continuity/2026-11-26/M1_FUENTES_Y_CIERRE.md)
