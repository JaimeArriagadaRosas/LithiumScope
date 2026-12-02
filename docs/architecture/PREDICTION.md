# Prediction

## 1. Responsabilidad

Prediction coordina inferencia individual e integrada, preparación de entradas, identidad de modelos y casos, análisis posterior y publicación. Los predictores específicos pertenecen a M1 y M2; las matemáticas compartidas, a Core; el renderizado, a Reporting; el almacenamiento, a Results.

La integración es posterior a las inferencias independientes. No se transforma la salida de regresión de M1 en una característica de M2 ni se utiliza la verdad observada durante la inferencia.

## 2. Organización

```text
prediction/
├── inputs/
├── execution/
├── analysis/
└── demonstration/
```

| Archivo | Función |
|---|---|
| inputs/case_identity.py | Identificadores case_id estables, únicos y sin colisiones. |
| inputs/imagery.py | Preparación de imágenes asociadas a casos. |
| inputs/model_2_cases.py | Resolución de imagen individual o manifest. |
| inputs/snapshots.py | Copia e identidad verificada de entradas. |
| execution/session.py | PredictionSession y carga de modelo con identidad. |
| execution/contracts.py | PredictionFrames, PredictionEvidence, PredictionThresholds e IntegratedPredictionResult. |
| execution/complete.py | Orquestación de predicción completa con snapshots. |
| execution/integrated.py | Inferencias independientes y análisis científico posterior. |
| execution/model_2_scoring.py | Adaptación al scorer único de M2. |
| execution/outputs.py | Coordinación de publicación y servicios de reporting. |
| analysis/comparison.py | Emparejamiento, correlaciones, concordancia y comparación de métricas. |
| analysis/metrics.py | Métricas con verdad observada cuando es válida. |
| analysis/interpretation.py | Comentarios deterministas por caso. |
| analysis/interpretation_summary.py | Interpretación conjunta de ejecución. |
| analysis/model_selection_evidence.py | Procedencia de selección histórica de modelos. |
| analysis/current_selection_evidence.py | Anexo de evidencia ligado a la pareja de candidatos. |
| analysis/text_values.py | Valores y formato textual de interpretación. |
| demonstration/cases.py | Casos de demostración, caché de imágenes y auditoría de solapamiento. |
| demonstration/automatic.py | Orquestación de demostración versionada. |

## 3. Modos de ejecución

| Modo | Entradas | Productos |
|---|---|---|
| M1 individual | Tabla compatible con esquema activo. | Concentraciones, aplicabilidad, diagnóstico y tabla. |
| M2 individual | Imagen multibanda o contrato admitido. | Score o abstención, prioridad, umbral y diagnóstico. |
| Completa | Entradas M1 y M2 vinculables. | Salidas independientes, análisis conjunto y reporte. |
| Demostración | Casos versionados y parches asociados a coordenadas. | Evidencia integrada con procedencia y evaluación retrospectiva. |

El modo no determina por sí solo la validez de la comparación. Si una entrada no permite asociar casos únicos, el análisis conjunto debe registrar insuficiencia o bloquearse según contrato.

## 4. Entrada e identidad

La sesión identifica los modelos mediante el registro activo o la selección explícita correspondiente. Conserva metadata y hash del artefacto usado, no únicamente el nombre de algoritmo. Los inputs se copian a snapshots cuando corresponde y se verifica que no cambiaron durante la preparación.

`ensure_case_ids` asigna o verifica identificadores de casos. El emparejamiento no se basa en posición de fila sin identidad; las colisiones y discrepancias se diagnostican. Los modelos pueden tener entradas y resultados faltantes distintos.

`inputs/model_2_cases.py` separa interpretación de manifest de imagen individual. El flujo de imágenes utiliza los contratos de escena, bandas y coordenadas requeridos por el modelo. Un fallo de adquisición o calidad no se reemplaza con una imagen artificial.

## 5. Inferencia integrada

```mermaid
flowchart LR
    A[Entrada tabular verificada] --> B[Predictor M1]
    C[Imagen o manifest verificado] --> D[Scorer M2]
    B --> E[PredictionFrames]
    D --> E
    E --> F[Emparejamiento]
    F --> G[Métricas y concordancia]
    F --> H[Decisión relativa]
    G --> I[PredictionEvidence]
    H --> I
    I --> J[Figuras y exportaciones]
    J --> K[Publicación por modelo]
```

