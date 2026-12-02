# CLI

Interfaz de consola y delegación de operaciones.

Código: [src/lithiumscope/cli/](../../src/lithiumscope/cli/). 30 módulos Python en la revisión de origen.

## Organización

| Subpaquete | Responsabilidad |
|---|---|
| `diagnostics/` | EDA, laboratorio y validación del software. |
| `distribution/` | Selección e instalación de releases. |
| `prediction/` | Selección de entradas y flujo de predicción. |
| `results/` | Consulta y mantenimiento de evidencias. |
| `shared/` | Prompts, presentación, selectores y utilidades de consola. |
| `training/` | Entrenamiento y refinamiento de ambos modelos. |

## Flujo y límites

menu.py despacha las cinco opciones a sus comandos. Runtime controla arranque y cierre; CLI no define fórmulas, no ajusta estimadores ni serializa modelos. Las excepciones se registran con identidad y se devuelve el control al menú.

[Arquitectura general](ARCHITECTURE.md).
