# Glosario científico, matemático y técnico

## 1. Criterio de consulta

Las definiciones distinguen significado científico general, uso específico de M1/M2 y contratos de desarrollo. Se organizan alfabéticamente. Una abreviatura de una columna no sustituye la definición del protocolo que la produjo.

### A

| Término | Definición |
|---|---|
| A_CNK_proxy | Relación de masa Al2O3/(CaO+Na2O+K2O) implementada; no equivale a A/CNK molar. |
| Abstención | Ausencia deliberada de score o ganador cuando no se cumplen condiciones de evidencia o comparación. |
| Accuracy | Fracción de decisiones de clasificación correctas; puede resultar optimista cuando hay desequilibrio. |
| Admisibilidad | Cumplimiento documentado de condiciones de material, método, variables, procedencia y población. |
| Algoritmo | Procedimiento de ajuste o cálculo; una familia puede admitir muchos hiperparámetros. |
| Analito | Elemento o compuesto cuya cantidad se mide en un análisis. |
| AP | Average Precision: promedio de precisión ponderado por incrementos de recall; dependiente de prevalencia. |
| Aplicabilidad | Evidencia de soporte de la entrada respecto a la población de entrenamiento. |
| Arco magmático | Región de actividad magmática asociada habitualmente a subducción. |
| Armonización | Conversión documentada a unidades, nombres y semántica compatibles. |
| Artefacto | Objeto persistido de una ejecución; puede contener estimador, metadata y contrato. |
| Asimetría | Falta de simetría de una distribución respecto de su centro. |
| Asimilación | Incorporación de material de roca circundante a un magma. |
| AUC | Área bajo una curva; en M2, ROC-AUC si no se especifica otro contexto. |
| Augmentation | Creación de variantes sintéticas para ajuste; no produce nuevas mediciones independientes. |

### B

| Término | Definición |
|---|---|
| Bagging | Agregación de modelos ajustados sobre muestras remuestreadas. |
| Balanced Accuracy (BA) | Media de sensibilidad y especificidad en clasificación binaria. |
| Banda espectral | Intervalo de respuesta de un sensor a radiación de determinadas longitudes de onda. |
| Baseline | Control simple evaluado bajo protocolo común para contextualizar el rendimiento. |
| Bias | Sesgo; en métricas M1, media de predicción menos observación. |
| Boosting | Construcción secuencial de un ensamble que optimiza una pérdida. |
| Bootstrap | Remuestreo con reemplazo para estimar variabilidad; puede aplicarse por grupos. |
| Brier | Media de diferencias cuadráticas entre score y etiqueta binaria. |
| BSI | Bare Soil Index; contraste de bandas asociado a suelo expuesto y cubierta. |
| Buffer | Zona o distancia de separación espacial utilizada en diagnóstico/validación. |

### C

| Término | Definición |
|---|---|
| Calibración | Ajuste de relación entre salidas y referencias; en clasificación, score frente a frecuencia. |
| Candidato | Modelo persistido y nominado para revisión; no necesariamente activo o publicable. |
| CatBoost | Familia de gradient boosting con mecanismos ordenados y tratamiento categórico. |
| Censura analítica | Valor exacto desconocido, pero acotado por un límite de medición reportado. |
| Clase positiva | Etiqueta de interés definida por criterio explícito; en M2, Li sobre corte del protocolo. |
| Clipping | Truncamiento de valores a límites definidos; no equivale a medición. |
| Cluster | Agrupación de observaciones bajo una regla de similitud o proximidad. |
| Cohorte | Conjunto de observaciones definido para un procedimiento concreto. |
| Cola | Región de valores extremos de una distribución; en M1 suele referirse a concentraciones altas. |
| Composición | Conjunto de proporciones de componentes de un material; condicionado por total. |
| Concentración | Cantidad de analito por cantidad de material; no masa total de depósito. |
| Concordancia | Acuerdo entre resultados según reglas de comparación explícitas. |
| Correlación | Medida de asociación; no establece causalidad. |
| Covarianza | Medida de variación conjunta de dos variables. |
| Cristalización fraccionada | Separación de cristales de un líquido magmático que modifica su composición. |
| Cross-fitting | Ajuste por particiones que produce salidas fuera de muestra para un nivel posterior. |
| CRS | Coordinate Reference System; sistema que define interpretación de coordenadas. |
| Cuantil | Valor que delimita una fracción ordenada de una distribución. |

