# Refinamiento y postentrenamiento

## 1. Qué significa refinar

En este proyecto fine-tuning designa el ajuste dirigido de una referencia entrenada, no exclusivamente la actualización de pesos de una red neuronal preentrenada. Puede incluir búsqueda local de hiperparámetros, tratamientos ponderados, pérdidas alternativas, regularización, calibración o combinación. La motivación procede de evidencia de desarrollo: residuos, cola, grupos débiles, calibración y estabilidad.

Una mejora respecto de una referencia solo es interpretable si se conserva el contrato de comparación. Se fijan casos, particiones, objetivo, representación y métrica. Cuando se cambia el dominio de población, se distingue una nueva pregunta de una mejora sobre la pregunta original.

```mermaid
flowchart TD
    A[Referencia y evidencia OOF] --> B[Diagnóstico]
    B --> C[Hipótesis acotada y presupuesto]
    C --> D[Verificar centros TRAIN por fold]
    D --> E[Optimización interior]
    E --> F[Evaluación exterior común]
    F --> G[Comparación y guardas]
    G --> H{Mejora admisible}
    H -->|Sí| I[Nominación y ajuste definitivo]
    H -->|No| J[Conservar referencia]
```

La selección repetida sobre folds exteriores conocidos es desarrollo adaptativo. No se presenta como confirmación independiente.

## 2. Refinamiento local

Un centro $\lambda_{k,0}$ de hiperparámetros debe proceder del ajuste permitido del fold exterior $k$. Se acotan intervalos de búsqueda:

$$
\mathcal S_{\rm lin}=[\lambda_0(1-r),\lambda_0(1+r)],\qquad
\mathcal S_{\rm log}=[\lambda_0/f,\lambda_0 f]
$$

El segundo requiere centro positivo; ambos se recortan al dominio válido y se ajustan a tipos enteros/categóricos. La referencia de cohorte completa se reserva para el ajuste definitivo. Recuperar centros del modelo final para optimizar cada fold introduciría información de su TEST exterior.

El presupuesto se fija antes de evaluar. Los estudios completos y checkpoints compatibles se reutilizan; no se reabren sin control para perseguir una mejora de TEST.

## 3. Pérdidas de regresión y transformación del objetivo

La función de pérdida de entrenamiento puede diferir de la métrica de selección. M1 evalúa las alternativas de regresión en ppm tras invertir la transformación, aunque el estimador haya minimizado otra pérdida.

### 3.1. Cuadrática y absoluta

$$
\ell_2(y,p)=(y-p)^2,\qquad \ell_1(y,p)=|y-p|
$$

La pérdida cuadrática penaliza grandes errores con crecimiento cuadrático. La absoluta es lineal y más robusta a cola. La pérdida Huber combina ambos comportamientos:

$$
\ell_\delta(e)=
\begin{cases}\frac12e^2&|e|\le\delta\\
\delta(|e|-\frac12\delta)&|e|>\delta\end{cases}
$$

$e=y-p$. Huber es un fundamento general; no se presume que todas las variantes históricas hayan usado esta implementación exacta. Las pérdidas admitidas dependen de HGB, XGBoost y CatBoost.

### 3.2. Transformaciones

| Transformación | Ajuste | Inversión |
|---|---|---|
| Identity | $z=y$ | $\hat y=\hat z$ |
| Log1p | $z=\log(1+y)$ | $\hat y=\exp(\hat z)-1$ |
| Raíz | $z=\sqrt y$ | Inversión según guarda de no negatividad. |

El objetivo log1p comprime concentraciones altas. Minimizar error cuadrático de logaritmo no equivale a minimizar RMSE en ppm. La inversión de una esperanza transformada puede tener sesgo por no linealidad (Jensen). No corregirlo usando TEST.

En los brazos de refinamiento se emplearon inversas no negativas conforme al contrato, sin truncar arbitrariamente valores superiores. La proyección física no debe ocultar el porcentaje de salidas modificadas.

### 3.3. Gamma y Tweedie

Una familia de pérdida de devianza Tweedie para $1<p<2$, omitiendo constante dependiente solo de $y$, puede expresarse:

$$
\ell_p(y,\mu)=\frac{\mu^{2-p}}{2-p}-\frac{y\mu^{1-p}}{1-p},\qquad \mu>0
$$

La media es positiva y la potencia controla relación varianza-media. Gamma corresponde a una familia de varianza proporcional a $\mu^2$ y requiere respuesta positiva para sus formas estándar. No sustituir ceros por epsilon sin contrato. Las restricciones de la biblioteca y del objetivo deben verificarse antes de ensayar.

Se estudió XGBoost Gamma y Tweedie con potencia 1,1–1,9, junto a identity, raíz y log1p. La selección comparó RMSE en ppm, no valores de devianza inconmensurables.

## 4. Ponderación de cola M1

Los pesos modifican el compromiso entre cuerpo y extremos. Para una banda alta $B$ puede definirse un peso relativo $r>1$ y normalizar a media uno:

