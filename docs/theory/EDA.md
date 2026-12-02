# Análisis exploratorio de datos (EDA)

## 1. Finalidad y alcance

El EDA caracteriza la evidencia antes de establecer intervenciones. Permite reconocer falta de soporte, distribuciones asimétricas, inconsistencias, faltantes y dependencias. No demuestra por sí mismo capacidad predictiva ni autoriza eliminar extremos. Se separa el análisis descriptivo de la decisión de tratamiento y de la evaluación mediante estimadores.

La unidad de análisis se declara explícitamente: fila, observación, sitio, publicación, grupo, escena o parche. La diferencia es crucial cuando múltiples observaciones comparten una imagen o una coordenada.

## 2. Procedimiento general

```mermaid
flowchart TD
    A[Original identificado] --> B[Inventario y esquema]
    B --> C[Distribución del objetivo]
    B --> D[Calidad y faltantes]
    B --> E[Identidad y espacio]
    B --> F[Predictores y redundancia]
    C --> G[Diagnóstico]
    D --> G
    E --> G
    F --> G
    G --> H[Hipótesis de tratamiento]
```

La descripción puede examinar toda una población de desarrollo, pero no convierte el TEST exterior ya observado en evidencia ciega. Las decisiones aprendidas se estiman dentro de TRAIN; una hipótesis motivada por OOF de desarrollo exige reconocer esa exposición.

## 3. Análisis de distribución

### 3.1. Posición, dispersión y cola

Se resumen media, mediana, desviación, mínimo, máximo, cuantiles y soporte. Para un conjunto $y$, se calcula:

$$
IQR=Q_{0.75}(y)-Q_{0.25}(y)
$$

Los límites de Tukey $Q_{0.25}-1.5IQR$ y $Q_{0.75}+1.5IQR$ son indicadores exploratorios. No son filtros geoquímicos obligatorios.

La asimetría de tercer momento puede describirse mediante $g_1=m_3/m_2^{3/2}$, con $m_k=n^{-1}\sum_i(y_i-\bar y)^k$. Es sensible a extremos y no está definida con varianza cero. Es contexto estadístico; no se presume que cada informe exporte esta métrica.

### 3.2. Histogramas y estratos

El histograma agrupa valores en intervalos. Usar intervalos demasiado amplios oculta la cola; demasiado estrechos producen recuentos escasos. Para M1 conviene mostrar bandas de ppm y comparar recuentos con contribución de error en análisis posterior. En M2 se examinan también clases derivadas y soporte de positivos/negativos.

| Diagnóstico | Qué responde |
|---|---|
| Distribución global | ¿Qué rango y densidad se observan? |
| Por fuente | ¿La composición de fuentes cambia el objetivo? |
| Por grupo | ¿Se concentran observaciones o valores altos espacialmente? |
| Por material | ¿La cola corresponde a otra unidad geológica? |
| Por fold | ¿La evaluación contiene soporte desigual? |

El recorte de objetivo fija una población diferente. No presentar el rendimiento sobre el cuerpo central como rendimiento de toda la distribución.

## 4. Faltantes y censura

Para característica $j$, el indicador $m_{ij}=1$ cuando falta valor y $0$ cuando está presente. La tasa de ausencia es:

$$
r_j=\frac{\sum_i m_{ij}}{n}
$$

También interesa la cobertura de cada fila $1-p^{-1}\sum_jm_{ij}$ y los patrones conjuntos. Si una fuente utiliza un esquema distinto, su patrón de ausencia puede identificar la fuente y no un proceso físico.

| Mecanismo conceptual | Ejemplo | Riesgo |
|---|---|---|
| MCAR | Pérdida independiente de los valores. | Menor precisión. |
| MAR | Ausencia explicable por variables observadas. | Imputación condicionada potencialmente útil. |
| MNAR | Li bajo el límite de detección. | Sesgo si se trata como ausencia aleatoria. |

Estos mecanismos son hipótesis, no etiquetas demostradas por una matriz de faltantes. El EDA separa tokens censurados, ceros, malformaciones y celdas ausentes. La censura requiere conocer el límite reportado y su significado analítico.

## 5. Calidad e identidad

### 5.1. Control geoquímico

Se revisan totales analíticos, valores negativos, concentración, unidades, coherencia de hierro y material. El criterio 94–102 para sumas reconocidas es una política de preparación, no una ley universal.

