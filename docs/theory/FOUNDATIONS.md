# Fundamentos matemáticos y estadísticos

## 1. Observaciones, población y pregunta

Una población es el conjunto de objetos sobre el cual se desea realizar una afirmación. Una muestra es un conjunto observado de esa población. En geoquímica no es razonable identificar ambas: las campañas de muestreo se concentran en regiones, publicaciones, materiales y preguntas geológicas particulares. La distribución empírica no representa necesariamente toda la corteza ni todos los ambientes del litio.

Una observación tabular se representa como $(x_i,y_i,g_i)$, donde $x_i\in\mathbb R^p$ denota la representación numérica después de preparar las variables, $y_i$ el objetivo y $g_i$ una identidad de dependencia (sitio, grupo, publicación u otra definida por protocolo). Antes de la codificación, $x_i$ puede incluir categorías. La existencia de dos filas no prueba dos sitios independientes.

$$
\mathcal D=\{(x_i,y_i,g_i)\}_{i=1}^{n}
$$

| Símbolo | Significado |
|---|---|
| $n$ | Número de observaciones. |
| $p$ | Número de características. |
| $X$ | Matriz de entradas de dimensión $n\times p$. |
| $y$ | Vector objetivo. |
| $g$ | Identidad de agrupación. |
| $\theta$ | Parámetros aprendidos. |
| $\lambda$ | Hiperparámetros o intensidad de regularización según contexto. |

La pregunta define qué constituye un resultado útil. M1 estima una propiedad química continua de una muestra; M2 ordena evidencia relativa de superficie asociada a una etiqueta geoquímica. No se intercambian las unidades ni se asume que ambos estiman la misma variable.

## 2. Estadística descriptiva

### 2.1. Posición

La media aritmética es el centro de masa de los valores:

$$
\bar{x}=\frac{1}{n}\sum_{i=1}^{n}x_i
$$

La mediana es el cuantil 0,5. Es menos sensible a extremos porque depende del orden y no de la magnitud de cada extremo. Para un objetivo con cola derecha, media mayor que mediana es un indicio frecuente, no una prueba suficiente, de asimetría.

| Ejemplo ilustrativo (ppm) | Media | Mediana |
|---|---:|---:|
| 10, 15, 20, 25, 30 | 20 | 20 |
| 10, 15, 20, 25, 130 | 40 | 20 |

La segunda población tiene el mismo centro robusto y mayor promedio. El comportamiento muestra por qué se estudian simultáneamente media, mediana y cola en M1. Una concentración elevada válida no debe eliminarse solo por cambiar la media.

### 2.2. Dispersión

La varianza poblacional empírica utiliza el divisor $n$; la estimación muestral clásica bajo hipótesis i.i.d. utiliza $n-1$.

$$
\sigma_n^2=\frac1n\sum_i(x_i-\bar x)^2,\qquad s^2=\frac1{n-1}\sum_i(x_i-\bar x)^2
$$

La desviación estándar es la raíz de la varianza y tiene la unidad original. La varianza de Li se expresa en ppm², su desviación en ppm. No comparar directamente desviaciones de variables con escalas y unidades distintas.

Los cuantiles delimitan una fracción ordenada. Sea $Q_q$ el cuantil de nivel $q$; el rango intercuartílico es:

$$
IQR=Q_{0.75}-Q_{0.25}
$$

El IQR describe la mitad central. Los percentiles 1 y 99 se utilizan para perfiles marginales de aplicabilidad; el percentil 90 de residuos absolutos describe una cola empírica de error. Ambos usan cuantiles, pero sobre objetos diferentes.

### 2.3. Frecuencia y distribución

La frecuencia relativa de un intervalo $B$ es $\hat p(B)=n^{-1}\sum_i\mathbb1(x_i\in B)$. Un histograma depende del ancho de los intervalos. Una escala logarítmica permite visualizar colas sin convertir valores extremos en errores. Si existen ceros, el logaritmo simple no está definido; log1p conserva cero.

Una distribución empírica acumulada es:

$$
\widehat F(t)=\frac1n\sum_i\mathbb1(x_i\le t)
$$

Permite comparar cobertura de concentración entre fuentes sin elegir bins. La comparación debe considerar tamaño, método analítico y unidad de observación. Un conjunto pequeño con gran rango no garantiza densidad suficiente en ese rango.

