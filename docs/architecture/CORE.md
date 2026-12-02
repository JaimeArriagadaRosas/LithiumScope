# CORE

Contratos y mecanismos compartidos, sin dependencia directa de los modelos.

Código: [src/lithiumscope/core/](../../src/lithiumscope/core/). 58 módulos Python en la revisión de origen.

## Organización

| Subpaquete | Responsabilidad |
|---|---|
| `configuration/` | Carga, esquema y resolución de configuración. |
| `execution/` | Contextos de ejecución, checkpoints, seguimiento y reanudación. |
| `logging/` | Sesiones, operaciones, eventos y retención. |
| `presentation/` | Configuración y mecanismos comunes de visualización. |
| `reproducibility/` | Hashes, identidad de datos, EDA y contratos de reanudación. |
| `scientific/` | Estadísticas, controles de fuga, evaluación, optimización e integración compartida. |

## Flujo y límites

paths.py define las raíces de trabajo portables; exceptions.py y states.py centralizan excepciones y estados. Core no importa paquetes específicos M1/M2 ni controla campañas. La decisión integrada se calcula en scientific/integration/decision.py antes de renderizar.

[Arquitectura general](ARCHITECTURE.md).
