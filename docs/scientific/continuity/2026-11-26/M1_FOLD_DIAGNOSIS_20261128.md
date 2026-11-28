# B/5.4 — Diagnóstico posterior al entrenamiento M1

## Evidencia

- Run: training_20261128_113054_m0300_84bb154a, commit 6e409ffe.
- Diagnóstico: diagnosis_20261128T181658Z_b30f7f5e.
- 11/11 hashes de salida coinciden con el manifiesto entregado; 16 hashes de entrada registrados, no todos los archivos de entrada recibidos.
- 13 pruebas focalizadas aprobadas en e6c1365; suite integral posterior pendiente.
- Cero nuevos ajustes, sin cambio de partición ni promoción.

## Soporte y atribución

| Fold | TEST filas | TEST grupos | TRAIN máximo ppm | TEST máximo ppm | TEST >696 ppm |
|---|---:|---:|---:|---:|---:|
| 1 | 684 | 46 | 4160 | 240 | 0 |
| 2 | 684 | 49 | 4160 | 100.6 | 0 |
| 3 | 684 | 49 | 4160 | 696 | 0 |
| 4 | 684 | 50 | 4160 | 177 | 0 |
| 5 | 684 | 50 | 696 | 4160 | 9 |

Las nueve muestras extremas pertenecen a GEOROC (8 en g_151_218, 1 en g_152_218). RF atribuye 97.5763% del SSE global a las nueve muestras, 98.5858% al quinto fold, 98.2033% a ambos grupos completos. En 628 observaciones TEST del fold 5 con Li ≤40 ppm, RF RMSE 6.371051, HGB 5.809588, CatBoost 6.556330. El problema no es un exceso de filas en fold 5. El máximo TRAIN es seis veces menor que el máximo TEST y falta soporte extremo; esto no certifica la causa geológica. Existen desplazamientos de algunas variables, pero los conteos marginales fuera del rango TRAIN no establecen causalidad ni vinculación específica con las nueve muestras.

## Competencia y referencias

| Familia | RMSE medio | RMSE global | MAE global | RMSE >40 | RMSE >696 |
|---|---:|---:|---:|---:|---:|
| RF | 82.310168 | 152.302214 | 15.303595 | 604.981485 | 2932.717138 |
| HGB | 82.496587 | 149.783539 | 15.376222 | 595.226440 | 2875.841319 |
| CatBoost | 82.750495 | 143.397312 | 17.187887 | 568.900694 | 2733.814092 |
| TabNet | 86.276062 | 156.300541 | 18.220814 | 620.695832 | 2995.667641 |
| SVM | 89.539151 | 161.283001 | 16.808578 | 640.693951 | 3088.804187 |
| XGBoost | 106.669877 | 157.184294 | 16.515266 | 587.342342 | 2820.357563 |

RF reproduce archived_rf en 3420 observaciones (diferencia máxima 1.705303e-13 ppm, no igualdad exacta; no se deduce reutilización de checkpoints). Cinco candidatos pasan guardas previas; ninguno pasa las referencias finales. Los límites efectivos de referencia son RMSE medio estrictamente menor que 82.310168, RMSE global estrictamente menor que 141.510029, RMSE cola ≤549.250259, RMSE extremo ≤2568.500470, MAE ≤15.403595, más todas las guardas previas y físicas. Valores mostrados redondeados: el código usa precisión original.

## Decisión de continuidad

B/5.4 diagnóstico descriptivo validado; B/6 pendiente de plan congelado. Priorizar investigación RF, HGB y CatBoost; otros como controles, sin excluirlos retrospectivamente del ranking. Optimización interna espacial, objetivos robustos y de cola definidos exclusivamente en TRAIN, sin usar los errores TEST como función objetivo ni modificar los folds. Métodos con capacidad extrapolativa requieren hipótesis geoquímica, evaluación interna y comparación con ensayos anteriores; no asumir que ampliar Optuna resolverá falta de soporte. Mantener protocolo académico separado y declarar limitación de validación externa independiente. No seleccionar modelo, promover, eliminar observaciones ni ejecutar fits en esta etapa.
