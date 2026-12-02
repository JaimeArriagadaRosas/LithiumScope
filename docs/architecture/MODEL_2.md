# Model 2 — arquitectura

## 1. Responsabilidad y alcance

`src/lithiumscope/model_2/` posee la preparación científica de muestras e imágenes, extracción de representación espectral, competencia de clasificación, validación espacial, calibración, refinamiento, evaluación final e inferencia. Su salida es una puntuación de prioridad relativa bajo un contrato de representación y etiqueta.

La arquitectura mantiene independientes los datos geoquímicos utilizados para construir referencias y las características que recibe el clasificador. M2 no utiliza la concentración estimada por M1 como predictor. La coincidencia espacial entre muestra y parche, la calidad de observación, la identidad del sitio y las particiones son componentes del contrato de evaluación.

## 2. Organización interna

```text
model_2/
├── pipeline.py
├── representation_names.py
├── schema.py
├── data/
├── preparation/
│   ├── features/
│   ├── sources/
│   └── targeted/
├── eda/
├── validation/
├── training/
│   ├── algorithms/
│   ├── calibration/
│   ├── execution/
│   ├── optimization/
│   └── preprocessing/
├── evaluation/
├── diagnostics/
├── methodology/
│   ├── evaluation/
│   ├── spectral/
│   └── validation/
├── fine_tuning/
├── final_evaluation/
└── prediction/
```

| Área | Contrato |
|---|---|
| data | Manifiestos, disponibilidad, expansión y caché de características. |
| preparation | Coordenadas, asociación, calidad, extracción y matrices. |
| eda | Exploración descriptiva de población, imágenes y representación. |
| validation | Configuración, calidad, grupos y sensibilidad espacial. |
| training | Competencia, estimadores, calibración y optimización. |
| evaluation | Métricas, OOF, umbrales, ranking y guardas. |
| diagnostics | Generalización, independencia, brecha y sensibilidad. |
| methodology | Contratos espectrales, de evaluación y validación. |
| fine_tuning | Búsqueda acotada sobre la referencia completada. |
| final_evaluation | Comparación retrospectiva y eventual candidato espectral-geográfico. |
| prediction | Contrato de entrada, representación e inferencia compatible. |

## 3. Orquestación

`pipeline.run_training` verifica el entorno de entrenamiento y carga la configuración lógica de M2. Si corresponde a la política de tratamiento dirigido, resuelve el manifest configurado y exige evidencia de preparación compatible; en otros caminos resuelve la fuente explícita o expandida mediante el servicio de aprovisionamiento.

`training/prospective.py` conserva la separación de la evaluación prospectiva cuando se habilita explícitamente. El runner de competencia no convierte automáticamente datos de demostración o candidatos GEOROC en entrenamiento admisible.

```mermaid
flowchart TD
    A[Manifest de muestras] --> B[Verificación de fuente y parches]
    B --> C[Representación espectral]
    C --> D[Matriz preparada y QA]
    D --> E[EDA y preflight]
    E --> F[Grupos y folds]
    F --> G[Competencia espacial]
    G --> H[OOF, ranking y referencia]
    H --> I[Fine-tuning RF/ET]
    I --> J[Evaluación final]
    J --> K{Candidato justificado}
    K -->|Sí| L[Persistencia versionada]
    K -->|No| M[Conservar referencia]
```

Las etapas representadas no implican que todas se ejecuten en una misma invocación. El refinamiento requiere una competencia completa y compatible. El entrenamiento habitual no vuelve a lanzar todos los experimentos históricos.

## 4. Datos, escenas y representación

### 4.1. Manifest y gestión de imágenes

| Archivo | Responsabilidad |
|---|---|
| data/sample_source.py | Resolver observaciones geoquímicas de origen. |
| data/builder.py | Construir manifest de asociación muestra/parche. |
| data/acquisition_state.py | Registrar estado de adquisición y fallos. |
| data/checkpoint_contract.py | Compatibilidad de avances de adquisición. |
| data/source_screening.py | Cribado de fuentes bajo criterios explícitos. |
| data/expansion_candidates.py / expansion_vnext.py | Contratos de incorporación de candidatos y cohorte ampliada. |
| data/feature_cache.py | Identidad de origen, lectura y publicación de caché espectral. |

