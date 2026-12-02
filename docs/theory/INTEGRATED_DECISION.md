# Decisión integrada

Los modelos predicen independientemente. La integración empareja casos con case_id no vacío y único. El código vigente de Core calcula la decisión antes de renderizarla; Reporting no cambia los resultados.

## Preselección M1

Una estimación finita no negativa es utilizable si su estado de aplicabilidad es OK, OUT_OF_DOMAIN o INSUFFICIENT_PROFILE. Se priorizan casos OK. Si todos los casos M1 utilizables tienen cota inferior q90 finita, se ordena por max(0, cota inferior); de lo contrario se utiliza Li estimado para todos. Desempate por Li estimado y case_id. Se seleccionan hasta tres casos. Las advertencias de dominio no se ocultan.

## Priorización M2

Entre los seleccionados se consideran scores finitos dentro de [0,1] con estado permitido. Si hay al menos dos aplicables se restringe a estos; en otro caso la comparación con scores válidos es exploratoria. Con menos de dos scores utilizables o empate del máximo (tolerancia 1e-9) no hay ganador.

| Estado | Significado |
|---|---|
| INSUFFICIENT | Sin información utilizable o faltan campos. |
| ABSTAIN | Comparación sin ganador. |
| EXPLORATORY | Top incompleto, advertencias M1 o menos de dos M2 aplicables. |
| PROVISIONAL | Tres M1 aplicables y dos M2 aplicables. |
| COMPARABLE | Tres M1 y tres M2 aplicables; preferencia relativa. |

El Li observado se utiliza posteriormente y solo como diagnóstico retrospectivo cuando existen tres observaciones válidas; no participa en el ranking. Pearson/Spearman y concordancia son asociaciones, no causalidad. La demostración no certifica ventaja incremental de M2. La recomendación es revisión o muestreo adicional, no viabilidad de explotación.

Implementación: [decision.py](../../src/lithiumscope/core/scientific/integration/decision.py).

## Evidencia de origen

- [Antecedentes de la decisión original; las reglas de dominio se actualizaron según código vigente](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/integrated/M1_M2_DECISION_PDF_Y_ESTADO_M2_20261112.md)
