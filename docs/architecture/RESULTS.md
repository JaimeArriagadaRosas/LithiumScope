# RESULTS

Custodia, integridad y organización de evidencias generadas.

Código: [src/lithiumscope/results/](../../src/lithiumscope/results/). 66 módulos Python en la revisión de origen.

## Organización

| Subpaquete | Responsabilidad |
|---|---|
| `organization/` | Rutas, migraciones verificadas, compacción reversible y exportaciones temáticas. |
| `packaging/` | review, logs, maintenance, history y release; inventario, limpieza protegida, empaquetado y verificación. |

## Flujo y límites

Los módulos de EDA gestionan artefactos, caché y verificación, no la estadística de los modelos. prediction_storage y prediction_artifacts conservan salidas; validation_storage y validation_retention gestionan evidencia de pruebas. catalog, evidence, browser y atomic_exports resuelven consultas y publicación. No confundir paquete de evidencia con distribución de pesos.

[Arquitectura general](ARCHITECTURE.md).