El pipeline utiliza un scorer M2 común a modos individuales e integrados. No ajusta ni reoptimiza estimadores para la predicción en curso. El manejo de advertencias de calidad y dominio se conserva en las salidas y diagnósticos.

Los contratos de ejecución separan frames, métricas, umbrales, identidad y evidencias. La fase de publicación recibe estructuras completas, no inspecciona arbitrariamente resultados de otros entrenamientos para completar datos ausentes.

## 6. Análisis posterior

### 6.1. Comparaciones

`analysis/comparison.py` relaciona casos por case_id; calcula asociaciones y concordancia con valores disponibles. `metrics.py` calcula métricas externas de cada modelo cuando se dispone de Li observado y referencia válida. El score M2 y Li estimado tienen unidades y significados distintos.

| Evidencia | Interpretación arquitectónica |
|---|---|
| Li observado frente a Li estimado | Error retrospectivo M1. |
| Li observado frente a score M2 | Asociación o clasificación retrospectiva según etiqueta. |
| Li estimado frente a score M2 | Asociación entre inferencias independientes. |
| Error absoluto M1 frente a score M2 | Diagnóstico, no variable de ajuste. |
| Concordancia alta/baja | Acuerdo relativo con umbrales registrados. |
| OOD | Advertencias de aplicabilidad por modelo. |

Pearson y Spearman son asociaciones, no causalidad. No se completan métricas sin valores suficientes ni se confunde una comparación de protocolos distintos con una evaluación pareada.

### 6.2. Decisión integrada

El cálculo de Core recibe los casos emparejados y estados de aplicabilidad. Preselecciona hasta tres casos por M1; si todas las cotas inferiores utilizables están disponibles, usa su referencia física no negativa, de lo contrario usa la concentración estimada. La preferencia por casos aplicables se conserva. M2 prioriza entre los candidatos con scores válidos, distinguiendo comparación aplicable de exploratoria.

Con menos de dos scores utilizables o empate máximo no se fuerza un ganador. Las salidas incluyen estados de insuficiencia, abstención y comparabilidad. El análisis retrospectivo con verdad observada no modifica el orden previamente calculado.

### 6.3. Interpretación

Los textos se construyen de forma determinista desde evidencia, métricas, umbrales y advertencias. No explican causalmente el funcionamiento interno de un estimador opaco. `interpretation_summary.py` separa la interpretación global de las observaciones por caso. Los módulos de evidencia de selección registran las referencias de los modelos elegidos; no reconstruyen entrenamientos ausentes.

## 7. Demostración

`examples/integrated_demo/` contiene los casos versionados. `demonstration/cases.py` resuelve origen, coordenadas, variables, caché y solapamiento con fuentes disponibles. `automatic.py` coordina la inferencia sobre esos casos.

La demostración puede requerir imágenes para coordenadas identificadas. El Li observado se utiliza después de predecir. La revisión de solapamientos es contextual y no certifica que los diez casos constituyan un holdout independiente. No se promueven modelos en este flujo.

## 8. Publicación de evidencia

El área de ejecución produce resultados en staging: predicciones M1/M2, diagnósticos, tablas emparejadas, correlaciones, concordancia, interpretación, figuras, PDF y workbook según disponibilidad. Results valida la identidad y distribuye los artefactos por modelo bajo el mismo run_id.

El resultado integrado conserva manifiestos de ambos propietarios y un ámbito conjunto bajo M1, evitando duplicar todos los archivos. La reconstrucción de un reporte utiliza una vista temporal verificada, no un nuevo ajuste o nueva adquisición. Los manifests históricos mantienen sus rutas lógicas.

## 9. Progreso, errores y verificación

Los eventos distinguen carga, preparación, inferencia, análisis, gráficos, exportación y publicación. Un contador de casos avanza después de procesarlos; no se estima un porcentaje de un batch indivisible. Las abstenciones y entradas insuficientes permanecen en evidencia.

| Criterios | Contrato |
|---|---|
| ARQ-044 a ARQ-050 | Separación de cálculo, inferencia, renderizado y exportación. |
| ARQ-017 y ARQ-037 | Contratos de predicción específica y aplicabilidad. |
| ARQ-005/006 | Despacho de modos y preservación de funcionalidades individuales. |

Las pruebas de integración predictiva verifican identidad de entradas, separación M1/M2, emparejamiento, publicación y regeneración. Deben demostrar que inferencia y consulta no ajustan estimadores ni alteran el registro activo.
