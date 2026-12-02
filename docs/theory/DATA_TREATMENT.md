# Preparación y tratamiento de datos

## 1. Principio

El tratamiento modifica la representación o la contribución de observaciones a una hipótesis de aprendizaje. No es equivalente a EDA. Su objetivo es obtener datos científicamente interpretables y reducir problemas de ajuste sin contaminar evaluación.

Se distinguen transformaciones deterministas de fuente (unidades, aliases, censura según regla fija), definición de población (criterios explícitos) y operaciones aprendidas (imputación, escalado, selección, ponderación y remuestreo). Estas últimas se calculan únicamente en la partición permitida.

## 2. Armonización e identidad

La armonización identifica equivalencia de variables, no solo igualdad de encabezados. Unidades, material, método, convención de hierro, coordenadas y categorías deben corresponder a la pregunta. Los originales se preservan y las conversiones se registran.

La deduplicación utiliza claves de procedencia y evidencia analítica. No se deduce igualdad física por proximidad o coincidencia de nombre. Una réplica puede informar variabilidad; eliminarla o ponderarla requiere contrato.

```mermaid
flowchart TD
    A[Fuente original] --> B[Armonización determinista]
    B --> C[Revisión de objetivo y calidad]
    C --> D[Identidad y población admisible]
    D --> E[Particiones]
    E --> F[TRAIN]
    E --> G[TEST reservado]
    F --> H[Ajustar tratamiento]
    H --> I[Transformar TRAIN]
    H --> J[Aplicar transformación fija a TEST]
    G --> J
```

Un filtro de población previamente definido afecta el ámbito evaluado. Un filtro aprendido o un balance de ajuste no debe retirar TEST según errores o conveniencia del estimador.

## 3. Censura y calidad analítica

Una observación $x<L$ con límite $L$ no informa el valor exacto. La política estricta de M1 sustituye ciertos límites inferiores por $0.5L$ y superiores por el límite reportado, conservando evidencia cuando se registra. Tokens sin límite cuantificado quedan como faltantes.

| Token ilustrativo | Valor de tratamiento |
|---|---|
| <0.2 | 0.1 |
| >100 | 100 |
| ND / BDL | Ausente si no existe límite cuantificado |
| Límite negativo o malformado | Ausente |

La sustitución es una aproximación, no un estimador universalmente insesgado. La distribución real bajo el límite puede ser desigual. Métodos estadísticos de censura explícita son alternativas teóricas; no se atribuyen al pipeline actual.

El control de suma geoquímica utiliza alias reconocidos y límites 94–102 en la política M1. Los ceros medidos del objetivo se retienen según configuración. No confundir un cero con un dato faltante ni aplicar el rango académico 6–43 ppm fuera de su campaña.

## 4. Imputación y escalamiento

### 4.1. Mediana y constante

La imputación mediana aplica:

$$
x'_{ij}=\begin{cases}x_{ij}&x_{ij}\text{ observado}\\
\operatorname{mediana}(X_{TRAIN,j})&\text{ausente}\end{cases}
$$

Es robusta a extremos, pero concentra valores en el centro y puede borrar asociaciones. Si una variable está enteramente ausente en TRAIN, el contrato debe indicar su manejo; no inferir su mediana de TEST.

El valor constante cero utilizado por ciertas rutas de TabNet no representa necesariamente ausencia física de un elemento. Una máscara explícita de falta puede permitir distinguir ambos casos en variantes experimentales. XGBoost puede tratar faltantes mediante sus decisiones aprendidas de rama; el pipeline conserva el contrato de su estimador.

### 4.2. Vecinos próximos

Para una variable faltante, una imputación KNN utiliza valores de vecinos observables según distancia en características comunes. Una expresión de media ponderada es $\hat x_{ij}=\sum_{k\in N_i}w_kx_{kj}/\sum_kw_k$. Su implementación específica depende de la biblioteca y política. El escalamiento previo evita que una variable de gran unidad domine distancia.

La variante knn_v1 es un tratamiento estudiado, no una obligación de todos los estimadores. No incluir observaciones TEST entre vecinos de ajuste.

### 4.3. StandardScaler y RobustScaler

$$
z=\frac{x-\mu_{TRAIN}}{\sigma_{TRAIN}},\qquad
z_r=\frac{x-Q_{0.5,TRAIN}}{Q_{0.75,TRAIN}-Q_{0.25,TRAIN}}
$$