La consistencia se evalúa por fuente y método. Un valor extremo puede ser una medición genuina en un ambiente diferente; un valor ordinario puede ser inválido por error de unidad.

### 5.2. Duplicación y conflictos

| Evidencia | Interpretación |
|---|---|
| ID exacto y procedencia igual | Posible misma observación. |
| Química y objetivo idénticos | Posible duplicado analítico; revisar identidad. |
| Coordenadas iguales | Sitio potencialmente compartido; no eliminación automática. |
| Predictores iguales, objetivos distintos | Conflicto o réplica; investigar. |
| Misma firma espectral, Li distintos | Ruido/heterogeneidad de etiqueta o varias muestras por parche. |
| Publicación común | Exposición relacionada, no identidad física suficiente. |

Las firmas espectrales pueden ser iguales por reutilización de imagen o cuantización. Una agrupación de firmas no certifica número de sitios independientes. Conservar ambas identidades y documentar el criterio de reconciliación.

## 6. Análisis multivariante

### 6.1. Correlación

Pearson examina asociación lineal; Spearman, asociación de rangos. Se conserva soporte de pares y se evita interpretar correlación como causalidad. La dependencia entre variables derivadas puede ser exacta por construcción.

Para M2, la auditoría histórica identificó 267 pares altamente correlacionados y seis alias exactos (NBR y nir_swir22_nd en sus seis estadísticas). El primer conteo depende del umbral y la población; el segundo se demuestra por la fórmula del extractor.

### 6.2. Separación de clases

Un diagnóstico de separación univariante puede comparar distribuciones de una característica entre clases. Su cálculo supervisado debe limitarse a TRAIN cuando se use para seleccionar variables.

La diferencia estandarizada de medias, por ejemplo, es $(\bar x_1-\bar x_0)/s_p$, con $s_p$ una dispersión combinada. No certifica utilidad multivariante ni causalidad. El EDA M2 registra separación por outer TRAIN; no selecciona por TEST.

### 6.3. Cobertura multivariante

Dos filas pueden estar dentro de todos los rangos marginales y aun formar una combinación química inédita. El diagnóstico de soporte debe considerar conjuntamente variables, grupos y fuentes. Distancias en espacios transformados requieren escalas coherentes y ajuste TRAIN. No sustituir automáticamente distancia química por geográfica.

## 7. Análisis espacial

Se contabilizan observaciones, sitios y grupos, y se revisan distancias al soporte. Las celdas angulares son una aproximación operativa; un buffer métrico examina sensibilidad frente a proximidad.

Para un punto $i$, la distancia al conjunto de referencia TRAIN es $d_i=\min_{j\in TRAIN}d(i,j)$. En validación se examina la distribución de $d_i$, no solo la media. Una distancia corta puede revelar proximidad de desarrollo, no duplicación exacta. Una distancia larga puede indicar extrapolación.

Las particiones espaciales deben impedir grupos compartidos. Aun así, sitios vecinos pueden quedar en celdas distintas. Los diagnósticos de buffer no modifican automáticamente TEST.

## 8. EDA M1

### 8.1. Etapas y preguntas

| Etapa descriptiva | Pregunta |
|---|---|
| Lectura | ¿Qué columnas, unidades y observaciones existen? |
| Censura/faltantes | ¿Cuánto soporte se pierde y por qué? |
| Coordenadas | ¿Hay aliases, CRS desconocido o conflictos? |
| Objetivo | ¿Qué concentraciones son válidas y qué cola existe? |
| Calidad | ¿Qué observaciones no cumplen la política? |
| Categorías | ¿Qué dominios, litologías y valores desconocidos aparecen? |
| Derivados | ¿Qué relaciones químicas pueden calcularse? |
| Validación | ¿Qué grupos y características sostienen una comparación? |

La auditoría conserva el original y las pérdidas por etapa. El EDA reutiliza la preparación canónica para describir su efecto, no ajusta estimadores.

### 8.2. Cohorte del entrenamiento ordinario del 30/11

| Etapa | Filas |
|---|---:|
| Fuente común | 4.765 |
| Target válido | 3.692 |
| Dominio reducido | 3.506 |
| Calidad / población final | 3.263 |

Se obtuvieron 33 predictores y 242 grupos candidatos en el registro de esa campaña. El conteo de 118 columnas del frame de features no equivale a 118 predictores finales. Las cifras son históricas; no son requisitos rígidos de cada ejecución.

### 8.3. Diagnóstico de cola