## 3. Relaciones entre variables

### 3.1. Covarianza y Pearson

$$
\operatorname{cov}(X,Y)=\frac1{n-1}\sum_i(x_i-\bar x)(y_i-\bar y)
$$

$$
r=\frac{\sum_i(x_i-\bar x)(y_i-\bar y)}
{\sqrt{\sum_i(x_i-\bar x)^2\sum_i(y_i-\bar y)^2}}
$$

Pearson mide asociación lineal. Si alguna variable es constante, el denominador es cero y el coeficiente no está definido. Un valor cero no excluye relaciones no lineales. Las correlaciones por pares pueden utilizar distintos números de observaciones si hay faltantes; se debe conservar el soporte de cada estimación.

### 3.2. Spearman

Spearman aplica Pearson a los rangos de las observaciones, usando rangos medios ante empates. Sin empates puede escribirse:

$$
\rho_s=1-\frac{6\sum_i d_i^2}{n(n^2-1)}
$$

$d_i$ es la diferencia entre rangos. Esta forma simplificada no se usa directamente con empates. Es útil para relaciones monótonas, redundancia espectral y comparación de rankings. Una correlación alta puede surgir de una variable derivada matemáticamente, de un gradiente geográfico común o de composición cerrada; no demuestra un proceso causal.

### 3.3. Composición

Los porcentajes de óxidos están condicionados por un total composicional. Aumentar la proporción de un componente puede reducir la proporción de otro aun sin cambiar su masa absoluta. Por ello una correlación negativa entre óxidos no es prueba independiente de antagonismo químico.

La transformación log-ratio es una familia de métodos para composiciones positivas (Aitchison, 1986). Se incluye como contexto científico; no debe atribuirse al pipeline ordinario sin evidencia. Los cocientes implementados son descriptores concretos, no una transformación composicional completa.

## 4. Probabilidad y dependencia

Una probabilidad condicional representa la frecuencia o incertidumbre de un evento dada información:

$$
P(Y=1\mid X=x)
$$

La regla de Bayes expresa $P(A\mid B)=P(B\mid A)P(A)/P(B)$ cuando $P(B)>0$. Un clasificador puede intentar aproximar una probabilidad, pero su salida no es automáticamente calibrada, ni una etiqueta de Li alto equivale a presencia de un depósito.

La prevalencia $\pi=P(Y=1)$ afecta la interpretación de precisión y AP. En una cohorte con prevalencia 0,25, un score constante no discrimina; su ROC-AUC suele ser 0,5 cuando ambas clases existen y su AP corresponde a la prevalencia. Cambiar la prevalencia altera AP sin cambiar necesariamente el orden relativo de un clasificador.

La independencia entre observaciones no se presume en datos espaciales. Rocas de una misma campaña pueden compartir contexto, análisis o parentesco geológico; dos ventanas pueden contener píxeles comunes. Un tamaño nominal de filas puede sobrestimar el soporte efectivo.

## 5. Aprendizaje supervisado

### 5.1. Regresión

Se aproxima una función que relaciona entradas con un objetivo continuo:

$$
y_i=f^\ast(x_i)+\varepsilon_i,\qquad \hat y_i=f_\theta(x_i)
$$

$f^\ast$ es una relación desconocida; $\varepsilon_i$ representa variación no explicada, errores de medición o factores omitidos. No se afirma que exista un mecanismo determinista recuperable con los predictores disponibles.

Con pérdida cuadrática, el estimador ideal minimizador del riesgo condicional es la esperanza $E[Y\mid X=x]$ cuando existe. Con pérdida absoluta, una mediana condicional es minimizadora. Esto explica por qué cambiar la pérdida puede modificar el tipo de predicción aunque el conjunto de entrenamiento permanezca igual.

### 5.2. Clasificación y ranking

Para M2 se define una etiqueta binaria a partir de una concentración observada y un umbral $c$:

$$
y_i^{(2)}=\mathbb1(Li_i\ge c)
$$

Un estimador produce $s_i=f_\phi(x_i)$ y la decisión operativa aplica $\hat c_i=\mathbb1(s_i\ge\tau)$. $c$ se expresa en ppm; $\tau$ es un umbral sobre score. Son cantidades distintas.

