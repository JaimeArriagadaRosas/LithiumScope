# Modelo 1 — regresión geoquímica

## 1. Pregunta científica

El modelo estima la concentración de litio elemental en ppm a partir de características de una muestra de roca. La hipótesis es que la composición química y el contexto geológico contienen asociaciones empíricas útiles para regresión. No se estima una reserva, un volumen, una ley de explotación ni una relación causal mineralógica.

$$
\hat{Li}_i=f_\theta(x_i)
$$

$x_i$ representa los predictores admitidos de la observación; Li medido es exclusivamente el objetivo. La función aprende relaciones a partir de la población observada y su aplicabilidad depende de soporte químico, método y dominio.

## 2. Fundamento geológico y fuente

El origen histórico se vincula a Mamani, Wörner y Sempere (2010), cuya compilación examina variación geoquímica del oroclino andino central. Se utilizó un mirror público y posteriormente se armonizaron registros GEOROC. La disponibilidad del mirror no certifica equivalencia exacta con la distribución institucional.

La interpretación de los elementos mayores, traza y variables derivadas se apoya en procesos de diferenciación, fuente y contexto petrológico. No se presume que cada variable sea un indicador causal de Li. En particular, Fe2O3 y hierro total requieren una convención analítica; los proxies de Mg/Fe y saturación de alúmina no son los índices molares convencionales.

## 3. Evolución de la población

| Población | Papel metodológico |
|---|---|
| 1.120 observaciones | Referencia histórica interna previa a ampliación. |
| 3.420 observaciones | Población ampliada de desarrollo espacial; 2.744 GEOROC y 676 Mamani09. |
| 3.263 observaciones | Población reducida de comparación académica/competencia ordinaria del 30/11. |
| 3.028 observaciones | Dominio fijo 6–43 ppm de la campaña final. |

No se trata de observaciones acumuladas de forma monótona. La composición, reglas y particiones cambian. La población ampliada registró mediana 15 ppm, Q75 21,6, Q95 44, Q99 240 y máximo 4.160. El carácter asimétrico y la dependencia por grupo motivaron diagnósticos de soporte.

### 3.1. Cierre de fuentes

La búsqueda dirigida examinó candidatos con cobertura de concentraciones y química compatibles. Se comprobaron solapamientos de GEOROC, Chen, Meixner, Puna y Macusani. Las fuentes adicionales no se admitieron por tamaño: Chen ofrecía poco soporte de cola, Macusani presentaba exposición y extremos de soporte químico limitado, otras fuentes carecían de variables o identidad suficiente.

C2, una intervención conservadora de ponderación de observaciones Chen en TRAIN, mejoró RMSE medio de 7,074911 a 7,053262 ppm y empeoró RMSE de cola. No cumplió criterios de adopción. La ampliación sintética previa tampoco aportó mejora suficiente. Se cerró la adquisición útil para esta iteración y se centró el trabajo en la biblioteca existente.

## 4. EDA y tratamiento

```mermaid
flowchart TD
    A[Observaciones de roca total] --> B[Identidad, unidades y calidad]
    B --> C[EDA de distribución y soporte]
    C --> D[Población y características]
    D --> E[Particiones académicas y espaciales]
    E --> F[Tratamientos y competencia]
    F --> G[Refinamiento dirigido]
    G --> H[Comparación final]
```

La auditoría de preparación ordinaria conservó 4.765 filas iniciales, 3.692 con objetivo válido, 3.506 después de la delimitación correspondiente y 3.263 tras calidad/preparación. La matriz final tenía 33 predictores. Las variables derivadas se calculan según versión; los transformadores aprendidos se ajustan en TRAIN.

El preflight registra coordenadas, grupos y posibles conflictos. La presencia de 1.239 pares de coordenadas repetidos en el cierre final y de dos duplicados exactos predictor+target no permite declarar independencia física universal. Se conservan advertencias sobre precisión y CRS.

### 4.1. Cola y heterogeneidad