En el estudio B11, dos grupos de 25 y 48 filas concentraron 94,89% de SSE; 89 filas con Li≥100 concentraron 92,50%. La cohorte y protocolo B11 son diferentes del entrenamiento reducido posterior.

En la cohorte ordinaria, 135 observaciones >40 ppm (4,14%) concentraron aproximadamente 51,37% de SSE del XGBoost ordinario. Esta concentración de error justifica examinar soporte y pérdida, no eliminar las 135 filas por su residuo.

Para un estrato $B$:

$$
\operatorname{contrib}_{SSE}(B)=
\frac{\sum_{i\in B}(y_i-\hat y_i)^2}{\sum_i(y_i-\hat y_i)^2}
$$

La fórmula requiere predicciones OOF alineadas; pertenece al diagnóstico posterior, no al EDA de cero fits. Un estrato de pequeña frecuencia y alta contribución puede dominar RMSE.

### 8.4. Fuentes y disposición

Andean Arc, Granite/Rhyolite, Chen, Meixner, Puna y Macusani se examinaron por cobertura, química, grupos, procedencia y concentración. La expansión útil no fue proporcional al tamaño descargado. El diagnóstico diferenció incompatibilidad, exposición, falta de soporte y datos potencialmente aprovechables en experimentos.

El cierre de adquisición no autorizó nuevas fuentes productivas por el solo hecho de estar perfiladas.

## 9. EDA M2

### 9.1. Calidad de parche

Sea $V_b(u,v)$ el indicador de píxel finito en banda $b$. La cobertura conjunta es:

$$
q=\frac{1}{HW}\sum_{u,v}\prod_{b=1}^B V_b(u,v)
$$

El indicador QA95 requiere cobertura ≥0,95 según política de entrenamiento. Una banda con escasa cobertura reduce la intersección aun si las demás son completas. SCL aporta diagnóstico adicional de nubes/sombras; la cobertura finita no demuestra por sí sola ausencia de nube.

### 9.2. Evidencia histórica

En la cohorte de 706 observaciones y 66 grupos se registraron 516 firmas espectrales distintas y 690 filas QA95. La segunda revisión del cierre identificó 25 sitios conflictivos (77 observaciones) y 16 filas QA deficientes correspondientes a diez imágenes. El conteo anterior de 75 agrupaciones conflictivas corresponde a otra etapa de auditoría, no a la misma definición de sitio.

Se revisaron redundancias, distribución de Li por grupo/fuente/región/escena, sensibilidad de cortes, clases por fold, soporte y distancias nominales. El valor histórico 21,6 ppm se utilizó como referencia descriptiva; no se sustituye automáticamente el umbral aprendido de cada fold.

### 9.3. Expansión y QA

La preparación dirigida conservó 759 filas, 755 elegibles TRAIN y 81 grupos en la competencia del 01/12. Se estudiaron 408 alternativas de tratamiento con contrato verificable. Las alternativas preparadas no son 408 nuevos datasets independientes ni 408 modelos ajustados.

Los pilotos de escena se registraron por identidad y cobertura. Recuperar una escena problemática en copia independiente conserva la localización, pero cambia los píxeles; una comparación debe declarar esa diferencia.

## 10. Productos e interpretación

| Evidencia | Propósito |
|---|---|
| Descriptivos | Posición, dispersión, rangos, soporte. |
| Faltantes | Patrón y densidad por variables/filas. |
| Matrices de correlación | Relaciones y redundancias. |
| Inventario de identidades | Réplicas, posibles duplicados y conflictos. |
| Grupos y distancias | Dependencia espacial y soporte. |
| Auditoría de fuentes | Admisibilidad y exposición. |
| QA de imágenes | Cobertura, escena y recuperación. |
| Manifest | Identidad y estado de la evidencia. |

Las tablas y gráficos se producen sin entrenar modelos. Las recomendaciones de tratamiento se validan posteriormente bajo protocolo. Una alerta EDA no equivale a un fallo científico confirmado, y un EDA completo no certifica una fuente.

## 11. Fundamento y evidencia

La metodología se apoya en análisis exploratorio de Tukey (1977), estadística aplicada y evaluación estructurada de Roberts et al. (2017). Los conteos proceden de las auditorías históricas M1_REFINAMIENTO_FINAL_EDA_DATOS_20261128, M1_SELECCION_REDUCCION_DATOS_20261129 y M2_EDA_INTEGRAL_20261201. Se conservan sus alcances y diferencias de población.
