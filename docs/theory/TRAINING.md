# Entrenamiento y competencia de modelos

## 1. Objetivo

Entrenar consiste en estimar parámetros de una familia predictiva a partir de datos permitidos. La competencia evalúa varias familias bajo un protocolo común; no se limita a ejecutar cada estimador una vez. Se distinguen el aprendizaje del estimador, la búsqueda de hiperparámetros y la evaluación exterior.

Sea $\lambda$ un vector de hiperparámetros y $\theta_\lambda$ los parámetros aprendidos con ese contrato. Para cada fold exterior $k$:

$$
\lambda_k^\ast=\arg\min_\lambda \widehat R_{\rm inner,k}(\lambda)
$$

Posteriormente se ajusta $\theta_{\lambda_k^\ast}$ sobre TRAIN exterior y se evalúa el TEST reservado. En M2 se maximiza la utilidad definida por la métrica correspondiente. Los parámetros de un fit final de cohorte completa no sustituyen los centros de búsqueda de folds interiores.

## 2. Árboles de decisión

Un árbol divide el espacio de características mediante reglas como $x_j\le t$. Cada nodo selecciona una división que reduce impureza o pérdida.

En regresión, la pérdida cuadrática de un nodo $A$ puede expresarse:

$$
SSE(A)=\sum_{i\in A}(y_i-\bar y_A)^2
$$

La ganancia de dividir en $A_L,A_R$ es $SSE(A)-SSE(A_L)-SSE(A_R)$. En clasificación se puede utilizar Gini:

$$
G(A)=1-\sum_c p_c^2
$$

La impureza descendiente se pondera por tamaño o peso. Profundidad, mínimo de muestras por hoja y mínimo de división controlan resolución. Una hoja con pocas observaciones puede representar ruido local; una hoja demasiado grande pierde heterogeneidad.

Los árboles generan predicciones por regiones y no extrapolan naturalmente una tendencia lineal fuera del rango aprendido. Un ensamble reduce variación, pero no elimina el problema de soporte.

## 3. Random Forest

Breiman (2001) combina árboles aleatorizados. El bosque aprende sobre muestras bootstrap cuando la configuración lo utiliza y subespacios aleatorios de características por división. En regresión:

$$
\hat y(x)=\frac1B\sum_{b=1}^BT_b(x)
$$

En clasificación se agregan probabilidades de hojas o predicciones según implementación. El score puede interpretarse como frecuencia agregada del modelo, no como probabilidad calibrada automáticamente.

| Hiperparámetro | Efecto |
|---|---|
| n_estimators | Número de árboles; estabiliza promedio con costo creciente. |
| max_depth | Limita profundidad. |
| min_samples_leaf | Evita hojas con soporte demasiado pequeño. |
| min_samples_split | Controla división de nodos pequeños. |
| max_features | Aleatorización y correlación de árboles. |
| bootstrap / max_samples | Composición de muestra por árbol cuando procede. |

Random Forest es competitivo en tabular y no requiere escala homogénea de variables numéricas. Puede aprovechar correlaciones geográficas no causales; por eso M2 exige agrupación espacial.

## 4. Extra Trees

Geurts, Ernst y Wehenkel (2006) introducen aleatorización adicional de atributos y puntos de corte. En vez de buscar todos los cortes posibles, se muestrean candidatos y se selecciona entre ellos. La agregación de árboles puede reducir varianza y costo, aunque aumentar sesgo.

| Diferencia | RF | Extra Trees |
|---|---|---|
| Puntos de corte | Busca cortes según criterio entre atributos candidatos. | Aleatoriza candidatos de corte. |
| Bootstrap | Habitual, configurable. | No es requisito del método; configurable. |
| Efecto | Ensamble menos correlacionado que árboles idénticos. | Aleatorización adicional. |

M2 incluyó Extra Trees en la competencia y refinamiento. El candidato híbrido final utiliza Extra Trees como componente espectral; no se debe confundir con un ensamble de M1 y M2.

## 5. Gradient Boosting

Friedman (2001) plantea una expansión aditiva de funciones:

$$
F_m(x)=F_{m-1}(x)+\eta h_m(x)
$$

$h_m$ aproxima una dirección de descenso de la pérdida, $\eta$ es la tasa de aprendizaje y $m$ el paso. Para pérdida cuadrática, el gradiente negativo está relacionado con residuos $y_i-F_{m-1}(x_i)$.

```mermaid
flowchart LR
    A[Predicción inicial] --> B[Gradiente/residuo]
    B --> C[Árbol corrector]
    C --> D[Actualizar ensamble]
    D --> E[Siguiente iteración]
```

A diferencia de bagging, los árboles se construyen secuencialmente. Una tasa de aprendizaje pequeña puede requerir más iteraciones; profundidad y regularización limitan interacciones y complejidad.

### 5.1. HistGradientBoosting

Agrupa valores numéricos en histogramas para evaluar divisiones de forma eficiente. Mantiene una representación aditiva y admite pérdidas según la biblioteca. La binarización/histograma no es una discretización científica de las concentraciones objetivo.

