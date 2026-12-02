# SERNAGEOMIN - salares del norte de Chile

**Estado:** fuente consultada y adquirida históricamente como contexto; no admitida como etiqueta M1/M2.

## Identificación

Servicio de la Plataforma de Salares del Norte de Chile, SERNAGEOMIN. Tablero https://sernageomin.maps.arcgis.com/apps/dashboards/c7d2481ce62a4a55b233605f06274209; servicio https://services.arcgis.com/r7t1P5pnkoOLRdhr/arcgis/rest/services/Salares_Norte_de_Chile/FeatureServer. Se revisó química de agua y costra salina, además de geometrías de salares.

## Composición y unidades

| Capa | Registros | Campos relevantes |
|---|---:|---|
| 1 agua/salmuera | 243 | Li_mgL, ubicación; concentración en líquido |
| 3 costra | 369 | Li_ppm, ubicación; matriz salina |
| 14 límites | 19 polígonos | Geometría, no medición de Li |
| 5 mineralogía | No descargada | Reutiliza población de capa 3 |

Las 612 mediciones y los 19 polígonos no se agregan como un mismo conjunto de etiquetas. La campaña externa total de 735 incluye también La Negra. Los JSON se cotejaron con los conteos del servicio al adquirirlos; no se dispone de esos originales en el clon inspeccionado.

## Evaluación y aporte

La información tiene valor cartográfico y geológico para salares, no aporta observaciones equivalentes de roca total. mg/L no se convierte a ppm de roca; tampoco la coincidencia con una escena demuestra exposición superficial compatible. No se hizo fit ni se calcularon métricas de validación externa. No se propone un tercer modelo ni nueva adquisición. Licencia y método por capa deben verificarse antes de redistribución.
## Dictamen científico original

**Considerado, pero NO se integra al entrenamiento actual.** La química de salmuera/agua (mg/L) y costra salina (ppm) no equivale a la geoquímica de roca total del Modelo 1, ni demuestra una etiqueta de litio para la superficie espectral Sentinel-2 del Modelo 2. La mera coincidencia geográfica no certifica representatividad del píxel ni independencia de la muestra.

Para cualquier posible utilización futura se exigiría verificar licencias, procedencia de capa/estudio, método analítico, tipo de muestra, coordenadas, unidades, periodo de muestreo, duplicados y correspondencia con datos históricos de entrenamiento. En una investigación de contraste se podrían visualizar y comparar distribuciones **sin fusionarlas con M1/M2 ni computar métricas externas no admisibles**.

No se propone Modelo 3, ni otro objetivo, ni ingestión automática, ni nuevos pasos en el menú interactivo. Esta evaluación cumple el análisis superficial de utilidad solicitado para el proyecto de tesis.

Procedencia: [SERNAGEOMIN_SOURCE_REVIEW.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/lab/SERNAGEOMIN_SOURCE_REVIEW.md). Las rutas del registro son históricas.

## Registros históricos recuperados

- [M2_CAMPANA_DATOS_EXTERNOS_20261112.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_CAMPANA_DATOS_EXTERNOS_20261112.md)
- [GEOCHEMICAL_EVIDENCE_SOURCES.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/scientific/georoc/GEOCHEMICAL_EVIDENCE_SOURCES.md)
