# Validación científica y métricas

## 1. Pregunta de evaluación

Una evaluación estima desempeño sobre una población y un protocolo, no una propiedad absoluta del modelo. Es necesario distinguir elección de familia, estimación de riesgo de desarrollo, ajuste definitivo, prueba independiente y autorización de publicación.

La unidad de evaluación debe coincidir con la afirmación. Si se pretende generalizar a ubicaciones nuevas, separar aleatoriamente filas de un mismo sitio puede dar una respuesta excesivamente favorable. Roberts et al. (2017) desarrollan la necesidad de validación acorde con estructuras temporales, espaciales y jerárquicas.

## 2. Particiones

### 2.1. K-fold aleatorio

Se dividen índices en $K$ conjuntos disjuntos $V_k$, con unión igual a la población permitida. Para fold $k$, TRAIN es el complemento y TEST es $V_k$. Las observaciones de un mismo sitio pueden cruzar folds si no existe agrupación.

M1 conserva un protocolo académico aleatorio 5×5 para comparación descriptiva con una referencia de desarrollo. No se llama espacial a esa evaluación.

### 2.2. Grupos espaciales

Sea $g_i$ el grupo de la observación. En cada fold agrupado se exige:

$$
\{g_i:i\in TRAIN_k\}\cap\{g_i:i\in TEST_k\}=\varnothing
$$

Los grupos por celdas de 0,5° son una política operativa. No garantizan separación métrica mínima ni independencia de publicaciones. Los diagnósticos de distancia y buffers aportan información adicional. No reducir TEST a posteriori por observar dificultades.

M2 utiliza validación exterior espacial e interior agrupada, con referencia de asignaciones de 706 observaciones cuando corresponde. Se preservan grupos y folds heredados en la expansión. El dominio 6–43 ppm M1 no aplica a M2.

### 2.3. Validación anidada

```mermaid
flowchart TD
    A[Población] --> B[TRAIN exterior]
    A --> C[TEST exterior reservado]
    B --> D[TRAIN interior]
    B --> E[Validación interior]
    D --> F[Ajustar tratamiento y estimador]
    E --> G[Medir trial]
    F --> G
    G --> H[Elegir hiperparámetros]
    H --> I[Fit sobre TRAIN exterior]
    I --> J[Predicción exterior]
    C --> J
```

Varma y Simon (2006) muestran que utilizar la misma CV para selección y estimación de error puede introducir sesgo. La validación anidada separa búsqueda interior de evaluación exterior, pero consultar repetidamente sus resultados durante desarrollo convierte el exterior en información conocida. No equivale a prueba prospectiva.

| Campaña | Exterior | Interior |
|---|---|---|
| M1 académica | 5 folds aleatorios | 5 |
| M1 espacial | 5 agrupados según contrato | 5 en estudio espacial |
| M2 reciente | 5 grupos/folds exteriores | 3 agrupados |

Los números de folds son contratos de campañas, no parámetros universales. La disponibilidad de grupos y clases debe verificarse.

## 3. Fuga de información

| Riesgo | Ejemplo | Prevención |
|---|---|---|
| Objetivo en entrada | Li_icpms como predictor M1/M2. | Esquema y exclusión explícita. |
| Preprocesamiento global | Imputar usando media de toda la población. | Fit TRAIN dentro de cada fold. |
| Selección supervisada global | Elegir variables por error TEST. | Selección interior. |
| Etiqueta contaminada | Definir cuantil M2 usando TEST. | Umbral fijado o aprendido TRAIN. |
| Réplicas/sitios | Mismo parche en TRAIN y TEST. | Identidad y grupos. |
| Optimización adaptativa | Aumentar presupuesto tras observar TEST. | Presupuesto previo y declarar desarrollo. |
| Comparación de referencias | Aplicar modelo ya entrenado sobre datos de entrenamiento como si fueran holdout. | OOF o protocolo reconstruido explícito. |

La validación de software puede comprobar guardas, pero no demostrar que el inventario real de exposiciones sea completo.

