# TOOLS

Herramientas internas de adquisición, entorno e inspección.

Código: [src/lithiumscope/tools/](../../src/lithiumscope/tools/). 56 módulos Python en la revisión de origen.

## Organización

| Subpaquete | Responsabilidad |
|---|---|
| `acquisition/` | Clientes y transferencias de GEOROC, Sentinel-2 y fuentes tabulares. |
| `environment/` | Diagnósticos de entorno y dispositivos. |
| `inspection/` | Inspección de pipelines, auditorías estáticas y catálogos de código. |

## Flujo y límites

El punto instalado lithiumscope-inspect invoca tools/inspection/pipeline_inspect.py. La normalización GEOROC pertenece a Datasets; los consumidores usan rutas canónicas, sin paquetes puente. Los informes de inspección son resultados, no documentos de referencia.

[Arquitectura general](ARCHITECTURE.md).