Tools/acquisition/sentinel2 posee el acceso STAC, selección de escenas y extracción de ventanas; Datasets resuelve fuentes, rutas portables y validación de archivos. El manifest relaciona observación, concentración, ubicación, escena y archivo de imagen; conserva información de calidad y procedencia cuando está disponible.

La existencia de una ruta local no demuestra que un parche esté correctamente asociado o sea utilizable. El contrato de manifest congelado protege la población histórica; un manifest de expansión tiene identidad diferente.

### 4.2. Preparación científica

| Archivo o área | Función |
|---|---|
| preparation/coordinates.py | Normalización y verificación de coordenadas. |
| preparation/sample_matching.py | Asociación de muestra e imagen. |
| preparation/imagery.py | Lectura de imagen compatible con el flujo M2. |
| preparation/image_preprocessing.py | Preprocesamiento según contrato del artefacto. |
| preparation/patch_contract.py | Contrato espacial y espectral de parche. |
| preparation/features/ | Extractores, representación y construcción de entradas específicas. |
| preparation/sources/ | Resolución de fuentes científicas de preparación. |
| preparation/targeted/ | Preparación dirigida, validación de población y cierre. |
| preparation/training_matrix.py | Construcción de tabla de características a partir del manifest. |
| preparation/training_data.py | Resolución de matriz y caché con identidad verificada. |

`training_matrix.build_training_set` exige las columnas de concentración y ruta de imagen; resuelve cada ruta, lee el parche, aplica preprocesamiento, extrae características, conserva referencia y grupo. Si no existen pares utilizables, bloquea el cálculo. La concentración y grupo son campos de contrato, no automáticamente predictores.

La preparación dirigida distingue calidad, cobertura, elegibilidad TRAIN y disposiciones de población. Los manifiestos y el cierre se verifican antes de reutilizar matrices. No sustituir un parche incompatible por un arreglo sintético de dimensiones correctas.

### 4.3. Representación espectral

La representación se identifica por esquema, nombres y orden de bandas, extractor, tratamiento de nodata y configuración de normalización. Los descriptores se calculan sobre las observaciones permitidas. Los ajustes aprendidos se realizan posteriormente en TRAIN.

| Esquema | Papel arquitectónico |
|---|---|
| 126 descriptores | Contrato multibanda histórico de referencia. |
| 170 descriptores | Extensión espectral red-edge de la representación v4. |
| 164 descriptores | Variante sin seis descriptores redundantes identificados. |

El número de variables no sustituye la lista exacta del bundle. El filtrado de características de un estimador puede reducir su dimensión efectiva. No rellenar features red-edge ausentes para simular compatibilidad de un modelo que las exige. La normalización por parche y la escala física deben corresponder al extractor elegido.

`methodology/spectral/` concentra contratos y comparaciones de representación; `preparation/features/` implementa la extracción operativa. Las campañas de cambios radiométricos, textura, múltiples escenas o calidad de sitio se ejecutan como estudios explícitos en Experiments.

### 4.4. Caché

`load_model_2_training_frame` construye una identidad de manifest, configuración y archivos asociados. La ruta de caché verificada se identifica por hash canónico; una entrada compatible se puede reutilizar sin recalcular todas las características. Ante ausencia o incompatibilidad, se ejecuta el extractor. Antes de publicar se compara de nuevo la identidad de las fuentes.

```mermaid
flowchart TD
    A[Manifest y archivos de imagen] --> B[Identidad de origen]
    B --> C{Caché íntegra y compatible}
    C -->|Sí| D[Matriz verificada]
    C -->|No| E[Extracción]
    E --> F{Origen no cambió}
    F -->|Sí| G[Publicar caché]
    F -->|No| H[Bloquear publicación]
    G --> D
```

La caché no autoriza cambiar la población congelada ni sustituye el control de calidad. Los resultados de extracción no son un estimador entrenado.

## 5. EDA