## 4. Predicciones OOF

Una predicción OOF de observación $i$ es $\hat y_i=f_{-k(i)}(x_i)$, donde el fit correspondiente no incluyó a $i$ en TRAIN. Para protocolos agrupados tampoco incluye su grupo. Se conserva row_index, fold, caso, verdad, score/predicción y estados según contrato.

La cobertura OOF debe ser verificable: una observación por caso esperado, sin duplicados ambiguos ni omisiones ocultas. Las abstenciones deben registrarse; no evaluar solamente el subconjunto favorable sin informar cobertura.

Las métricas globales se calculan sobre todos los OOF alineados. La media de folds da igual peso a folds si así se define. No son intercambiables.

## 5. Regresión M1

Sea $e_i=\hat y_i-y_i$ y $n$ el número de casos evaluados.

### 5.1. MAE y RMSE

$$
MAE=\frac1n\sum_i|e_i|,\qquad
RMSE=\sqrt{\frac1n\sum_i e_i^2}
$$

Ambas se expresan en ppm. RMSE penaliza más los errores grandes y es al menos MAE sobre los mismos casos. Ninguna es un porcentaje. Un RMSE de 4,7 ppm no significa 4,7% de error.

Ejemplo ficticio: verdades 10,20,30 y predicciones 12,18,36. Residuos 2,-2,6. MAE=10/3=3,333 ppm; RMSE=$\sqrt{44/3}=3,830$ ppm.

### 5.2. Coeficiente de determinación

$$
SSE=\sum_i e_i^2,\qquad SST=\sum_i(y_i-\bar y)^2,\qquad
R^2=1-\frac{SSE}{SST}
$$

Es adimensional. Puede ser negativo si el error supera el de la media de la población de evaluación usada en el denominador. Con objetivo constante, SST=0 y se requieren reglas específicas de métrica. No convertir R² en porcentaje de aciertos.

En el ejemplo anterior SST=200, R²=0,78. La dispersión del objetivo influye: una población con cola amplia puede mostrar R² elevado y RMSE elevado simultáneamente.

### 5.3. Sesgo y dispersión de residuos

$$
Bias=\frac1n\sum_i e_i,\qquad
EV=1-\frac{\operatorname{Var}(y-\hat y)}{\operatorname{Var}(y)}
$$

El signo positivo de bias indica sobreestimación promedio. EV (varianza explicada) difiere de R² al no penalizar de igual forma un desplazamiento constante. Mediana de error absoluto y P90 describen centro robusto y cola.

| Métrica | Unidad | Preferencia |
|---|---|---|
| RMSE | ppm | Menor. |
| MAE | ppm | Menor. |
| R² | Adimensional | Mayor, bajo población comparable. |
| Mediana EA | ppm | Menor. |
| P90 EA | ppm | Menor. |
| Sesgo | ppm | Cercano a cero. |
| Varianza explicada | Adimensional | Mayor. |

### 5.4. Agregación de folds

Para fold $k$ con $n_k$ y RMSE $r_k$:

$$
RMSE_{\rm OOF}=
\sqrt{\frac{\sum_k n_k r_k^2}{\sum_k n_k}},\qquad
\overline{RMSE}=\frac1K\sum_k r_k
$$

La media de MAE por fold solo coincide con MAE global si los tamaños son iguales o se ponderan apropiadamente. R² global se obtiene con media y SST globales, no promediando R² de forma arbitraria.

### 5.5. Mejora relativa y error porcentual

Para una métrica de error positiva de referencia $E_0$:

$$
\operatorname{mejora}\%=100\frac{E_0-E_1}{E_0}
$$

Esto expresa reducción relativa de una métrica, no porcentaje de error de concentración. MAPE, como contexto, sería $100n^{-1}\sum |e_i/y_i|$ y falla para $y_i=0$ o es inestable cerca de cero. No se atribuye como objetivo principal de M1.

## 6. Clasificación M2

### 6.1. Etiqueta, score y umbral

