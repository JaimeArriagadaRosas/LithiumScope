# REPORTING

Representación de evidencias ya producidas.

Código: [src/lithiumscope/reporting/](../../src/lithiumscope/reporting/). 49 módulos Python en la revisión de origen.

## Organización

| Subpaquete | Responsabilidad |
|---|---|
| `document/` | Estructura del documento, portada y componentes. |
| `exports/` | PDF regenerado, dashboard y workbook. |
| `figures/` | Gráficos, mapas, EDA y previsualización de decisiones. |
| `rendering/` | Primitivas de representación. |
| `sections/` | Secciones del informe. |

## Flujo y límites

service.py coordina la generación, context.py aporta datos de presentación. No reajusta modelos ni decide científicamente a partir de valores dibujados. El logo canónico está en docs/assets/lithiumscope.svg y se incluye en el build; no se modifica esta carpeta.

[Arquitectura general](ARCHITECTURE.md).