| Archivo | Responsabilidad |
|---|---|
| eda/pipeline.py | Coordinar población y evidencia descriptiva. |
| eda/population.py | Identidad, composición y elegibilidad de muestras. |
| eda/quality.py | Calidad, cobertura y ausencias. |
| eda/spectral_review.py | Perfil de representación y características. |
| eda/statistics.py | Estadísticas de distribución. |
| eda/visualization.py | Figuras descriptivas. |
| eda/artifacts.py | Tablas y evidencia específica de muestras, escenas y parches. |

El EDA reutiliza la preparación compatible, no una implementación duplicada de extractores. La evidencia describe población, fuente, escenas, grupos y descriptores. La firma impide presentar un análisis de otra cohorte como evidencia vigente. No estima calibración, desempeño exterior ni sobreajuste por el mero hecho de generar histogramas y correlaciones.

## 6. Validación y contratos de etiqueta

`validation/configuration.py` verifica la configuración del protocolo; `quality.py` controla calidad de entradas; `spatial.py` construye y verifica particiones espaciales; `sensitivity.py` permite analizar sensibilidad del diseño. `evaluation/canonical_protocol.py` mantiene las asignaciones de comparación y sus restricciones.

### 6.1. Fronteras de datos

| Entidad | Papel |
|---|---|
| Li observado | Referencia supervisada; no variable espectral. |
| Umbral geoquímico | Define etiqueta binaria a partir de política y TRAIN. |
| Score | Salida del clasificador o combinación autorizada. |
| Umbral operativo | Convierte score en clasificación bajo política de evaluación. |
| Prioridad visual | Categoría de presentación; distinta de etiqueta y umbral operativo. |
| Grupo espacial | Unidad de partición; no certificado automático de independencia externa. |

Los cuantiles, calibración y selección de umbral aprendidos se estiman en TRAIN interno. TEST exterior no decide esas políticas. La cohorte histórica de 706 observaciones y sus folds congelados permiten comparaciones retrospectivas, no sustituyen la custodia de un holdout externo.

## 7. Competencia ordinaria

### 7.1. Organización del entrenamiento

| Área | Responsabilidad |
|---|---|
| training/algorithms/ | Implementaciones de RF, Extra Trees, HGB, XGBoost, CatBoost y SVM-RBF. |
| training/factory.py | Resolver estimador y configuración compatible. |
| training/preprocessing/ | Transformación de matrices, etiquetas, tratamientos y selección en TRAIN. |
| training/optimization/ | Espacios de búsqueda, evaluación interior y presupuestos. |
| training/calibration/ | Política y ajuste/calibración de scores. |
| training/execution/ | Datos científicos, manifiestos, evaluación de candidatos y finalización. |
| training/competition.py | Orquestación de competencia. |
| training/postprocess.py | Elaboración de informes y evidencia de evaluación. |
| training/prospective.py | Entrenamiento vinculado a evaluación prospectiva si está habilitada. |

Los estimadores de clasificación tienen contratos propios aunque compartan familia con M1. No se reutiliza una implementación de regresión como clasificador mediante un cambio superficial de nombre.

### 7.2. Ejecución

1. Resolver manifest y preparación compatible.
2. Crear identidad de ejecución con configuración, datos y representación.
3. Verificar grupos, población, asignaciones y evidencia de cierre.
4. Construir controles de prevalencia y referencia geográfica cuando corresponda.
5. Evaluar familias y tratamientos bajo presupuesto; ajustar únicamente en TRAIN.
6. Conservar predicciones exteriores, scores y umbrales de su fold.
7. Calcular métricas, ranking, comparaciones y elegibilidad.
8. Guardar el candidato mediante el contrato de ajuste definitivo cuando procede.

Los tratamientos de población y balance se aplican al conjunto permitido. La composición de TEST permanece identificable. La elección de calibración no se hace sobre el resultado exterior.

```mermaid
flowchart TD
    A[Fold exterior agrupado] --> B[TRAIN exterior]
    A --> C[TEST exterior reservado]
    B --> D[Etiquetas y grupos de TRAIN]
    D --> E[Validación interior]
    E --> F[Tratamiento, hiperparámetros y calibración]
    F --> G[Fit exterior]
    G --> H[Score de TEST]
    C --> H
    H --> I[OOF, ranking y guardas]
```