El umbral geoquímico $c$ convierte Li a clase $y=\mathbb1(Li\ge c)$. El score $s$ se convierte en clase por $\tau$. El cuantil 0,75 de TRAIN es una política histórica/vigente de etiqueta, no un límite mineral económico. El corte fijo 21,6 ppm corresponde a una referencia histórica específica.

### 6.2. Matriz de confusión

| Verdad / predicción | Positivo | Negativo |
|---|---|---|
| Positivo | TP | FN |
| Negativo | FP | TN |

$$
Recall=\frac{TP}{TP+FN},\qquad Specificity=\frac{TN}{TN+FP}
$$

$$
Precision=\frac{TP}{TP+FP},\qquad
F_1=\frac{2Precision\cdot Recall}{Precision+Recall}
$$

$$
BA=\frac12(Recall+Specificity)
$$

Las divisiones con soporte cero requieren tratamiento explícito. Accuracy convencional puede estar dominada por clase mayoritaria. BA otorga igual importancia a sensibilidad y especificidad, aunque no representa utilidad geológica o costos de muestreo.

Ejemplo ficticio: TP=12, FN=8, FP=10, TN=70. Recall=0,60; especificidad=0,875; precisión=0,5455; BA=0,7375. La exactitud ordinaria es 0,82. Son cantidades distintas.

### 6.3. ROC-AUC

ROC representa TPR frente a FPR=$FP/(FP+TN)$ al recorrer umbrales. AUC puede interpretarse como probabilidad de que un positivo aleatorio tenga mayor score que un negativo aleatorio, otorgando 0,5 a empates:

$$
AUC=\frac{1}{n_+n_-}\sum_{i:y_i=1}\sum_{j:y_j=0}
[\mathbb1(s_i>s_j)+0.5\mathbb1(s_i=s_j)]
$$

Requiere ambas clases. No es probabilidad de yacimiento ni exactitud al corte 0,5.

### 6.4. Average Precision

La curva PR relaciona precisión y recall. La AP de la implementación habitual de scikit-learn suma precisión ponderada por incrementos de recall:

$$
AP=\sum_k(R_k-R_{k-1})P_k
$$

No es necesariamente el área trapezoidal bajo PR. AP depende de prevalencia, por lo que se informa $\pi=n_+/n$ y lift absoluto $AP-\pi$. Saito y Rehmsmeier (2015) justifican examinar PR en conjuntos desequilibrados.

### 6.5. Brier y calibración

$$
Brier=\frac1n\sum_i(s_i-y_i)^2
$$

Un score cercano a uno penaliza fuertemente una etiqueta negativa. Brier combina discriminación y calibración; su mejora no prueba por sí sola calibración perfecta. Un score constante igual a prevalencia minimiza la pérdida cuadrática entre constantes en esa población, pero el baseline utilizable se estima en TRAIN.

### 6.6. Brecha de generalización

Para M2 se usa $GAP=AUC_{TRAIN}-AUC_{valid}$ según contexto de fold. Una brecha alta puede reflejar sobreajuste, distribución distinta o ambos. El objetivo de refinamiento penaliza la parte positiva. No calcular GAP híbrido comparando cada observación TRAIN contra sí misma mediante vecino geográfico.

## 7. Comparaciones pareadas

Dos brazos se comparan sobre las mismas observaciones, objetivo, asignaciones y contrato de métrica. La diferencia se calcula con dirección declarada: para AUC, candidato menos referencia; para error, puede expresarse candidato menos referencia (negativo favorece) o reducción positiva.

Una comparación sobre casos comunes puede admitir tratamientos TRAIN distintos, siempre que se declare qué cambia. La comparación descriptiva de referencias académicas con 681 y 3.028 filas no tiene OOF comunes y no es una prueba pareada.

### 7.1. Bootstrap agrupado

Se remuestrean grupos con reemplazo, incorporando todas sus observaciones para ambos brazos y recalculando la diferencia. Para $B$ réplicas:

$$
\Delta_b=M(C_b)-M(R_b),\qquad
IC_{95}\approx[Q_{0.025}(\Delta),Q_{0.975}(\Delta)]
$$

Los grupos se remuestrean en común, preservando dependencia pareada. Las réplicas sin clases suficientes requieren manejo explícito. El intervalo es aproximado y depende de representatividad y número de grupos; no es garantía de independencia. Un intervalo que incluye cero no demuestra equivalencia.

### 7.2. Controles de desarrollo

La comparación final M2 usa 320 repeticiones bootstrap configuradas. En el híbrido ET frente a RF original, el delta AUC global 0,048428 tuvo intervalo [-0,010153; 0,108413], mientras AP global 0,101039 tuvo [0,004191; 0,206152]. Ambos proceden de desarrollo reutilizado; no declarar un nuevo experimento confirmatorio.

## 8. Priorización de tres zonas

La evaluación de ternas de M2 compara tres sitios distintos por caso generado, con criterio observado de mayor mediana de Li de sitio. El top-1 acierta si el máximo de score coincide con el máximo observado único según contrato. Se conservan empates/abstenciones. La referencia aleatoria ideal de tres opciones es 1/3; no equivale a baseline geográfico observado.

En la evaluación final se contabilizaron 1.248 ternas compartidas en cinco folds y 539 aciertos del híbrido ET (0,431891), frente a 532 RF original (0,426282). Son ternas derivadas de OOF históricos, no 1.248 experimentos geológicos independientes.

## 9. Evaluación prospectiva independiente

### 9.1. Registro previo

Se requiere una cohorte de sitios y fuentes no expuestos, inventario completo de desarrollo, revisión documental de identidad y coordenadas, modelos congelados y custodia de etiquetas. Se fijan métrica, endpoint, criterios y buffer antes de observar resultados.

El contrato histórico propone mínimos de 100 muestras, tres regiones y cinco grupos, M2 al menos 20 positivos y 20 negativos, bootstrap agrupado 500 iteraciones con seed 42. Son condiciones preventivas del protocolo histórico, no cálculo demostrado de potencia estadística.

### 9.2. Fases

```mermaid
flowchart LR
    A[Registro y revisión] --> B[Compromiso SHA-256 de etiquetas]
    A --> C[Modelos e inputs sellados]
    C --> D[Scoring sin etiquetas]
    D --> E[Predicciones selladas]
    B --> F[Revelación posterior]
    E --> G[Evaluación pareada]
    F --> G
    G --> H[Revisión independiente]
```

M2 exige endpoint común en ppm y representación compatible. Las entradas de score no contienen etiquetas. Se verifica el compromiso de archivo antes de interpretar verdad observada. No reoptimizar umbrales después de revelarla.

### 9.3. Límites

Los hashes detectan cambios de bytes, no prueban custodia o no exposición. La cohorte de demostración, 706 históricos, ampliaciones y fuentes consultadas son desarrollo. No se encontró evidencia de holdout externo independiente certificado en los registros examinados. Los candidatos finales mantienen release_gate_pass false.

## 10. Selección y certificación

| Nivel | Afirmación permitida |
|---|---|
| Métrica favorable | Mejor estimación puntual bajo su protocolo. |
| Comparación pareada | Diferencia entre brazos sobre casos comunes. |
| Candidato | Artefacto nominado con guardas de desarrollo. |
| Holdout prospectivo | Evidencia externa dentro de alcance y custodia. |
| Aprobación/publicación | Decisión separada, no inferida automáticamente. |

La suite de software comprueba contratos e integridad, no sustituye generalización científica. Los registros de M1 y M2 deben interpretarse bajo sus dominios y dependencias.

## 11. Fuentes

Varma y Simon (2006), Roberts et al. (2017), Saito y Rehmsmeier (2015), Brier (1950), Hastie et al. (2009) y la documentación de métricas scikit-learn. El protocolo prospectivo histórico y las tablas de evaluación local identifican los procedimientos y cifras propias; los ejemplos numéricos de fórmulas son didácticos.