En la auditoría espacial B11, dos grupos (25 y 48 observaciones) concentraron 94,89% de SSE y 89 casos Li≥100 concentraron 92,50%. En la competencia reducida, 135 casos >40 ppm (4,14%) explicaron aproximadamente 51,37% del SSE de XGBoost ordinario.

Esto ilustra que minimizar RMSE puede estar dominado por pocos estratos. No autoriza retirar observaciones de TEST según sus errores. El EDA distingue escasez de soporte químico, dependencia espacial, posible material distinto y errores analíticos.

### 4.2. Comparación de tratamientos

Se estudiaron tres variantes de población TRAIN con referencia RF/HGB:

| Tratamiento | RMSE de cribado | MAE | R² |
|---|---:|---:|---:|
| trim_only | 7,640488 | 4,236722 | 0,569997 |
| balanced_2700 | 7,699910 | 4,315160 | 0,562659 |
| balanced_2400 | 7,776401 | 4,403243 | 0,554210 |

Los 30 ajustes pertenecen al cribado de la cohorte amplia reducida de 3.263 y fueron reutilizados como antecedente, no repetidos para los 3.028 casos finales. El último run conserva fits_this_run=0 para cribado y registra explícitamente su ámbito histórico. No presentar estas cifras como evaluación del dominio 6–43.

## 5. Desarrollo experimental previo

El trabajo histórico estudió capacidad de estimadores, pérdidas y combinación de predicciones sobre la referencia académica enriquecida. Estos experimentos emplean sus propios espacios de características y presupuestos; no son un ranking único comparable con la competencia posterior de 33 predictores.

### 5.1. Pérdidas HGB

| Pérdida | RMSE medio | MAE medio | RMSE cola >40 |
|---|---:|---:|---:|
| Cuadrática | 7,074911 | 3,892598 | 24,888575 |
| Poisson | 7,342075 | 3,845246 | 28,506887 |
| Gamma | 7,475108 | 3,920118 | 29,150437 |
| Cuantil 0,60 | 7,595791 | 4,116071 | 28,276044 |
| Absoluta | 7,985510 | 4,088510 | 31,843241 |

La pérdida cuadrática conservó menor RMSE en los cinco folds exteriores. Poisson redujo MAE y empeoró cola. Ninguna alternativa fue elegible frente al control bajo las guardas de esa campaña. No se deduce que una pérdida sea universalmente inferior.

### 5.2. Otros métodos de boosting

| Variante | RMSE medio | R² medio | RMSE cola |
|---|---:|---:|---:|
| HGB cuadrático | 7,074911 | 0,631231 | 24,888575 |
| XGB regularizado | 7,127917 | 0,626442 | 25,381794 |
| XGB cuadrático | 7,149983 | 0,623523 | 25,359126 |
| CatBoost Expectile | 7,347144 | 0,601816 | 26,023632 |
| CatBoost RMSE | 7,368192 | 0,600835 | 26,676692 |
| XGB Pseudo-Huber | 7,531363 | 0,582064 | 26,124092 |
| CatBoost Huber | 7,699048 | 0,562972 | 29,018125 |

Expectile pondera asimétricamente error cuadrático y no equivale a cuantil. La comparación CatBoost con control archivado no aísla causalmente la pérdida porque el backend histórico no está certificado. La campaña no agotó matemáticamente todos los espacios de búsqueda.

### 5.3. Calibración y stacking

| Política de postentrenamiento | RMSE medio | RMSE cola | Decisión histórica |
|---|---:|---:|---|
| HGB identidad | 7,074911 | 24,888575 | Control. |
| Calibración seleccionada internamente | 7,071948 | 24,830341 | Mejora marginal; IC delta RMSE incluye cero. |
| Mezcla fija HGB/XGB 50/50 | 7,021003 | 24,996926 | Falla guarda de cola. |
| Convex stack | 7,034942 | 25,073425 | Falla cola. |
| Ridge stack | 7,034486 | 24,844553 | Candidato histórico de integración. |
| Residual no lineal | 7,094513 | 24,723986 | Empeora RMSE total. |