### D

| Término | Definición |
|---|---|
| Dataset | Conjunto de datos identificado por contenido y procedencia. |
| Datum | Referencia geodésica usada para describir posiciones. |
| Deduplicación | Resolución de registros que representan la misma observación bajo evidencia. |
| Descriptor | Resumen calculado de una observación, como estadísticos de banda. |
| Desviación estándar | Raíz de varianza; dispersión en la unidad original. |
| Discriminación | Capacidad de ordenar o separar clases, distinta de calibración. |
| DN | Digital Number; valor digital radiométrico antes de una conversión física explícita. |
| Dominio | Ámbito de población o entradas para el cual se plantea una pregunta científica. |

### E

| Término | Definición |
|---|---|
| EDA | Exploratory Data Analysis: diagnóstico descriptivo previo al tratamiento/ajuste. |
| Elemento incompatible | Elemento que bajo un sistema mineral–líquido particular se concentra preferentemente en el líquido. |
| Elemento traza | Elemento presente en concentraciones relativamente pequeñas. |
| Endpoint | Objetivo y criterio de etiqueta definido para una evaluación. |
| Ensamble | Combinación de varios estimadores. |
| Época | Paso de entrenamiento neuronal sobre la población de ajuste según el esquema de batches. |
| Error absoluto | Magnitud \|predicción−observación\|, sin dirección. |
| Escalamiento | Transformación numérica de magnitudes mediante una política fija o aprendida. |
| Escena | Adquisición satelital identificada por sensor, fecha y geometría. |
| Estimador | Función o procedimiento que aprende parámetros y produce predicciones. |
| Etiqueta | Valor objetivo asignado a una observación supervisada. |
| Expectile | Estimación de posición basada en pérdida cuadrática asimétrica; no un cuantil. |
| Exposición | Uso o consulta de una fuente/sitio durante desarrollo, aunque no haya entrado a un fit. |
| Extra Trees | Ensamble de árboles con aleatorización adicional de atributos y cortes. |
| Extrapolación | Predicción fuera del soporte de datos o combinaciones aprendidas. |

### F

| Término | Definición |
|---|---|
| F1 | Media armónica de precision y recall. |
| Feature | Variable de entrada de un estimador; puede ser medida o calculada. |
| Fine-tuning | Refinamiento dirigido de referencia con hipótesis y presupuesto acotados. |
| Fit | Ajuste de parámetros de un transformador o estimador a datos permitidos. |
| Fold | Subconjunto identificado utilizado en una partición de validación cruzada. |
| FPR | False Positive Rate: fracción de negativos clasificados positivos. |
| Fuga de información | Acceso indebido a información reservada durante ajuste, tratamiento o selección. |
| Fusión | Combinación de scores; en M2 final, mezcla convexa espectral-geográfica. |

### G

| Término | Definición |
|---|---|
| GAP | Brecha entre métrica TRAIN y validación según el protocolo; no métrica universal de error. |
| GEOROC | Compilación de geoquímica de rocas y minerales con procedencia bibliográfica. |
| GeoTIFF | Formato TIFF con información geoespacial. |
| Gini | Medida de impureza de nodo de clasificación: 1−suma de proporciones cuadradas. |
| Gradiente | Derivada que describe dirección de cambio de una función objetivo. |
| Grupo espacial | Unidad de agrupación de observaciones para controlar dependencia de particiones. |

### H

