# MODEL 1

Regresión de concentración de litio a partir de variables geoquímicas.

Código: [src/lithiumscope/model_1/](../../src/lithiumscope/model_1/). 135 módulos Python en la revisión de origen.

## Organización

| Subpaquete | Responsabilidad |
|---|---|
| `diagnostics/` | Auditorías de calidad, dominio, robustez y comparabilidad. |
| `eda/` | Exploración de población, representatividad, distribución y calidad. |
| `evaluation/` | OOF, métricas, controles, ranking y guardas de desarrollo. |
| `fine_tuning/` | Orquestación de refinamiento; configuración, reference_inputs, execution, outcomes, academic, diagnostics y extrapolation. |
| `methodology/` | Comparaciones metodológicas y referencias académicas. |
| `prediction/` | Aplicación del modelo y diagnóstico de entrada. |
| `preparation/` | Límites de detección, faltantes, taxonomía, QC, selección, características y preparación de inferencia. |
| `training/` | Competencia, preprocesamiento por algoritmo, optimización y ejecución. |
| `validation/` | Identidad, grupos espaciales, conflictos de muestras y preflight. |

## Flujo y límites

pipeline.py coordina entrenamiento con preboot. fine_tuning/pipeline.py dirige el refinamiento, y storage_layout.py protege rutas de evidencia. Los tratamientos se ajustan en TRAIN; el target nunca es predictor. El candidato se guarda con contrato de entrada y evaluación, sin reemplazar por sí solo el modelo activo.

[Arquitectura general](ARCHITECTURE.md).

[Fundamento científico](../theory/MODEL_1.md).