### 7.3. Evaluación y calibración

| Módulo | Responsabilidad |
|---|---|
| evaluation/baseline.py | Controles de prevalencia. |
| evaluation/geographic_baseline.py | Referencia espacial mediante datos TRAIN elegibles. |
| evaluation/oof_evidence.py / saved_oof.py | Publicación y reutilización de scores exteriores. |
| evaluation/thresholds.py | Evaluación de umbrales operativos bajo política. |
| evaluation/ranking.py / selection.py | Ranking y criterios de selección. |
| evaluation/release_gate.py | Guardas científicas respecto de referencias. |
| evaluation/artifacts.py | Tablas y manifiestos. |
| evaluation/maps.py / plots.py | Evidencia gráfica de evaluación. |
| evaluation/prepared_diagnostics.py | Diagnóstico de matriz y protocolo preparado. |

Se distinguen ROC-AUC, AP, balanced accuracy, Brier y métricas de operación; el ranking por media exterior no equivale a ordenar scores OOF globales. La calibración puede alterar Brier y clasificación sin mejorar discriminación. Deben conservarse todos los componentes necesarios para justificar el criterio efectivo.

## 8. Fine-tuning

`fine_tuning/pipeline.py` es el punto de entrada directo de refinamiento. Utiliza la competencia completada especificada por referencia, la población preparada y sus particiones. No vuelve a adquirir imágenes ni repite una competencia general. La búsqueda se concentra en las familias RF y ET cuando la política lo establece.

| Archivo | Responsabilidad |
|---|---|
| reference.py | Sellar competencia y comprobar identidad de fuente, OOF y particiones. |
| policy.py | Validar familias, presupuesto, pesos, umbrales y espacio focalizado. |
| execution.py | Vincular referencia, preparar opciones y comparar evidencia. |
| objective.py | Utilidad interior de discriminación, lift AP, brecha y estabilidad. |
| optimization.py | Estudios acotados y reanudables. |
| calibration.py | Comparar score raw y sigmoid sobre los mismos casos interiores. |
| comparison.py | Comparación pareada con RF/ET, controles y release histórico. |
| finalization.py | Calibración final y recuperación verificable de artefactos. |

El presupuesto y la utilidad se fijan en política; no se incrementan al observar un resultado exterior adverso. El refinamiento compara transformaciones dentro del ámbito de TRAIN y mantiene casos de evaluación comunes. Los checkpoints y las predicciones se asocian a la referencia exacta. El guard de estado conserva fallo o cancelación en lugar de presentar una campaña parcial como completa.

La elección de calibración registra restricciones sobre Brier, AUC, AP y balanced accuracy. Una mejora de una métrica aislada no permite ignorar las demás guardas.

## 9. Evaluación final espectral-geográfica

### 9.1. Referencias y fases

`final_evaluation/pipeline.run_final_evaluation` verifica la preparación y cierre, sella entradas de competencia original y refinada, y crea un RunContext con firma propia. Si una ejecución completa compatible existe, comprueba los hashes de archivos y artefacto antes de reutilizarla.

El flujo evalúa evidencia archivada de los mismos casos exteriores; no ejecuta nuevos fits exteriores de estimadores. La selección de pesos y calibración se realiza mediante scores de TRAIN interior. Se conserva la evidencia de cada brazo y se identifica explícitamente que es desarrollo retrospectivo.

| Archivo | Responsabilidad |
|---|---|
| policy.py | Política finita de pesos y tolerancias de comparación. |
| reference.py | Sellado de referencias, identidad y OOF interior. |
| geography.py | Vecino TRAIN elegible, distancia y contrato de coordenadas. |
| fusion.py | Combinación de scores, selección interior y estimador híbrido. |
| evaluation.py | Comparación de brazos espectrales y fusionados en casos comunes. |
| decision.py | Selección condicionada y reportes pareados. |
| candidate.py | Materializar únicamente el candidato justificado. |

### 9.2. Combinación

```text
Score espectral ───┐
                   ├─ combinación con peso validado en TRAIN ─> score híbrido
Score geográfico ──┘
Coordenadas ────────> distancia al vecino TRAIN y advertencia
```

