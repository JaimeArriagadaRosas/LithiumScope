# RESOURCES

Detectar, asignar y observar recursos computacionales.

Código: [src/lithiumscope/resources/](../../src/lithiumscope/resources/). 20 módulos Python en la revisión de origen.

## Organización

| Subpaquete | Responsabilidad |
|---|---|
| `allocation/` | Presupuestos y asignación de ejecución. |
| `compatibility/` | Compatibilidad de aceleración y dependencias. |
| `detection/` | Detección de CPU/GPU y dispositivos. |
| `monitoring/` | Seguimiento de recursos. |

## Flujo y límites

manager.py expone el punto de coordinación y plan_evidence.py registra la planificación. Los límites se aplican por contexto, sin cambiar por conveniencia el protocolo científico o asumir disponibilidad de GPU.

[Arquitectura general](ARCHITECTURE.md).