| Término | Definición |
|---|---|
| Haversine | Fórmula de distancia de gran círculo a partir de coordenadas angulares. |
| Hessiano | Matriz de segundas derivadas; en XGBoost, curvatura de pérdida por predicción. |
| HGB | HistGradientBoosting: boosting de árboles con búsqueda de cortes mediante histogramas. |
| Hiperparámetro | Configuración elegida externamente al ajuste de parámetros del estimador. |
| Holdout | Conjunto reservado; solo es independiente si se acredita ausencia de exposición y custodia. |
| Huber | Pérdida cuadrática para errores pequeños y lineal para grandes. |

### I

| Término | Definición |
|---|---|
| ICP-MS | Espectrometría de masas con plasma acoplado inductivamente. |
| Identidad de muestra | Identificador que vincula observación a procedencia y unidad física. |
| Imputación | Sustitución de valores faltantes con una regla; no genera mediciones reales. |
| Independencia | Ausencia de dependencias/exposiciones relevantes conforme a pregunta y evidencia. |
| Inferencia | Aplicación del modelo congelado a entradas compatibles. |
| Información mutua | Medida de dependencia estadística entre variables. |
| Intervalo empírico | Banda construida a partir de errores observados; no garantía externa de cobertura. |
| IQR | Rango intercuartílico: Q75−Q25. |

### K

| Término | Definición |
|---|---|
| KBest | Selección de un número fijo de variables según una función de puntuación. |
| Kernel | Función de similitud que permite representar relaciones no lineales en métodos de soporte. |
| KNN | K-nearest neighbors; selección de vecinos por una distancia definida. |

### L

| Término | Definición |
|---|---|
| Li | Símbolo químico del litio. |
| Lift AP | Diferencia AP−prevalencia en los objetivos M2; no razón relativa. |
| Litología | Descripción/clasificación del tipo de roca. |
| LOD | Límite de detección de un método analítico. |

### M

| Término | Definición |
|---|---|
| MAE | Media de errores absolutos; en M1, ppm. |
| Manifest | Registro estructurado de identidades, contenido y referencias. |
| Matriz de confusión | Conteo de verdaderos/falsos positivos y negativos. |
| MCAR / MAR / MNAR | Hipótesis de mecanismo de falta: completamente aleatoria, condicional a observadas o no aleatoria. |
| Mediana | Cuantil 0,5; centro robusto de distribución. |
| Mg_Number | Proxy MgO/(MgO+Fe2O3) del proyecto; no Mg# molar. |
| MNDWI | Modified Normalized Difference Water Index, contraste GREEN/SWIR. |
| MSI | Multispectral Instrument de Sentinel-2. |

### N

| Término | Definición |
|---|---|
| NBR | Normalized Burn Ratio, contraste NIR/SWIR22; aquí descriptor superficial. |
| NDMI | Normalized Difference Moisture Index, contraste NIR/SWIR16. |
| NDRE | Índice de diferencia normalizada con bandas red-edge. |
| NDVI | Normalized Difference Vegetation Index, contraste NIR/rojo. |
| NIR | Near infrared; infrarrojo cercano. |
| Nodata | Píxel sin información utilizable, no reflectancia medida cero. |

### O

| Término | Definición |
|---|---|
| OOD | Out-of-domain; entrada fuera del perfil de aplicabilidad bajo una política. |
| OOF | Out-of-fold; predicción de una observación que no estuvo en el ajuste correspondiente. |
| Optuna | Framework de búsqueda de hiperparámetros y gestión de estudios/trials. |
| Óxido mayor | Componente químico expresado convencionalmente como óxido en porcentaje de masa. |

### P

