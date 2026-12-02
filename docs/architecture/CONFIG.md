# Configuración

[config/](../../config/) es la única fuente editable de defaults del checkout. Core/configuration carga, valida y resuelve los archivos; setup.py los copia al construir la distribución. No se mantiene una segunda configuración manual en src.

| Archivo o grupo | Responsabilidad |
|---|---|
| app.yaml | Opciones generales. |
| resources.yaml | Presupuestos y políticas de recursos. |
| logging.yaml | Logging. |
| prediction.yaml | Inferencia y salida. |
| demonstration.yaml | Demostración. |
| distribution.yaml | Fuentes y opciones de distribución. |
| models/model_1/data, training, fine_tuning.yaml | Datos, competencia y refinamiento M1. |
| models/model_2/data, imagery, training, fine_tuning.yaml | Datos, imagen, competencia y refinamiento M2. |
| model_2_frozen_spatial_folds_706.json | Particiones históricas congeladas de comparación, no holdout nuevo. |

Los contratos de identidad guardan las configuraciones efectivas junto con hashes. Cambiar una política que afecta datos, features o folds invalida la reutilización incompatible. Las configuraciones de una instalación se resuelven en su espacio de trabajo; no se sobreescriben silenciosamente las preferencias locales.

[Configuración de usuario](../operations/CONFIGURATION.md).
