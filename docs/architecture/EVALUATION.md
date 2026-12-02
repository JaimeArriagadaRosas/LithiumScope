# Evaluation

## 1. Responsabilidad

Evaluation administra dos ámbitos: comparación de candidatos persistidos y evaluación prospectiva independiente. No es una segunda implementación de las métricas de entrenamiento. Utiliza resultados o modelos bajo un contrato explícito y publica evidencia verificable sin activar candidatos automáticamente.

## 2. Organización

```text
evaluation/
├── candidates/
│   ├── evaluator.py
│   ├── gates.py
│   └── publication.py
└── holdout/
    ├── __main__.py
    ├── registry.py
    ├── reservation.py
    ├── scoring.py
    ├── evaluation.py
    └── workflow.py
```

| Componente | Contrato |
|---|---|
| candidates/evaluator.py | Resolver candidatos y referencias, evaluar casos comparables y producir decisión. |
| candidates/gates.py | Guardas M1/M2 y verificaciones de comparabilidad. |
| candidates/publication.py | Publicar evidencia model-owned con aislamiento y atomicidad. |
| holdout/registry.py | Registrar identidades de sitios, exposiciones, hashes de modelos y compromiso de etiquetas. |
| holdout/reservation.py | Reservar cohorte antes de entrenamiento M2 y vincular candidato posterior. |
| holdout/scoring.py | Inferencia sobre cohortes selladas antes de revelar etiquetas. |
| holdout/evaluation.py | Revelar etiquetas comprometidas y comparar predicciones. |
| holdout/workflow.py | Delimitar fases explícitas de la evaluación prospectiva. |

## 3. Comparación de candidatos

```mermaid
flowchart TD
    A[Candidato persistido y referencia] --> B[Verificar identidad y metadata]
    B --> C[Resolver casos y contrato común]
    C --> D{Comparabilidad}
    D -->|No| E[Decisión bloqueada]
    D -->|Sí| F[Inferencias y métricas]
    F --> G[Aplicar guardas del modelo]
    G --> H[Publicar evidencia]
    H --> I[Registrar estado sin promoción automática]
```

El evaluador requiere que las identidades, esquema y ámbito de la referencia correspondan a la comparación. Los gates diferencian regresión y clasificación. Las métricas y advertencias deben conservar las observaciones sobre las que se calcularon.

Una comparación no puede concluir superioridad si usa casos distintos o mezcla valores de protocolos incompatibles. Debe verificar alineación y disponibilidad de los casos en ambos brazos. Los resultados de desarrollo, datos externos conocidos y una cohorte prospectiva tienen diferente fuerza de evidencia.

La publicación de comparación se aisló del evaluador: recibe evidencia preparada, escribe las tablas/manifiestos asociados al modelo y no vuelve a importar el orquestador. No mezcla M1 y M2 en un único resultado científico indistinguible.

## 4. Evaluación prospectiva

### 4.1. Registro previo

El registro congela identidades de sitios y observaciones, inventario de fuentes expuestas durante desarrollo, candidatos y hashes de artefactos confiables. La custodia de etiquetas se materializa mediante compromiso de hash, no mediante el uso de etiquetas en el manifest de scoring.

Para M2 puede reservarse una cohorte antes de entrenar y vincular el modelo posterior bajo la reserva verificada. Si el inventario de exposiciones o procedencia es insuficiente, no se declara independencia por ausencia de coincidencias conocidas.

### 4.2. Scoring sin etiquetas

```mermaid
flowchart LR
    A[Registro sellado] --> B[Verificar candidatos y casos]
    B --> C[Inferir sin etiquetas]
    C --> D[Sellar predicciones]
    E[Custodio de etiquetas] --> F[Revelación posterior]
    D --> G[Verificar y evaluar]
    F --> G
    G --> H[Reporte pareado]
```

El scorer usa exactamente los bytes congelados de cada artefacto y el esquema compatible. No modifica parámetros, no elige umbrales a partir de los resultados y no conoce las etiquetas de evaluación durante inferencia. La identidad de entradas y predicciones debe conservarse.

### 4.3. Evaluación y revelación

La fase de evaluación comprueba el compromiso de etiquetas y la cobertura/alineación de predicciones; compara candidatos y referencias bajo las métricas y condiciones registradas. Se conserva evidencia de abstenciones, ausencia de predicciones e identidad de casos.

El resultado puede mostrar que la comparación es insuficiente o que no se justificó superioridad. No se reejecuta scoring con parámetros alterados después de observar etiquetas bajo la misma identidad. El CLI de holdout permite invocar fases explícitas; los pipelines de los modelos delegan esta función, no implementan otro registro de holdout.

## 5. Contratos y límites

| Entrada | Condición |
|---|---|
| Artefacto candidato/referencia | Hash, esquema y procedencia identificados. |
| Cohorte | Casos y grupos definidos, elegibilidad y exposición auditadas. |
| Protocolo | Métricas, umbrales, comparabilidad y condiciones predeclaradas. |
| Predicciones | Una salida por caso elegible o estado de insuficiencia explícito. |
| Etiquetas | Verdad medida, comprometida y revelada según fase. |

Las métricas comunes viven en Core; los modelos poseen sus predictores; Persistence gestiona estados; Results conserva evidencias. La demostración y los estudios con OOF archivados no se convierten automáticamente en holdout independiente.

## 6. Verificación

Las pruebas de evaluación, lifecycle y contratos prospectivos deben comprobar identidad, etiquetas ausentes durante scoring, comparación pareada y rechazo de promociones no autorizadas. ARQ-048 separa evaluación/promoción; ARQ-021/041 vinculan los diagnósticos de ambos modelos con procedimientos de verificación. Los resultados de tests sintéticos verifican las guardas, no la independencia real de una cohorte.
