# Sentinel-2 L2A - observaciones multiespectrales

**Estado:** fuente espectral efectiva de M2, adquisición dinámica por observación de Li.

## Identificación y contexto

Sentinel-2 MSI, productos L2A, ESA/Copernicus; Earth Search STAC, colección sentinel-2-l2a. https://dataspace.copernicus.eu/data-collections/copernicus-sentinel-missions/sentinel-2; https://registry.opendata.aws/sentinel-2-l2a-cogs/. Drusch et al. (2012), https://doi.org/10.1016/j.rse.2011.11.026. No existe un archivo estático único: reconstrucción por escena, coordenada, ventana y contrato radiométrico.

## Componentes

| Banda | Rol |
|---|---|
| B04 / B03 / B02 | Rojo, verde, azul |
| B08 | NIR base |
| B11 / B12 | SWIR16 / SWIR22 |
| B05 / B06 / B07 | Red-edge |
| B8A | NIR estrecho |
| SCL | Calidad de píxel, no predictor ordinario |

Ventana 640 m, 32 × 32 a 20 m. Bloque base raw_dn histórico; red-edge usa escala/offset por banda. Seis estadísticos y dos texturas por banda, seis por índice. Base 126, extensión 44, total 170; variante 164 retira seis alias NBR dentro del tratamiento. Los nombres y orden se guardan en el contrato.

## Calidad, tratamiento y aporte

QA95 exige cobertura conjunta de 95%. Nubosidad de escena no demuestra calidad local; SCL y nodata permiten examinar nubes, sombras y cobertura. No se normaliza cada parche a media cero y desviación uno; se perdería intensidad entre sitios. Recuperar escena conserva ubicación pero puede cambiar píxeles.

En la revisión histórica se detectaron 16 filas QA deficientes de diez imágenes, 690 de 706 elegibles inicialmente. La preparación final recuperó 12 filas históricas, seleccionó 60 nuevos sitios, aceptó 53 y conservó 755 elegibles TRAIN de 759. No se retira TEST por conveniencia. El satélite mide radiación superficial, no Li; el valor de una muestra no representa necesariamente toda la ventana. La mejora híbrida no se atribuye al sensor por sí solo. La insuficiencia puede producir abstención.
## Identidad de archivos locales

SHA-256 recalculado sobre los bytes presentes en el clon. No certifica calidad, licencia ni identidad física.

| Archivo | Bytes | SHA-256 |
| --- | --- | --- |
| config/models/model_2/imagery.yaml | 612 | 508ff22e4b594565d5ca12459e51c22ad10788084cd6dec7520e4f4db1a834fd |
| data/processed/model_2/training_manifest.csv | 142991 | 5c42e8b5fac697d6c1a579ef760ad642d736da14fa4e7d605596b7f4813498e1 |
| data/processed/model_2/sentinel_features.csv | 1505390 | b5361f8a1721b85f9905ddcffd8547bfaafc27a99a0c9628943eeb089df0a8fb |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/quality.csv | 94986 | f6e60a7a2e94ce00e2a783880a12ef813c328951abfc50bed0a097ffafcf3b8f |

## Evidencias para reconstrucción

| Ruta relativa a la raíz | Disponibilidad en el clon |
| --- | --- |
| data/raw/model_2/sentinel2/patches | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/patches | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/historical_recovery.csv | Presente |
| results/model_2/data_preparation/targeted/preparation_20261201T182625_512498Z_ccc3adea/acquisition_review.csv | Presente |
| results/model_2/experiments/data_sources/patch_pilots | Presente |
| results/model_2/experiments/representation/rededge_v4 | Presente |
| results/model_2/eda/runs/eda_20261201T171810_867664Z_5e7ba6be/tables/patch_quality.csv | Presente |

## Identidad mínima de escena

Cada reconstrucción necesita ID, fecha, colección, coordenadas, CRS, resolución, ventana, orden de bandas, escala/offset y representación, nodata, SCL y hashes de archivos/sidecars. Dos escenas de igual localización pueden diferir por humedad, estación y condiciones atmosféricas. No sustituir parches sin registrar cambio de observación.

## Registros históricos recuperados

- [DATASETS_AND_FEATURES.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/data/DATASETS_AND_FEATURES.md)
- [M2_PHASE_D_PHYSICAL_LABEL_AUDIT_2026.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_PHASE_D_PHYSICAL_LABEL_AUDIT_2026.md)
- [M2_PHASE_E_SITE_PATCH_QUALITY_2026.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/experiments/M2_PHASE_E_SITE_PATCH_QUALITY_2026.md)
- [M2_EDA_INTEGRAL_20261201.md](https://github.com/JaimeArriagadaRosas/LithiumScope/blob/706f7a3ff0f813cf2044ee8c2a9750c8303cc0df/docs/models/model_2/data/M2_EDA_INTEGRAL_20261201.md)