| Término | Definición |
|---|---|
| Parche | Ventana multibanda asociada a una posición. |
| PCA | Principal Component Analysis; proyección sobre direcciones de mayor varianza. |
| Pearson | Coeficiente de asociación lineal. |
| Percentil | Cuantil expresado en escala 0–100. |
| Pérdida | Función que cuantifica discrepancia utilizada durante ajuste. |
| Perfil marginal | Límites por característica individual de la población de ajuste. |
| ppm | Partes por millón; en sólidos por masa, mg/kg o µg/g. |
| Precision | Proporción de predicciones positivas que son verdaderos positivos. |
| Preflight | Verificación previa de condiciones e identidades de una operación. |
| Prevalencia | Proporción de clase positiva en la población evaluada. |
| Prospectividad | Prioridad relativa según evidencia; no probabilidad certificada de depósito. |
| Proxy | Variable indirecta o aproximación a un concepto, sin equivalencia física garantizada. |
| Pruning | Poda de un trial antes de completar su presupuesto por evidencia intermedia. |

### Q

| Término | Definición |
|---|---|
| QA95 | Política que exige al menos 95% de cobertura conjunta bajo el contrato indicado. |

### R

| Término | Definición |
|---|---|
| R² | Coeficiente de determinación relativo a variación de la población evaluada. |
| Random Forest | Ensamble de árboles aleatorizados con agregación de predicciones. |
| Ranking | Orden de casos o candidatos según una cantidad y reglas explícitas. |
| RBF | Radial Basis Function; kernel exponencial de distancia cuadrática. |
| Recall | Sensibilidad: proporción de positivos correctamente identificados. |
| Red-edge | Transición espectral entre rojo e infrarrojo cercano. |
| Reflectancia | Relación radiométrica de radiación reflejada respecto de incidente. |
| Regresión | Aprendizaje supervisado de una salida continua. |
| Regularización | Restricciones/penalizaciones que controlan complejidad del modelo. |
| Remuestreo | Modificación de composición de ajuste mediante selección/repetición. |
| Representatividad | Correspondencia de soporte y distribución de muestra con población de interés. |
| Residuo | Diferencia entre observación y predicción según convención de signo. |
| Ridge | Regresión con penalización cuadrática L2. |
| RMSE | Raíz de la media de errores cuadráticos; en M1, ppm. |
| ROC | Receiver Operating Characteristic; curva sensibilidad frente a FPR. |
| Roca total | Composición de una muestra de roca global, distinta de una fase mineral separada. |

### S

| Término | Definición |
|---|---|
| Salmuera | Solución acuosa con concentración elevada de sales; distinta de roca total. |
| SCL | Scene Classification Layer; clasificación de píxeles de Sentinel-2 L2A. |
| Score | Puntuación numérica de clasificación/ranking; no necesariamente probabilidad calibrada. |
| Semilla | Valor que inicializa un generador seudoaleatorio; no garantiza reproducibilidad bit a bit. |
| Sensibilidad | Fracción de positivos correctamente clasificados; también estudio de respuesta a cambios de política según contexto. |
| SHA-256 | Función hash criptográfica para identificar contenido; no certifica verdad científica. |
| Sidecar | Archivo asociado que conserva metadata de un archivo principal. |
| Sigmoide | Función logística monotónica usada en calibración bajo contrato. |
| SMOTE | Interpolación sintética de características de clase minoritaria. |
| SMOTER | Familia de estrategias de aumento sintético para regresión. |
| Sobreajuste | Aprendizaje de particularidades de desarrollo que no se generalizan. |
| Spearman | Correlación de rangos; mide asociación monótona. |
| SSE | Suma de errores cuadrados. |
| SST | Suma de cuadrados total respecto a media de la población. |
| STAC | SpatioTemporal Asset Catalog; estándar de catálogo de activos geoespaciales. |
| Stacking | Metaestimador que combina predicciones de modelos base. |
| Subajuste | Capacidad insuficiente para representar estructura útil de los datos. |
| Subducción | Descenso de una placa litosférica bajo otra. |
| SVM / SVR | Máquinas de vectores de soporte para clasificación/regresión. |
| SWIR | Short-wave infrared; infrarrojo de onda corta. |

### T

