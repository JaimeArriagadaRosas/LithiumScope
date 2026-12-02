# MODEL 2

Clasificación y prioridad espacial a partir de descriptores Sentinel-2.

Código: [src/lithiumscope/model_2/](../../src/lithiumscope/model_2/). 170 módulos Python en la revisión de origen.

## Organización

| Subpaquete | Responsabilidad |
|---|---|
| `data/` | Fuentes, construcción de manifest, expansión y caché de características. |
| `diagnostics/` | Diagnósticos de competencia, dominio, independencia y sensibilidad. |
| `eda/` | Población, calidad y representación espectral. |
| `evaluation/` | Métricas, OOF, umbrales, baseline geográfico y selección. |
| `final_evaluation/` | Evaluación espectral-geográfica, fusión y nominación condicionada. |
| `fine_tuning/` | Ajuste específico RF/ET, calibración y comparación. |
| `methodology/` | Contratos de representación, evaluación y validación. |
| `prediction/` | Parser de imágenes, esquema espectral e inferencia. |
| `preparation/` | Coordenadas, QA, parches, features y matriz tratada. |
| `training/` | Competencia, calibración, algoritmos, optimización y ejecución. |
| `validation/` | Configuración, calidad, sensibilidad y separación espacial. |

## Flujo y límites

El pipeline opera de forma independiente de M1. final_evaluation coordina la comparación de resultados archivados y posibles combinaciones; no es validación externa. Se conservan los contratos de 126, 170 y 164 descriptores y el esquema real de cada artefacto.

[Arquitectura general](ARCHITECTURE.md).

[Fundamento científico](../theory/MODEL_2.md).