| Parámetro | Papel |
|---|---|
| max_iter | Iteraciones de boosting. |
| learning_rate | Contribución de cada árbol. |
| max_leaf_nodes / max_depth | Capacidad del árbol. |
| min_samples_leaf | Soporte local. |
| l2_regularization | Penalización de complejidad. |

HGB fue una familia prioritaria en estudios de expansión M1 por resultados de desarrollo. La campaña ordinaria posterior favoreció XGBoost; la elección depende del protocolo y no de una superioridad universal.

### 5.2. XGBoost

Chen y Guestrin (2016) desarrollan boosting regularizado con aproximación de segundo orden y tratamiento eficiente de dispersión. En una iteración, para el árbol $f_t$:

$$
\mathcal L^{(t)}\approx
\sum_i[g_i f_t(x_i)+\tfrac12h_i f_t(x_i)^2]+\Omega(f_t)
$$

$g_i$ y $h_i$ son gradiente y Hessiano de la pérdida evaluados en la predicción previa. Una forma usual de regularización es:

$$
\Omega(f)=\gamma T+\tfrac12\lambda\sum_{j=1}^T w_j^2
$$

$T$ es número de hojas y $w_j$ peso de hoja. La implementación admite además L1 y otros controles.

| Parámetro | Significado |
|---|---|
| n_estimators, learning_rate | Número y contribución de árboles. |
| max_depth | Complejidad de interacciones. |
| min_child_weight | Suma mínima de peso/Hessiano en hijo. |
| gamma | Ganancia mínima para división. |
| subsample | Fracción de filas por iteración. |
| colsample_bytree | Fracción de columnas. |
| reg_alpha, reg_lambda | Regularización L1 y L2. |

El algoritmo permite tratar faltantes de acuerdo con ramas aprendidas. El ajuste final de M1 usa XGBoost academic_domain. Los objetivos Gamma, Tweedie, raíz y log1p se estudiaron en el refinamiento; no deben atribuirse automáticamente al candidato final.

### 5.3. CatBoost

Prokhorenkova et al. (2018) estudian reducción de sesgo de predicción derivado de ciertos tratamientos de categorías y boosting, mediante mecanismos ordenados. La idea es construir estadísticas de categoría usando observaciones anteriores de una permutación y no el objetivo de la observación actual.

Una forma conceptual suavizada es:

$$
TS_i(c)=\frac{\sum_{j<i,\ x_j=c} y_j+aP}{N_{j<i,c}+a}
$$

$P$ es un prior y $a$ su peso. La implementación real de CatBoost es más amplia. En el proyecto, la política de preprocesamiento puede codificar categorías antes del estimador; no se asegura que todas las campañas utilicen el procesamiento categórico nativo de CatBoost. Debe distinguirse capacidad de la biblioteca de configuración ejecutada.

Los parámetros depth, iterations, learning_rate, l2_leaf_reg y aleatorización delimitan capacidad. CatBoost participó en ambas competencias y fue referencia histórica M2.

## 6. SVM con kernel RBF

Cortes y Vapnik (1995) formulan clasificación mediante márgenes; Drucker et al. (1997) desarrollan regresión de soporte. En clasificación se busca una frontera con margen y penalización de errores:

$$
\min_{w,b,\xi}\tfrac12\|w\|^2+C\sum_i\xi_i,\quad
y_i(w^\top\phi(x_i)+b)\ge1-\xi_i
$$

Para SVR se utiliza una zona $\epsilon$-insensible alrededor de la predicción, penalizando desviaciones fuera de ella. El kernel RBF es:

$$
K(x_i,x_j)=\exp(-\gamma\|x_i-x_j\|^2)
$$

$\gamma$ controla escala de similitud; un valor alto localiza mucho el efecto de cada punto. $C$ regula penalización de errores. En regresión $\epsilon$ determina ancho de zona insensible. Estandarización y tratamiento de faltantes son relevantes porque la distancia depende de las unidades.

M1 utiliza SVM-RBF de regresión y M2 clasificación. Para ROC-AUC basta un score de decisión; cuando se requiere score probabilístico, se calibra internamente según contrato. No utilizar SVC(probability=True) como si su validación implícita respetara automáticamente grupos espaciales.

## 7. TabNet

Arık y Pfister (2021) proponen aprendizaje tabular mediante selección secuencial de características. Una máscara por etapa pondera variables y el transformador procesa esa representación; las etapas contribuyen a la salida.

$$
z_t=M_t(x)\odot x,\qquad
\hat y=g\left(\sum_t d_t(z_t)\right)
$$

La expresión es esquemática, no una reconstrucción de cada capa. Las máscaras se aprenden y pueden servir como atribuciones del modelo, no causalidad. Los parámetros de dimensión, pasos, regularización de máscaras, batch y épocas controlan capacidad.

TabNet requiere tratamiento numérico y categorías compatibles; la imputación constante y variantes con máscara se estudiaron. Su presupuesto y dispositivo pueden diferir de los árboles. En la competencia M1 del 30/11 quedó detrás de las familias de boosting; no implica inferioridad en todos los datasets.

