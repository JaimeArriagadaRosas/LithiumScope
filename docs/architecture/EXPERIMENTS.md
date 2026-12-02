# EXPERIMENTS

Campañas reproducibles aisladas del entrenamiento operativo.

Código: [src/lithiumscope/experiments/](../../src/lithiumscope/experiments/). 261 módulos Python en la revisión de origen.

## Organización

| Subpaquete | Responsabilidad |
|---|---|
| `data_lab/` | Coordinación de EDA, preparación y estudios de fuentes. |
| `generalization/` | Experimentos de generalización y comparación con protocolos controlados. |
| `integrated/` | Estudios de inferencia y decisión conjunta. |
| `model_1/` | Estudios geoquímicos, expansión y alternativas metodológicas. |
| `model_2/` | Estudios de representación espectral, sitios y validación. |
| `reporting/` | Presentación de evidencia experimental. |
| `scenarios/` | Escenarios de simulación y sensibilidad. |
| `shared/` | Contratos auxiliares y rutas compartidas de experimentos. |
| `validation/` | Verificación de evidencia científica experimental. |

## Flujo y límites

Los experimentos reutilizan contratos canónicos, no sustituyen el pipeline ni publican automáticamente modelos. Separar entrenamiento de desarrollo, inferencia y validación independiente. Las salidas generadas pertenecen a results, no a docs.

[Arquitectura general](ARCHITECTURE.md).
