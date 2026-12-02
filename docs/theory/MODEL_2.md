# Modelo 2 — prospectividad espacial

## Objetivo y representación

M2 estima un score de prioridad relativa mediante Sentinel-2, no concentración de Li ni probabilidad de un depósito viable. Las etiquetas supervisadas provienen de mediciones geoquímicas vinculadas a sitios; el umbral de etiqueta y el umbral operativo del clasificador se estiman en TRAIN según el protocolo, nunca a partir de TEST.

Los descriptores incluyen estadísticos por banda (media, dispersión, percentiles, IQR) e índices NDVI, NDMI, NBR y relaciones visibles/infrarrojas. Se preserva la reflectancia comparable entre muestras; normalizar cada parche a media cero antes de extraer features destruiría diferencias útiles. El escalamiento necesario para un estimador ocurre dentro del ajuste por fold.

Se comparan 126 descriptores multibanda, 170 con red-edge y 164 sin redundancias identificadas. Los IDs históricos v3_126, v4 y v4_deduplicated identifican contratos previos, no niveles de calidad. QA de nubes, sombras, nodata y consistencia de escena determina elegibilidad; no inventar etiquetas o píxeles faltantes.

## Competencia y control de sobreajuste

Se comparan Random Forest, Extra Trees, HistGradientBoosting, XGBoost, CatBoost y SVM-RBF con baseline de prevalencia y referencias espaciales. Grupos y folds controlan la cercanía; el ajuste interno, calibración y elección de umbral no utilizan TEST exterior. Para SVM se emplean scores de decisión y calibración interna cuando corresponde.

El protocolo histórico de 706 casos se utiliza como control retrospectivo, no como validación externa. La evaluación de expansión y QA distingue efectos de representación y población. El ajuste dirigido reciente compara RF/ET con tratamientos TRAIN-only, regularización, discriminación y brecha de generalización; evita doble ponderación de clase.

## Evidencia reciente (01/12/2026)

| Campaña | Variante | AUC exterior media | AP | GAP |
|---|---|---:|---:|---:|
| Competencia | RF | 0,623058 | ND | 0,3095 |
| Competencia | ET | 0,619980 | 0,396150 | ND |
| Fine-tuning | ET | 0,622999 | 0,394587 | 0,2200 |
| Fine-tuning | RF | 0,610990 | 0,383823 | 0,2343 |

Referencias training_20261201_182816_m0300_3035cd8b y training_20261201_203920_m0300_bb47f714; 759 filas, 755 elegibles TRAIN, 81 grupos, cinco folds exteriores y tres interiores. No se declara superioridad por una mejora puntual de AUC.

## Evaluación espectral-geográfica

El flujo final compara RF/ET archivados, refinados, vecino geográfico TRAIN más cercano y fusiones de scores espectrales y geográficos. El peso geográfico candidato pertenece a {0, 0,25, 0,50, 0,75}; se selecciona dentro de TRAIN mediante OOF y objetivo de AUC, lift AP, Brier y estabilidad. Calibración monotónica y umbral interno son opcionales bajo sus guardas. El híbrido exige coordenadas de parche verificadas; registra peso, puntuaciones y distancia.

La verificación metodológica anterior del híbrido ET estimó AUC ~0,6592, AP ~0,4779 y BA ~0,6385 a partir del Excel archivado; no constituye una campaña final certificada. No se dispone en la documentación revisada de confirmación suficiente del candidato definitivo activado. El flujo no promueve automáticamente y la evaluación de nivel dos reutiliza OOF de desarrollo, no un holdout independiente.

[Arquitectura M2](../architecture/MODEL_2.md) · [Validación](VALIDATION.md).

## Evidencia de origen

- [Cohortes, tratamientos, fine-tuning y evaluación final](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
- [Protocolo espacial histórico](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/methodology/M2_PROTOCOLO_CANONICO_20261112.md)
- [Representación y método](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/methodology/MODEL_2_METHODOLOGY.md)
- [Calidad de parches y unidad de sitio](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/experiments/M2_PHASE_E_SITE_PATCH_QUALITY_2026.md)
- [Ablaciones controladas](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/experiments/M2_PHASE_C_CONTROLLED_ABLATIONS_2026.md)