Se usó evidencia OOF interior mediante cross-fitting, sin utilizar TEST exterior para ajustar correctores. La selección de calibración mejoró RMSE solo 0,042%; el intervalo agrupado de delta global [-0,063239; 0,031412] incluye cero. Ridge cumplió guardas históricas con mejora pequeña; no fue promovido ni apilado automáticamente con otros correctores.

## 6. Competencia ordinaria del 30/11

La competencia se realizó sobre 3.263 filas y 33 predictores, con cinco folds exteriores académicos y búsqueda interior según el protocolo. Los errores se reportan en ppm.

| Familia | RMSE medio | MAE medio | R² medio |
|---|---:|---:|---:|
| XGBoost | 7,2079 | 3,9972 | 0,6180 |
| HistGradientBoosting | 7,4785 | 4,1580 | 0,5869 |
| CatBoost | 7,7716 | 4,2693 | 0,5576 |
| Random Forest | 7,7881 | 4,3301 | 0,5536 |
| SVM-RBF | 8,6117 | 4,6558 | 0,4546 |
| TabNet | 9,9567 | 5,8956 | 0,2644 |

El ganador fue XGBoost identity (run training_20261130_072318_m0300_4f385550). La prioridad pasó a refinamiento de XGBoost/HGB sin adquisición adicional. La comparación espacial global del XGB ordinario sobre esos casos obtuvo RMSE 9,096793 frente a 10,030804 de referencia.

El error TRAIN medio de XGB (RMSE 1,339859) frente a TEST 7,207924 motivó revisar complejidad y generalización. No se explica toda la brecha por sobreajuste; existen diferencias de distribución y soporte.

## 7. Refinamiento final

Se acotaron hiperparámetros por fold sobre referencias recuperadas, incluyendo regularización, min_child_weight y gamma. Se estudiaron ponderaciones de cola, objetivos y transformaciones, sin repetir cribado de tratamientos ni EDA compatible.

El control refinado alcanzó RMSE medio 7,117481 y R² 0,626795. Los brazos ponderados no lo superaron. La comparación de identidad histórica reoptimizada y otras pérdidas se conservó como desarrollo. El cambio decisivo fue fijar explícitamente el dominio académico 6–43 ppm.

### 7.1. Dominio y retención

| Elemento | Valor |
|---|---:|
| Fuente preparada | 3.263 |
| Retenidas | 3.028 |
| Excluidas bajo 6 ppm | 141 |
| Excluidas sobre 43 ppm | 94 |
| Retención | 92,80% |
| Predictores | 33 |
| Grupos espaciales | 229 |

El dominio se aproximó desde gráficos de una referencia académica; no se conoce un límite publicado exacto. Los cortes se fijaron como definición del ámbito, no a partir de errores individuales de TEST. Se conservaron asignaciones exteriores heredadas y originales.

El diagnóstico de OOF histórico sobre dominio común tuvo cero fits. La nueva campaña sí ajustó dentro de ese dominio y utiliza transformación identity. El contraste distingue un subconjunto post hoc de predicciones amplias de un modelo realmente ajustado sobre población restringida.

### 7.2. Cierre académico interno

| Variante | RMSE medio | MAE medio | R² medio | RMSE global |
|---|---:|---:|---:|---:|
| Control refinado histórico | 5,137018 | 3,310945 | 0,590430 | 5,136906 |
| Identidad histórica RMSE | 5,226931 | 3,337118 | 0,576277 | 5,228965 |
| XGBoost academic_domain | **4,700720** | **3,126058** | **0,656599** | **4,703078** |

La mejora relativa de RMSE medio respecto al control común es 8,49%. Se trata de desarrollo sobre los mismos 3.028 casos de comparación.

### 7.3. Referencia académica descriptiva