| Término | Definición |
|---|---|
| TabNet | Arquitectura neuronal tabular con atención secuencial. |
| Target | Variable objetivo del aprendizaje supervisado. |
| TEST exterior | Partición reservada para evaluación de desarrollo de un fold. |
| Textura | Resumen de variación espacial local de intensidad; en M2, diferencias de vecinos. |
| TP / TN / FP / FN | Verdadero positivo/negativo y falso positivo/negativo. |
| TPE | Tree-structured Parzen Estimator; estrategia de optimización de hiperparámetros. |
| TRAIN | Conjunto autorizado para ajustar procedimientos en una partición. |
| Trial | Evaluación individual de una configuración de búsqueda. |
| Tweedie | Familia de modelos/pérdidas con relación varianza-media gobernada por potencia. |

### U

| Término | Definición |
|---|---|
| Umbral geoquímico | Corte de Li en ppm que define clase de M2. |
| Umbral operativo | Corte de score que define decisión binaria. |

### V

| Término | Definición |
|---|---|
| Validación anidada | Separación de ajuste interior y evaluación exterior mediante folds. |
| Varianza | Media de desviaciones cuadráticas respecto a media, con divisor según definición. |

### W

| Término | Definición |
|---|---|
| WGS84 | Sistema geodésico global usado para representar coordenadas bajo contrato. |

### X

| Término | Definición |
|---|---|
| XGBoost | Boosting de árboles regularizado con aproximaciones de gradiente/Hessiano. |

### Z

| Término | Definición |
|---|---|
| Z-score | Valor estandarizado por media y desviación de la referencia. |

## 2. Símbolos matemáticos

| Símbolo | Significado según contexto |
|---|---|
| $X,x_i$ | Matriz de predictores y vector de una observación. |
| $y_i,\hat y_i$ | Objetivo observado y estimación. |
| $s_i$ | Score de clasificación. |
| $n,p$ | Número de observaciones y predictores. |
| $g_i$ | Grupo/identidad de dependencia. |
| $\theta,\lambda$ | Parámetros e hiperparámetros según contexto. |
| $\mu,\sigma$ | Media y desviación estándar. |
| $Q_q$ | Cuantil de nivel q. |
| $q_{90}$ | Cuantil 0,90 de error absoluto OOF en la referencia de intervalo. |
| $e_i$ | Error de predicción bajo convención de signo explícita. |
| $\pi$ | Prevalencia de clase positiva. |
| $c$ | Umbral geoquímico de Li. |
| $\tau$ | Umbral operativo de score. |
| $w$ | Peso de mezcla o contribución de observación según contexto. |
| $\eta$ | Tasa de aprendizaje. |
| $\gamma$ | Parámetro RBF o penalización de división en XGBoost según contexto. |
| $\mathbb1(\cdot)$ | Indicador: uno si condición cierta, cero en otro caso. |
| $\arg\min,\arg\max$ | Argumento que minimiza/maximiza un criterio. |
| $\Delta$ | Diferencia de métrica entre brazos bajo dirección declarada. |

## 3. Distinciones esenciales

| No confundir | Diferencia |
|---|---|
| RMSE y porcentaje de error | RMSE M1 tiene unidad ppm. |
| Etiqueta M2 y score | La primera procede de Li medido; el segundo es salida predictiva. |
| Umbral geoquímico y operativo | Uno define verdad de clasificación; otro convierte score en decisión. |
| QA y aplicabilidad | Calidad de observación frente a soporte del modelo. |
| Folds exteriores y holdout independiente | Los primeros pueden reutilizarse en desarrollo; el segundo exige no exposición. |
| Candidato y release | Nominación técnica/científica frente a publicación autorizada. |
| OOF y resustitución | Predicción fuera del ajuste correspondiente frente a predicción en TRAIN. |
| Sitio y fila | Una localización puede tener varias mediciones. |
| Cota empírica y confianza certificada | La primera resume errores observados sin garantía externa. |
| Correlación y causalidad | Asociación estadística no demuestra mecanismo. |
| Score y reserva | No existe conversión válida directa entre ambas cantidades. |
