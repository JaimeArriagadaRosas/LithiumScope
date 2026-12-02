# EVALUATION

Evaluación de candidatos y holdout independiente.

Código: [src/lithiumscope/evaluation/](../../src/lithiumscope/evaluation/). 12 módulos Python en la revisión de origen.

## Organización

| Subpaquete | Responsabilidad |
|---|---|
| `candidates/` | Comparación con referencia, guardas y publicación de evidencia por modelo. |
| `holdout/` | Registro de cohortes prospectivas, inferencia sin etiquetas y evaluación posterior. |

## Flujo y límites

Los modelos conservan sus métricas y selección de entrenamiento. La comparación de candidatos no activa modelos ni convierte la demostración en validación externa. El evaluador y publication.py no se importan en sentido inverso.

[Arquitectura general](ARCHITECTURE.md).