$$
w_i=\frac{r^{\mathbb1(y_i\in B)}}{n^{-1}\sum_jr^{\mathbb1(y_j\in B)}}
$$

Se ensayaron pesos moderados >40 ppm con razones 1,5, 2 y 3 y una variante adaptativa basada en frecuencias TRAIN por bandas (≤10, 10–20, 20–40, 40–60, 60–80, 80–100, >100 ppm), exponentes 0,25/0,50/0,75 y razón máxima 4.

No se copian filas ni se altera TEST. Se compara error total, cola, cuerpo y sesgo. La mejora de una banda puede acompañarse de pérdida general.

## 5. Objetivo espacial de refinamiento M1

El estudio espacial conservado usa un objetivo adimensional para combinar errores. En cada validación interior se calcula mediana $m$ y cuantil $q_{0.9}$ de TRAIN. Para el conjunto validación $V$, el baseline es $m$:

$$
r_R=\frac{RMSE_V}{\max(1,RMSE_{V,baseline})},\quad
r_M=\frac{MAE_V}{\max(1,MAE_{V,baseline})}
$$

Para la cola $T=\{i\in V:y_i\ge q_{0.9,TRAIN}\}$:

$$
r_T=\frac{MAE_T}{\max(1,MAE_{T,baseline})}
$$

El piso es 1 ppm. El objetivo implementado es:

$$
J=\frac{0.65r_R+0.10r_M+0.25r_T}{0.65+0.10+0.25}
$$

Si no hay casos de cola, se omite ese componente y se renormalizan los pesos restantes. No se genera una cola ficticia. Este objetivo pertenece al refinamiento espacial histórico; la ruta académica vigente selecciona con su propio criterio de RMSE.

## 6. Calibración puntual y combinación

### 6.1. Calibración de regresión

Una corrección afín puede aprender $\tilde y=a+b\hat y$ sobre predicciones de desarrollo generadas fuera de muestra. La corrección busca reducir sesgo sistemático; si se ajusta sobre predicciones de resustitución puede sobrecompensar.

La calibración debe separarse del conjunto de evaluación de la propia corrección. El cross-fitting permite producir predicciones para aprender/calibrar sin que la fila haya participado en su ajuste de primer nivel. Reutilizar OOF de primer nivel para otro cross-fitting introduce dependencia entre niveles; la evidencia exterior permanece de desarrollo.

### 6.2. Stacking

Una combinación lineal general es:

$$
\tilde y_i=\beta_0+\sum_{j=1}^m\beta_j\hat y_{ij}
$$

Los coeficientes se aprenden sobre predicciones internas OOF, no sobre el TEST exterior. La regularización Ridge puede limitar $\sum_j\beta_j^2$. Stacking no garantiza mejora si los modelos cometen errores correlacionados.

Las auditorías de postentrenamiento M1 estudiaron corrección de residuos, calibración puntual y stacking. Se conservan como hipótesis contrastadas, no como capas obligatorias del candidato vigente. La regresión química directa regularizada se mantiene como estudio de extrapolación experimental.

## 7. Evidencia de refinamiento M1

| Campaña sobre 3.263 filas | RMSE medio | MAE medio | R² medio |
|---|---:|---:|---:|
| XGBoost ordinario | 7,207924 | 3,997195 | 0,617979 |
| Control refinado | 7,117481 | 3,965012 | 0,626795 |
| Ponderación moderada | 7,177039 | 4,002485 | 0,621318 |
| Ponderación adaptativa | 7,259386 | 4,036800 | 0,612633 |

El refinamiento inicial mejora académicamente respecto del ordinario, pero su RMSE espacial global sobre casos comunes fue 9,233449 frente a 9,096793 ordinario. La ponderación moderada reduce levemente error de cola (24,678850 frente a 24,784114) y empeora el cuerpo (5,281108 frente a 5,161425). Se conservó el control como preferencia académica frente a pesos. No se afirma mejora universal.

### 7.1. Restricción de dominio

El último ajuste definió dominio inclusivo 6–43 ppm, aproximado a la referencia académica histórica, no un límite exacto publicado. Se conservaron 3.028 de 3.263 observaciones y asignaciones exteriores retenidas. La comparación histórica sobre esos casos comunes es diagnóstica; el candidato se ajustó en ese dominio.

| Variante sobre 3.028 TEST comunes | RMSE medio | MAE medio | R² medio |
|---|---:|---:|---:|
| Control refinado histórico | 5,137018 | 3,310945 | 0,590430 |
| Identity RMSE histórica | 5,226931 | 3,337118 | 0,576277 |
| XGBoost academic_domain | 4,700720 | 3,126058 | 0,656599 |

La mejora de 8,49% de RMSE medio frente al control corresponde al dominio común. La reducción de población no acredita desempeño fuera de 6–43 ppm. La elección es un cambio explícito de pregunta, no tratamiento ordinario de outliers.