Los parámetros se congelan por fit. En caso de dispersión cero se utiliza la guarda del transformador. Los árboles no requieren escala común para dividir por orden, pero SVM es sensible a distancias. No normalizar cada parche M2 a media cero y desviación uno antes de extraer estadísticas: se perdería información de intensidad entre sitios.

### 4.4. Codificación categórica

One-hot representa una categoría mediante indicadores. Las categorías desconocidas se manejan por el contrato aprendido, no por sustitución arbitraria. El tratamiento stable_v1 registra codificación explícita y el legado conserva sus reglas históricas. La taxonomía de roca armoniza nombres de forma conservadora antes de codificar.

## 5. Selección de características

Una selección elimina redundancia o variables con poco soporte, no certifica importancia geológica. Un filtro Spearman examina $|\rho_s|$ dentro de TRAIN; ante alta correlación se requiere regla de conservación. Eliminar uno de dos descriptores matemáticamente idénticos es distinto de seleccionar por objetivo.

Información mutua, como fundamento general:

$$
I(X;Y)=\int p(x,y)\log\frac{p(x,y)}{p(x)p(y)}\,dx\,dy
$$

Estima dependencia no limitada a linealidad. Depende del estimador y soporte; KBest48 representa una alternativa estudiada en M2. No asumir que todo filtro KBest del proyecto usa una misma función sin consultar su contrato.

### 5.1. PCA

En PCA se centra la matriz, se calcula su covarianza y se seleccionan autovectores de mayor varianza. Para columnas previamente estandarizadas $Z$:

$$
S=\frac{Z^\top Z}{n-1},\qquad Z_k=ZV_k,\qquad
r_k=\frac{\sum_{j=1}^k\lambda_j}{\sum_j\lambda_j}
$$

$V_k$ contiene componentes seleccionadas. PCA48 y 80% de varianza estandarizada fueron una hipótesis y referencia descriptiva de cierre M2, no una política de inferencia universal. Varianza explicada de entradas no equivale a discriminación de la etiqueta.

## 6. Ponderación y balance

### 6.1. Objetivo ponderado

$$
L_w=\frac{\sum_iw_i\ell(y_i,\hat y_i)}{\sum_iw_i}
$$

Los pesos positivos pueden normalizarse a media uno. En regresión se estudiaron pesos por banda de concentración; en clasificación por clase, sitio, grupo y sitio+grupo. No ponderar TEST para aumentar una métrica ni aplicar doble compensación de clase de manera accidental.

Una ponderación inversa de frecuencia genérica es $w_i\propto n_{b(i)}^{-\alpha}$, donde $n_b$ es frecuencia TRAIN de la banda. El proyecto ensayó exponentes y límites de razón declarados; esta fórmula describe el principio, no reemplaza la implementación de cada variante.

Para un sitio con $m_s$ réplicas, $w_i=1/m_s$ asigna masa total uno al sitio antes de normalización. Combinar pesos de sitio y grupo altera la contribución relativa de grupos, por lo que se verifica en cada ajuste, incluidos clones de calibración.

### 6.2. Reducción y expansión

| Estrategia | Beneficio hipotético | Riesgo |
|---|---|---|
| Undersampling | Reducir dominancia de grupos/clases. | Pérdida de soporte químico y espacial. |
| Oversampling | Aumentar contribución minoritaria. | Repetición sin evidencia independiente. |
| Cap por grupo | Limitar concentración de filas. | Excluir diversidad real de grupos grandes. |
| Representante/mediana de sitio | Reducir réplicas. | Alterar etiqueta o mezclar observaciones. |
| Ponderación | Conservar filas con contribución distinta. | Cambiar riesgo objetivo y calibración. |

La agregación segura de M2 se evaluó sobre firmas espectrales idénticas en TRAIN. No implica que toda proximidad permita promediar Li. En el cierre se examinaron pérdida de sitios/grupos y cobertura; >10% de sitios o >5% de grupos fueron referencias preventivas, no leyes geológicas.

### 6.3. Aumento sintético

SMOTE (Chawla et al., 2002) interpola entre observaciones minoritarias:

$$
x_{new}=x_i+\alpha(x_j-x_i),\qquad 0\le\alpha\le1
$$

