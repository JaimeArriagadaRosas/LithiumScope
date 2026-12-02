# PREDICTION

Orquestación de inferencia y análisis posterior de modelos independientes.

Código: [src/lithiumscope/prediction/](../../src/lithiumscope/prediction/). 24 módulos Python en la revisión de origen.

## Organización

| Subpaquete | Responsabilidad |
|---|---|
| `analysis/` | Interpretación, evidencia y selección de casos. |
| `demonstration/` | Casos versionados y ejecución automática. |
| `execution/` | Inferencia completa, scoring y publicación de resultados. |
| `inputs/` | Validación y resolución de entradas tabulares e imágenes. |

## Flujo y límites

Emparejar exclusivamente por case_id único; el Li observado es opcional y solo se usa para evaluación. Reporting recibe la evidencia preparada, Results conserva los artefactos; ninguna predicción M1 se convierte en feature de M2.

[Arquitectura general](ARCHITECTURE.md).