## 8. Refinamiento M2

### 8.1. Objetivo de estabilidad y discriminación

Sea $a_k$ AUC de validación interior, $t_k$ AUC TRAIN de resustitución, $p_k$ AP y $\pi_k$ prevalencia de validación. El objetivo implementado maximiza:

$$
U=\overline a+0.10\overline{(p-\pi)}
-0.15\overline{\max(0,t-a)}
-0.10\operatorname{sd}_{0}(a)
$$

La desviación utiliza ddof=0. El lift AP resta prevalencia. La penalización GAP solo aplica a brecha positiva. Esto no convierte el objetivo en medida física ni prueba reducción de sobreajuste independiente.

La búsqueda RF/ET utiliza 12 trials por estudio, profundidad 3–8, hojas mínimas 10–35, división 20–60 y 200–450 árboles en el contrato histórico. Las cuatro alternativas iniciales emparejan tratamiento y representación; no duplican class_weight. Se desactiva poda para evaluar los tres folds interiores.

### 8.2. Calibración sigmoidal

Una calibración monotónica transforma score $s$:

$$
g(s)=\frac{1}{1+\exp[-(as+b)]},\qquad a>0
$$

Se aprende con evidencia interior, se compara raw frente a sigmoid y se selecciona solo si mejora Brier por al menos 0,002 y conserva AUC/AP/BA dentro de tolerancias 0,01/0,02/0,01. La condición monotónica evita invertir el ranking en el calibrador final. Los modelos de cross-fitting distintos pueden alterar ranking agregado; por eso se verifican métricas.

La calibración no modifica la etiqueta geoquímica ni convierte score en probabilidad de depósito.

### 8.3. Resultados

| Variante | AUC media | AP media | GAP |
|---|---:|---:|---:|
| RF competencia | 0,623058 | 0,387962 | 0,3095 |
| ET competencia | 0,619980 | 0,396150 | ND |
| RF refinado | 0,610990 | 0,383823 | 0,2343 |
| ET refinado | 0,622999 | 0,394587 | 0,2200 |

La brecha RF disminuyó con pérdida de discriminación; ET refinado mejora marginalmente AUC frente a ET original y reduce AP. La decisión no elige por GAP solamente.

## 9. Fusión espectral-geográfica M2

### 9.1. Componente geográfico

El vecino TRAIN más cercano se determina mediante distancia haversine. Para empates de distancia con tolerancia, se promedian las etiquetas binarias de vecinos:

$$
s_g(x)=\frac1{|N(x)|}\sum_{j\in N(x)}y_j
$$

$N(x)$ contiene los vecinos a la menor distancia (con tolerancia de consulta). Este componente no usa Li estimado por M1. Si se evaluara sobre resustitución, cada punto podría ser su propio vecino; por ello no se informa GAP híbrido de resustitución como si fuera comparable.

### 9.2. Mezcla y selección

$$
s_w=(1-w)s_e+ws_g,\qquad w\in\{0,0.25,0.50,0.75\}
$$

Ambos scores deben ser finitos en [0,1]. La combinación es convexa. Para cada peso se calcula dentro del TRAIN exterior:

$$
U_w=\overline{AUC}+0.10\overline{(AP-\pi)}
-0.10\overline{Brier}-0.10\operatorname{sd}_{0}(AUC)
$$

En empate de utilidad se prefiere peso geográfico menor. La calibración monotónica opcional y el umbral se seleccionan con OOF interior. El nivel dos reutiliza OOF de nivel uno: no es un nuevo conjunto independiente.

El ajuste definitivo del candidato híbrido Extra Trees registrado conserva peso geográfico 0,25. Los pesos seleccionados por fold no tienen por qué coincidir con el final. Las coordenadas verificadas son obligatorias y la distancia al vecino se registra con advertencia cuando supera el P95 interior.

### 9.3. Resultado de evaluación final

El run training_20261201_222035_m0300_3a5b1f90 terminó completed con cero nuevos fits exteriores. La variante híbrida ET obtuvo AUC media 0,659163, AP 0,477898, Brier 0,182272 y BA operativa 0,638506. Fue candidate_for_review, no promotion_authorized.

La comparación pareada global con RF original registró delta AUC 0,048428 (IC bootstrap agrupado [-0,010153; 0,108413]) y delta AP 0,101039 ([0,004191; 0,206152]). La evidencia favorece determinados estimadores puntuales, pero los intervalos y reutilización de desarrollo impiden declarar confirmación independiente.

## 10. Fuentes y límites

La teoría de boosting y regularización se apoya en Friedman (2001), Chen y Guestrin (2016), Hastie et al. (2009); calibración en Platt (1999) y evaluación en Varma y Simon (2006), Roberts et al. (2017). Los objetivos exactos se cotejaron con objective.py de M1/M2 y fusion.py. Las cifras proceden de auditorías históricas M1 y del manifiesto/tablas de evaluación final M2 local. No se ejecutaron nuevos fits para este capítulo.
