# Teoría y metodología científica

## 1. Alcance

La documentación teórica explica los fundamentos, hipótesis, procedimientos y límites de la investigación predictiva. Integra geología, geoquímica, teledetección, estadística y aprendizaje automático. No constituye una guía de instalación, una especificación de arquitectura de software ni una autorización de publicación.

Se distinguen tres tipos de afirmación:

| Tipo | Qué representa |
|---|---|
| Fundamento | Conocimiento científico o matemático apoyado en literatura original. |
| Metodología aplicada | Procedimiento implementado y política efectiva de una campaña identificada. |
| Evidencia experimental | Resultado observado bajo población, protocolo y referencia determinados. |

Una metodología implementada no equivale a una hipótesis confirmada; una comparación favorable no implica necesariamente superioridad estadística. Los resultados se interpretan en el ámbito donde se obtuvieron.

## 2. Dos problemas científicos

| Dimensión | Modelo 1 | Modelo 2 |
|---|---|---|
| Pregunta | Estimar concentración de Li de una muestra. | Priorizar relativamente sitios a partir de contexto superficial. |
| Tipo de aprendizaje | Regresión supervisada. | Clasificación supervisada y ranking. |
| Entrada | Composición geoquímica y contexto admitido. | Descriptores multiespectrales; coordenadas si el candidato es híbrido. |
| Objetivo observado | Concentración en ppm. | Etiqueta derivada de Li observado con umbral definido. |
| Salida | Estimación continua en ppm. | Score entre cero y uno o abstención. |
| Unidad | Muestra/observación. | Parche asociado a un sitio y observación. |
| Riesgo dominante | Extrapolación química, cola, dependencia entre muestras. | Etiqueta indirecta, heterogeneidad superficial y dependencia espacial. |

Los dos modelos se ajustan e infieren independientemente. El resultado de M1 no se transforma en característica de M2. La decisión conjunta es una política posterior que requiere asociación inequívoca entre casos.

## 3. Flujo metodológico

```mermaid
flowchart TD
    A[Fundamentos y pregunta científica] --> B[Fuentes y procedencia]
    B --> C[EDA descriptivo]
    C --> D[Tratamiento y control de calidad]
    D --> E[Construcción de características]
    E --> F[Particiones y contratos]
    F --> G[Competencia y ajuste interior]
    G --> H[Evaluación exterior de desarrollo]
    H --> I[Refinamiento dirigido]
    I --> J[Comparación final y selección]
    J --> K[Artefacto congelado]
    K --> L[Inferencia independiente]
    L --> M[Aplicabilidad y decisión integrada]
    K --> N[Evaluación prospectiva independiente]
```

La validación es transversal. Antes de ajustar se definen unidades, identidades y particiones. Durante ajuste se reservan datos externos a cada búsqueda. Después se comparan evidencias y se conservan los límites. La evaluación prospectiva es distinta de la evaluación exterior de desarrollo de una validación cruzada.

### 3.1. Ciclo de datos

El EDA describe, no decide automáticamente qué observaciones eliminar. La preparación convierte observaciones a un esquema reproducible, preservando origen y razones de exclusión. Los tratamientos que aprenden parámetros o modifican composición de ajuste se restringen a TRAIN. Las variables derivadas deben conservar significado físico y contrato numérico.

### 3.2. Ciclo de estimadores

La competencia compara familias y tratamientos con controles comunes. La optimización interior selecciona hiperparámetros; el TEST exterior produce evidencia. El refinamiento estudia limitaciones de una referencia ya entrenada y debe conservar comparabilidad. El ajuste definitivo persiste un candidato, no una autorización automática de uso.

### 3.3. Inferencia

Un artefacto congelado aplica sus transformaciones y función aprendida a entradas compatibles. Los perfiles de dominio y calidad delimitan la interpretación. Las estimaciones de Li y los scores no son mediciones de laboratorio, reservas minerales, recuperabilidad ni viabilidad económica.

## 4. Cómo interpretar la documentación

Los ejemplos matemáticos son ilustrativos salvo que identifiquen una ejecución real. Las campañas históricas se conservan por su evidencia, no porque sigan siendo el camino operativo. Se distingue entre hipótesis ensayadas, tratamientos elegidos y decisiones descartadas. Los resultados anteriores a una nueva política no deben trasladarse automáticamente a esta.

La bibliografía recoge fuentes originales, artículos y documentación técnica. Los antecedentes internos se identifican como evidencia del proyecto; no sustituyen fuentes científicas publicadas. Las citas autor-año se usan dentro de los capítulos y se desarrollan en la bibliografía.

## 5. Índice de fundamentos

| Documento | Contenido |
|---|---|
| [Fundamentos](FOUNDATIONS.md) | Estadística, probabilidad, aprendizaje supervisado, optimización y generalización. |
| [Geología](GEOLOGY.md) | Contexto andino, geoquímica del litio, petrología y teledetección. |
| [Fuentes](DATA_SOURCES.md) | Procedencia, admisibilidad, representatividad y catálogo de fuentes. |

## 6. Índice metodológico

| Documento | Contenido |
|---|---|
| [EDA](EDA.md) | Diagnóstico descriptivo, calidad, distribución, cobertura y conflictos. |
| [Tratamiento de datos](DATA_TREATMENT.md) | Armonización, censura, selección, imputación, ponderación y aumento. |
| [Características](FEATURE_ENGINEERING.md) | Fórmulas geoquímicas, espectrales y contratos de extracción. |
| [Entrenamiento](TRAINING.md) | Familias de estimadores, funciones objetivo, optimización y competencia. |
| [Fine-tuning](FINE_TUNING.md) | Refinamiento, objetivos alternativos, calibración y fusión. |
| [Validación](VALIDATION.md) | Particiones, métricas, comparación, incertidumbre y holdout prospectivo. |

## 7. Índice de aplicación

| Documento | Contenido |
|---|---|
| [Modelo 1](MODEL_1.md) | Desarrollo científico de la regresión geoquímica. |
| [Modelo 2](MODEL_2.md) | Desarrollo científico de la prospectividad espacial. |
| [Predicción](PREDICTION.md) | Inferencia, aplicabilidad, incertidumbre y abstención. |
| [Decisión integrada](INTEGRATED_DECISION.md) | Priorización conjunta, reglas y limitaciones. |

## 8. Material de consulta

| Documento | Contenido |
|---|---|
| [Glosario](GLOSSARY.md) | Definiciones, siglas y símbolos. |
| [Referencias](REFERENCES.md) | Bibliografía y fuentes primarias. |