Una métrica de discriminación evalúa el orden entre clases. Una métrica al umbral evalúa decisiones concretas. La calibración estudia la relación entre scores y frecuencia observada. Mejorar una dimensión no garantiza mejorar las otras.

## 6. Funciones objetivo y regularización

El riesgo empírico de un modelo con pesos no negativos es:

$$
\widehat R(\theta)=\frac{\sum_i w_i\,\ell(y_i,f_\theta(x_i))}{\sum_i w_i}
$$

Los pesos definen contribución relativa, no nuevas observaciones. Cambiar pesos modifica el objetivo optimizado; por ello una ponderación de la cola puede aumentar el error del cuerpo central.

Una regularización añade un costo de complejidad:

$$
\theta^\ast=\arg\min_\theta\{\widehat R(\theta)+\lambda\Omega(\theta)\}
$$

Ejemplos son penalización L2, L1 y restricciones de profundidad/hojas en árboles. El significado exacto de $\lambda$ depende de la biblioteca. Los hiperparámetros se eligen mediante un procedimiento de desarrollo y no se estiman de TEST exterior.

## 7. Generalización, sesgo y varianza

Bajo pérdida cuadrática y condiciones usuales, el error esperado en un punto se descompone en ruido irreducible, sesgo cuadrático y varianza del estimador:

$$
E[(Y-\hat f(x))^2]=\sigma_\varepsilon^2(x)+
(E[\hat f(x)]-f^\ast(x))^2+\operatorname{Var}[\hat f(x)]
$$

La expectativa del estimador se toma sobre posibles conjuntos de entrenamiento. No es una fórmula para calcular directamente sesgo/varianza con una sola campaña.

| Fenómeno | Manifestación | Intervención posible |
|---|---|---|
| Subajuste | Error elevado en TRAIN y evaluación. | Revisar representación y capacidad. |
| Sobreajuste | Error bajo en TRAIN y peor fuera. | Regularizar, limitar búsqueda, mejorar soporte. |
| Desplazamiento | Nuevas entradas difieren de TRAIN. | Evaluar dominio y población objetivo. |
| Ruido de etiqueta | Objetivo inconsistente con la unidad observada. | Revisar medición, procedencia y asociación. |
| Dependencia espacial | Resultados optimistas con splits aleatorios. | Grupos, separación y validación espacial. |

Un árbol profundo puede memorizar señales locales; un modelo regularizado puede perder interacciones útiles. La brecha TRAIN/TEST es una evidencia de diagnóstico, no por sí sola una medición pura de sobreajuste, porque los conjuntos pueden tener distribuciones diferentes.

## 8. Incertidumbre y aplicabilidad

La incertidumbre aleatoria surge de la variación del fenómeno/medición. La incertidumbre epistémica describe conocimiento insuficiente del modelo, por ejemplo ausencia de soporte químico. No es posible identificar ambos componentes a partir de un único RMSE.

En M1 se registra un cuantil empírico de error absoluto OOF. Este resume los errores observados en desarrollo y puede formar una banda alrededor de la estimación. No es un intervalo de confianza de parámetros ni una garantía de cobertura individual fuera de la población.

En M2 la calibración puede acercar scores a frecuencias en desarrollo. No certifica probabilidad de un yacimiento ni validez sobre nuevos ambientes.

## 9. Ejemplo de decisión metodológica

Una fuente adicional aporta muchas muestras de 10–20 ppm, pero casi ninguna concentración alta. La media del error puede mejorar porque el dominio común queda mejor representado, mientras que la cola conserva escasez de soporte. El procedimiento apropiado compara densidad de población, errores por banda, grupos y procedencia antes de decidir la incorporación.

La pregunta no es simplemente si un modelo dispone de más filas, sino si dispone de observaciones informativas para la población sobre la cual se pretende inferir.

## 10. Referencias conceptuales

Aitchison (1986), Hastie, Tibshirani y Friedman (2009), Breiman (2001), Friedman (2001), Varma y Simon (2006) y Roberts et al. (2017) sustentan los fundamentos de composición, aprendizaje, ensambles y evaluación. Los ejemplos numéricos de este capítulo son didácticos y no resultados de una campaña.