La política considera pesos geográficos finitos declarados; la combinación no introduce la predicción de M1. Un híbrido requiere coordenadas verificadas del parche. Se conservan score espectral, geográfico, peso y distancia para auditar la contribución de cada componente.

La decisión compara métricas de discriminación y utilidad operativa, junto con intervalos pareados y criterio de ternas. Si no se justifica un nuevo candidato, se conservan las referencias. Cuando se guarda uno, el estado final mantiene release_gate_pass falso por ausencia de holdout externo independiente. Nominación y promoción son acciones distintas.

## 10. Diagnósticos y metodología

| Grupo | Función |
|---|---|
| competition_audit, competition_inputs, competition_metrics | Diagnóstico de evidencia de competencia. |
| generalization, learning_curves, spatial_distance_sensitivity | Evaluar soporte y sensibilidad espacial. |
| independence, domain | Auditar independencia y aplicabilidad. |
| paired_uncertainty, prior_release_evidence, release_comparison | Comparaciones pareadas y referencias archivadas. |
| spectral_overfit, spectral_overfit_inputs, science_evidence | Evidencia de representación, brechas y controles. |
| methodology/spectral | Contratos de descriptores y tratamiento espectral. |
| methodology/evaluation | Protocolos y comparación de evaluación. |
| methodology/validation | Contratos de grupos, particiones y evaluación espacial. |

Los estudios de temporalidad, calidad, expansión y representaciones alternativas pueden ser útiles sin pertenecer al entrenamiento operativo. Su código experimental conserva sus propios manifiestos y no activa modelos.

## 11. Inferencia y aplicabilidad

`prediction/predictor.score_model_2_image` recibe una imagen y bundle explícito o activo. `spectral_contract.py` prepara la entrada bajo el esquema del artefacto; `image_parser.py` y `frozen_rededge.py` resuelven contratos de imagen y red-edge específicos. El scorer es único para la inferencia individual e integrada.

| Resultado | Contrato |
|---|---|
| prospectivity_score | Score finito dentro de [0,1] o ausencia por abstención. |
| operating_positive | Comparación con umbral operativo válido. |
| priority | Baja, media o alta; categoría visual. |
| applicability_warning | Perfil completo, fuera de dominio, insuficiencia o abstención. |
| quality_status | Estado de cobertura/esquema cuando corresponde. |
| Componentes híbridos | Scores individuales, peso, distancia y advertencia geográfica. |

Si la cobertura espectral es insuficiente, se devuelve abstención en lugar de un score fabricado. La ausencia de perfil marginal completo produce INSUFFICIENT_PROFILE. La representación híbrida comprueba coherencia entre metadata y clase del estimador y exige coordenadas verificadas. Los valores de score inválidos bloquean la inferencia.

El clasificador no se ajusta al archivo que está prediciendo. La verdad observada se reserva para evaluación posterior.

## 12. Evidencia y verificación

Cada campaña conserva manifest, identidad de representación, grupos, configuración efectiva, resultados por fold, predicciones OOF, calibración, ranking y guardas. Los artefactos candidatos tienen identidad propia, no sustituyen modelos activos. La evaluación prospectiva se ejecuta por fases explícitas mediante el propietario de holdout.

| Criterios | Contrato arquitectónico |
|---|---|
| ARQ-022 a ARQ-028 | Adquisición, preparación, representación, caché y EDA. |
| ARQ-029 a ARQ-034 | Validación, competencia, calibración, umbrales y métricas. |
| ARQ-035 a ARQ-038 | Diagnóstico, metodología, inferencia y orquestación. |
| ARQ-039 a ARQ-041 | Evidencias propias, reutilización y trazabilidad de diagnósticos. |
| ARQ-074 a ARQ-076 | Estimadores independientes y separación de entrenamiento. |
| M2-01 a M2-30 | Identificadores de diagnósticos originales; asociación de tests en catálogo. |

Los tests de features, evaluación, refinamiento, preparación e inferencia protegen los contratos específicos. El resultado de una prueba no certifica que todas las muestras y etiquetas de una campaña real sean independientes.