Los valores de la referencia OASIS fueron recuperados de la auditoría de cierre del proyecto. Se conservan como antecedente de comparación, no como fuente científica original de teoría.

| Referencia | N | RMSE medio | R² medio |
|---|---:|---:|---:|
| OASIS RF | 681 | 5,361 | 0,499 |
| OASIS XGBoost | 681 | 5,528 | 0,467 |
| OASIS TabNet | 681 | 5,828 | 0,399 |
| OASIS SVM | 681 | 6,124 | 0,348 |
| LithiumScope XGB final | 3.028 | 4,700720 | 0,656599 |

El resultado propio reduce RMSE medio 12,32% respecto a la mejor referencia numérica RF. No representa error porcentual en concentración. El GPT histórico se evaluó con test fijo de 50, RMSE global 6,934, R² −0,157 y MAE 5,162; no es una media de folds comparable.

La mayor población (4,45 veces) y las métricas no prueban superioridad estadística: no se dispone de OOF y folds idénticos de la referencia ni de un holdout común. No atribuir métricas no declaradas.

## 8. Comparación espacial interna

| Variante sobre 3.028 casos | RMSE global | MAE global | R² | P90 EA |
|---|---:|---:|---:|---:|
| XGBoost academic_domain | 5,676760 | 4,049919 | 0,500935 | 9,743597 |
| Release de referencia | 8,100972 | 5,164533 | −0,016321 | 12,283164 |
| Control refinado | 6,824794 | 4,575088 | 0,278667 | 11,151832 |
| Identity RMSE previa | 6,452215 | 4,373887 | 0,355276 | 10,298530 |

El RMSE espacial se reduce 29,92% frente al release de referencia, MAE 21,58% y R² aumenta 0,517255. Frente a identidad histórica la mediana de error absoluto es marginalmente peor (2,778819 vs 2,777250); no afirmar mejora universal.

Es validación espacial retrospectiva dentro de dominio restringido con parámetros seleccionados académicamente. Los casos son conocidos durante desarrollo. No equiparar con evaluación prospectiva.

## 9. Identidad y estado final

| Campo | Registro |
|---|---|
| Run | training_20261201_130918_m0300_c8ab98f4 |
| Firma | cf2164cfac1a3d48309445b909f94ca8af2686eb6f9080b3fede42bffb7edc28 |
| Fuente SHA-256 | 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94 |
| Estado | completed |
| Ganador | xgboost__academic_domain |
| Transformación | identity |
| release_gate_pass | false |

En las tablas globales OOF académicas: MAE 3,125875 ppm, R² 0,657453, mediana EA 1,891740, varianza explicada 0,657601, sesgo +0,097929 y P90 7,890058. Se verificó el manifiesto local de cierre. No se realizó un nuevo fit ni activación.

## 10. Inferencia y límites científicos

El artefacto transforma entradas compatibles, estima Li y registra advertencias. Una estimación fuera de 6–43 ppm no queda certificada por el entrenamiento de dominio. El perfil marginal evalúa soporte de predictores, no conoce el Li verdadero. No confundir el dominio de concentración de entrenamiento con un filtro garantizado de salidas.

La banda de residuos OOF q90 es una referencia de error observada, no un intervalo externo calibrado. La regresión es apoyo a evaluación de muestras, no reemplazo de laboratorio.

## 11. Base de evidencia

Fundamentos: Mamani et al. (2010), Breiman (2001), Chen y Guestrin (2016), Friedman (2001), Roberts et al. (2017). Resultados: registros históricos M1_FUENTES_Y_CIERRE, M1_AUDITORIA_ENTRENAMIENTO, M1_AUDITORIA_POSTENTRENAMIENTO, M1_SELECCION_REDUCCION_DATOS_20261129 y M1_CIERRE_CIENTIFICO_20261201 (706f7a3f), más run.json local de la campaña final. Los resultados internos son evidencia de desarrollo, no publicaciones originales de los métodos.
