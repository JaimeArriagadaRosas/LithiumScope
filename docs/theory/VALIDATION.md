# Validación científica

## Diseño

Separar entrenamiento, evaluación de desarrollo, nominación de candidato, ajuste definitivo, inferencia y publicación. Una validación cruzada anidada tiene folds exteriores para medir y folds interiores para ajustar hiperparámetros, imputación, selección, etiquetas o calibración. Las predicciones OOF identifican cada observación y su fold. Un grupo espacial o sitio relacionado no debe cruzar TRAIN y TEST en protocolos agrupados.

Comparaciones pareadas requieren las mismas muestras, verdad, particiones y contrato de métrica. Las comparaciones entre cohortes y poblaciones distintas son descriptivas. Registrar tamaño, prevalencia, dominio, grupos, exclusiones y presupuesto; bootstrap agrupado refleja dependencia espacial mejor que remuestreo ingenuo por fila. Los folds repetidamente consultados son desarrollo, no confirmación.

## Métricas

| Regresión M1 | Interpretación |
|---|---|
| RMSE = raíz de media del error cuadrático | Penaliza errores grandes; ppm. |
| MAE = media del error absoluto | Error típico absoluto; ppm. |
| R² = 1 − SSE/SST | Variación explicada respecto a media; puede ser negativo. |
| Mediana, P90 y sesgo | Cola, error típico robusto y dirección del error. |

Distinguir media de RMSE por fold de RMSE global OOF. RMSE en ppm no es un porcentaje de error.

| Clasificación M2 | Interpretación |
|---|---|
| ROC-AUC | Discriminación a través de umbrales. |
| Average precision (AP) | Ranking de positivos, dependiente de prevalencia. |
| Balanced accuracy | Media de sensibilidad y especificidad. |
| Brier | Error cuadrático de la puntuación respecto a etiqueta binaria. |
| GAP | Diferencia entre ajuste y evaluación según el protocolo. |
| Top-1 de tres zonas | Utilidad de orden relativo; no gate independiente. |

## Validación prospectiva

El protocolo de holdout exige fuentes/sitios no expuestos, inventario completo de exposiciones, identidad verificada y custodia de etiquetas. Registrar candidatos, predictores, grupos, métricas y criterios antes de observar resultados. Congelar huella del archivo de etiquetas; inferir sin etiquetas, revelar después y verificar el hash. La revisión de independencia no se reemplaza por un nombre de muestra nuevo.

Las cohortes históricas y la demostración de diez casos no constituyen holdout ciego. El software incluye registro y scoring prospectivos; no hay evidencia documental suficiente de un conjunto externo genuinamente independiente certificado. El gate de release no se sustituye por desempeño retrospectivo ni por la suite de pruebas.

[Evaluación](../architecture/EVALUATION.md) · [Trabajos futuros](../FUTURE.md).

## Evidencia de origen

- [Contrato prospectivo completo histórico](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/protocols/prospective-holdout.md)
- [Principios de experimentos controlados](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/protocols/controlled-experiment-design.md)
- [Decisión de elegibilidad GEOROC](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOROC_20576_EXTERNAL_VALIDATION_DECISION.md)