## 8. Comparación de familias y preprocesamiento

| Familia | M1 | M2 | Consideración |
|---|---|---|---|
| Random Forest | Sí | Sí | Robustez y regularización por hojas. |
| Extra Trees | No ordinario | Sí | Aleatorización adicional. |
| HistGradientBoosting | Sí | Sí | Boosting con histogramas. |
| XGBoost | Sí | Sí | Regularización, faltantes y pérdidas. |
| CatBoost | Sí | Sí | Boosting y opciones categóricas. |
| SVM-RBF | Sí | Sí | Escala, kernel y calibración. |
| TabNet | Sí | No ordinario | Aprendizaje profundo tabular. |

Los pipelines ajustan transformadores en TRAIN. Se preserva una población exterior común y cada familia recibe una representación compatible. Los presupuestos de búsqueda pueden diferir por costo; se documentan para no confundir evaluación con una comparación estricta de recursos iguales.

## 9. Baselines

Un control debe representar una estrategia simple evaluada bajo el mismo protocolo.

| Modelo | Control | Interpretación |
|---|---|---|
| M1 | Media TRAIN | Minimiza error cuadrático para predicción constante. |
| M1 | Mediana TRAIN | Minimiza error absoluto para predicción constante. |
| M2 | Prevalencia TRAIN | Score constante, no discriminante. |
| M2 | Vecino TRAIN geográfico | Control de información espacial, no espectral. |

La media de TEST no es baseline utilizable para inferencia. El control geográfico muestra cuánto rendimiento puede surgir de proximidad; no se admite una observación TEST como su propio vecino.

## 10. Optimización de hiperparámetros

Optuna organiza trials y estudios (Akiba et al., 2019). Cada trial prueba hiperparámetros, tratamiento y objetivo conforme al espacio registrado. TPE (Bergstra et al., 2011) separa configuraciones prometedoras de las restantes mediante densidades:

$$
l(x)=p(x\mid y<y^\ast),\qquad g(x)=p(x\mid y\ge y^\ast)
$$

Para minimización, favorece candidatos con cociente $l(x)/g(x)$ alto. La explicación representa el principio TPE, no todos los detalles del sampler. Los primeros trials y muestreo estocástico dependen de semilla, orden y estado.

### 10.1. Poda y presupuesto

La poda puede terminar trials poco prometedores tras pasos intermedios. El calentamiento y número inicial de trials limitan decisiones prematuras. Una poda no equivale a un fit completo; se registra su estado. Los refinamientos M2 y ciertos estudios M1 desactivan poda para evaluar todos los folds requeridos.

La persistencia de estudios permite reanudación compatible. Una semilla no garantiza secuencia idéntica tras interrupción, paralelismo o versiones distintas. No tratar un trial recuperado de otro fold como válido.

### 10.2. Espacios lineales y logarítmicos

Una búsqueda local alrededor de $x_0>0$ puede utilizar $[x_0/f,x_0f]$ para escala logarítmica o $[x_0(1-r),x_0(1+r)]$ para escala lineal, recortados al espacio válido. El valor central se recupera de TRAIN del fold, no del fit de toda la cohorte. Para valores cero y categorías se requieren reglas específicas.

## 11. Competencia y ajuste final

```mermaid
flowchart TD
    A[Población y protocolo] --> B[Baselines]
    A --> C[Folds exteriores]
    C --> D[Tratamiento y búsqueda interior]
    D --> E[Ajuste TRAIN exterior]
    E --> F[Predicciones TEST exterior]
    B --> G[Ranking y guardas]
    F --> G
    G --> H[Elección de familia]
    H --> I[Búsqueda final y fit definitivo]
    I --> J[Candidato persistido]
```

M1 ordena por RMSE medio exterior y criterios secundarios declarados. M2 utiliza AUC media exterior, AP y Balanced Accuracy, además de guardas de desarrollo. Los candidatos incompletos no deben presentarse como competencia íntegra. El ranking no activa el artefacto.

La búsqueda final usa la población permitida completa una vez elegida la familia. Ese fit ya no dispone de un TEST independiente dentro de sus propios datos; sus métricas de resustitución no reemplazan OOF.

## 12. Interpretación de importancia y diagnóstico

Importancia por impureza puede favorecer variables con más cortes. La permutación evalúa la degradación al alterar una característica sobre una población definida; correlaciones pueden distribuir la importancia entre variables. Las máscaras TabNet también describen comportamiento del estimador. Ninguna de estas medidas demuestra causalidad geológica.

## 13. Fuentes

Breiman (2001); Geurts et al. (2006); Friedman (2001); Chen y Guestrin (2016); Prokhorenkova et al. (2018); Cortes y Vapnik (1995); Drucker et al. (1997); Arık y Pfister (2021); Bergstra et al. (2011); Akiba et al. (2019); Varma y Simon (2006). Los parámetros anteriores explican familias y mecanismos; los valores efectivamente probados pertenecen a los manifiestos de competencia y refinamiento.