El nuevo descriptor no es una medición, imagen ni sitio. La variante M2 restringió padres a sitios distintos dentro de grupo, uso acotado y máximo 25% adicional; objetivo de razón minoría/mayoría 0,75. Si no hay padres compatibles, la hipótesis queda bloqueada.

SMOTER en regresión se estudió históricamente como sensibilidad, conservando linaje de valores sintéticos. Interpolar concentraciones y composición puede crear combinaciones químicas no observadas. No uniformizar ppm artificialmente como si fueran clases reales.

## 7. M1: tratamiento aplicado

### 7.1. Población

El flujo ordinario del 30/11 partió de 4.765 filas, obtuvo 3.692 con objetivo válido, 3.506 tras dominio reducido y 3.263 finales. El contrato final de la campaña conservó 33 predictores. Se compararon trim_only, balanced_2700 y balanced_2400; trim_only fue seleccionado.

La comparación previa de ampliación había observado una población espacial de 3.420 y otra académica de 3.263. Esas referencias responden a protocolos diferentes. La nueva selección de dominio 6–43 ppm pertenece al refinamiento posterior y no reemplaza los originales.

### 7.2. Resultados de intervenciones

| Hipótesis | Evidencia histórica |
|---|---|
| Control enriquecido HGB | RMSE medio 7,074911 ppm. |
| SMOTER | 7,230849 ppm; no mejora. |
| Incorporación C2 Chen compatible | 7,053262 ppm; cola 25,093647 frente a 24,888575. |
| Balance 2.700 / 2.400 | No elegido frente a trim_only en la competencia ordinaria. |

No se aceptó expansión productiva solo por mejora promedio marginal. La evaluación posterior estudió pesos de cola y funciones objetivo, separadas del EDA.

## 8. M2: tratamiento aplicado

### 8.1. Representación y calidad

Se preservó la referencia histórica de 706 observaciones. Se revisaron parches, fuente, grupos, conflictos y nuevas ubicaciones con QA. La preparación dirigida obtuvo 759 filas, 755 elegibles TRAIN; TEST se mantiene identificable. Los parches recuperados conservan procedencia y cambio de escena cuando existe.

La calidad conjunta QA95 se aplica a TRAIN según política. No eliminar TEST deficiente para favorecer la métrica. En inferencia una entrada insuficiente puede abstenerse; ese comportamiento debe contabilizarse por separado.

### 8.2. Alternativas

| Familia de tratamiento | Hipótesis registrada |
|---|---|
| Referencia | V4 multibanda y red-edge. |
| Ponderación | Clase, sitio, grupo, sitio+grupo. |
| Agregación y caps | Mediana, representante, límite por grupo. |
| Remuestreo | Submuestreo, sobremuestreo y SMOTE intragrupo. |
| Representación | 126, 170, 164; Spearman, KBest48 y PCA48. |
| Extremos NDRE | Cuantiles TRAIN 1–99% como sensibilidad. |

Se verificaron 408/408 contratos y 12/12 pruebas lineales exploratorias en el cierre identificado. La ponderación sitio+grupo obtuvo AUC 0,5889 y AP 0,3570 frente a referencia 0,5746 y 0,3402. No es una competencia externa. Se integraron referencia/sitio+grupo cruzadas con V4/V4 sin seis alias, sin remuestreo y preservando el contrato de entrada de 170 características.

## 9. Validación de tratamientos

Una comparación útil fija población exterior, asignaciones, verdad y presupuesto. Se construyen transformaciones de nuevo dentro de cada TRAIN interior. Las tablas de disposiciones conservan observaciones, pesos, padres, etiquetas y motivos de exclusión. No reutilizar un transformador ajustado con una población completa en validación exterior.

Un tratamiento estadísticamente viable no es necesariamente predictivamente útil. Debe distinguirse la comprobación de integridad, la exploración acotada y la competencia con evaluación exterior.

## 10. Fuentes y alcance

La teoría de remuestreo se apoya en Chawla et al. (2002), la selección y regularización en Hastie et al. (2009), y el aislamiento de evaluación en Varma y Simon (2006) y Roberts et al. (2017). Las decisiones aplicadas proceden de M1_PREPARACION_FINAL_20261128, M1_FUENTES_Y_CIERRE, M1_SELECCION_REDUCCION_DATOS_20261129 y M2_EDA_INTEGRAL_20261201. Las alternativas de estudio no deben presentarse como tratamientos productivos.
