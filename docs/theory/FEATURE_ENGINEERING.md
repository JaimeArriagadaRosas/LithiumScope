# Ingeniería de características

## 1. Concepto y propósito

Una característica es una variable que representa parte de la información disponible para estimar un objetivo. La ingeniería de características convierte observaciones físicas y categorías en una representación utilizable por el estimador. No crea automáticamente información independiente: una razón calculada de dos óxidos expresa una relación que ya está contenida en ambos.

Se distinguen extracción determinista, transformaciones aprendidas y selección. La extracción puede aplicarse a cada observación con fórmulas fijas; el escalado, selección supervisada y parámetros que dependen de otras muestras se estiman en TRAIN.

## 2. Representación geoquímica M1

La representación candidata incluye diez óxidos mayores, doce elementos traza, coordenadas cuando corresponden, categorías geológicas, edad opcional y cuatro variables derivadas. En la campaña final se usaron 33 predictores; la lista persistida de FeatureSchema tiene precedencia sobre cualquier inventario general.

| Familia | Variables de referencia |
|---|---|
| Óxidos | SiO2, TiO2, Al2O3, Fe2O3, MnO, MgO, CaO, Na2O, K2O, P2O5. |
| Trazas | Th, U, Rb, Cs, Nb, Ta, Pb, Ba, Sr, Zr, V, Hf (nombres con sufijo _icpms). |
| Contexto | Longitude, Latitude; edad cuando el esquema la admite. |
| Categóricas | Geologycal_age, Sample_type, Rock_type, Arc, Domain. |
| Derivadas | Alkali_Sum, Mg_Number, A_CNK_proxy, K_Mg_ratio. |

No se incluye Li_icpms como predictor. Las columnas de identidad y control no se transforman en predictores por el solo hecho de estar disponibles.

### 2.1. Suma de álcalis

$$
A=Na_2O+K_2O
$$

Si ambos están expresados en % masa, $A$ conserva esa unidad. La suma representa contenido alcalino global y puede aportar un descriptor de diferenciación o clasificación. No es una concentración de litio. Si falta un operando, no se presupone cero.

### 2.2. Mg_Number

$$
M=\frac{MgO}{MgO+Fe_2O_3}
$$

Este cociente representa proporción relativa de los componentes de Mg y Fe de la tabla. No equivale al Mg# petrológico molar, que requiere Mg y Fe²⁺ en moles y convención de hierro. No interpreta directamente estado redox.

### 2.3. A_CNK_proxy

$$
A_CNK=\frac{Al_2O_3}{CaO+Na_2O+K_2O}
$$

Es una relación de las cantidades registradas, no la saturación molar de alúmina convencional. En petrología el índice molar convierte cada óxido a moles; el proxy conserva una relación más simple. No utilizar sus valores como clasificación peraluminosa certificada.

### 2.4. K_Mg_ratio

$$
K_Mg=\frac{K_2O}{MgO}
$$

El cociente puede describir contrastes entre contenido potásico y magnésico. Su interpretación depende de la mineralogía, alteración y procedencia. Valores elevados también pueden resultar de MgO muy bajo; por ello es necesaria una guarda de denominador.

### 2.5. Versiones y guardas

| Versión | Tratamiento |
|---|---|
| 1 histórica | División $a/(b+10^{-6})$ después de coerción numérica. |
| 2 estricta | Operandos finitos y no negativos; denominador estrictamente mayor que $10^{-6}$; de lo contrario faltante. |

La implementación vigente de add_geochemical_features en model_1/preparation/feature_engineering.py conserva ambas versiones. La versión estricta también invalida sumas no finitas. El esquema del artefacto elige el contrato; no se actualiza un modelo histórico cambiando su representación de inferencia.

### 2.6. Ejemplo didáctico

Para Na2O=3, K2O=4, MgO=2, Fe2O3=4, Al2O3=15 y CaO=3 (% masa):

| Característica | Resultado |
|---|---:|
| Alkali_Sum | 7 % |
| Mg_Number | 0,3333 |
| A_CNK_proxy | 1,5 |
| K_Mg_ratio | 2 |

Son valores ficticios y no prueban que la muestra sea apta para predicción ni que corresponda a una roca específica.

## 3. Representación espectral M2

La entrada canónica de candidatos nuevos es una ventana $X\in\mathbb R^{B\times H\times W}$ de 32×32 píxeles y 20 m de resolución. Cada valor representa una observación radiométrica de banda. La representación resume el parche en un vector tabular; los clasificadores ordinarios no son redes convolucionales que reciben la imagen completa.

| Bloque | Bandas | Descriptores |
|---|---|---:|
| Base | B04, B03, B02, B08, B11, B12 | 6×8=48 |
| Índices y ratios base | 13 mapas derivados | 13×6=78 |
| Red-edge físico | B05, B06, B07, B8A | 4×8=32 |
| Índices red-edge | 2 mapas | 2×6=12 |

La dimensión base es 126; la extensión red-edge agrega 44 y produce 170. Se preserva el orden exacto de la lista persistida.

## 4. Estadísticas de banda

Sea $V_b$ el conjunto de valores finitos de banda $b$ después de su tratamiento de imagen. Para $N_b=|V_b|>0$:

$$
\mu_b=\frac1{N_b}\sum_{v\in V_b}v,\qquad
\sigma_b=\sqrt{\frac1{N_b}\sum_{v\in V_b}(v-\mu_b)^2}
$$

El extractor usa desviación poblacional (ddof=0). También calcula cuantiles empíricos P10, P50, P90 e IQR=P75−P25.

| Sufijo | Significado | Utilidad |
|---|---|---|
| _mean | Media | Nivel radiométrico global. |
| _std | Desviación | Heterogeneidad de intensidad. |
| _p10 | Percentil 10 | Fracción baja de la distribución. |
| _p50 | Mediana | Centro robusto. |
| _p90 | Percentil 90 | Fracción alta. |
| _iqr | Rango intercuartílico | Dispersión robusta. |

El significado de la unidad depende de si se resumen DN o reflectancia. La media de un índice es adimensional; la de DN no debe etiquetarse como reflectancia física sin conversión.

### 4.1. Textura

Se forman diferencias absolutas entre píxeles vecinos horizontales y verticales:

$$
D_b=\{|X_b(u+1,v)-X_b(u,v)|,\ |X_b(u,v+1)-X_b(u,v)|\}
$$

Se reúnen ambas direcciones y se conservan valores finitos. texture_mean es la media de $D_b$ y texture_p90 su percentil 90. No son estadísticas GLCM ni textura direccional separada. Describen variabilidad local y pueden responder a límites de materiales, vegetación, sombra o artefactos.

El extractor base devuelve ceros para resúmenes sin valores finitos. Esto es un fallback técnico histórico, no evidencia de una superficie homogénea real. Las guardas de calidad anteriores y de inferencia limitan ese uso.

## 5. Mapas derivados

Definimos $\operatorname{ND}(a,b)=(a-b)/(a+b)$ y $\operatorname{R}(a,b)=a/b$. Se calculan por píxel y luego se resumen con las seis estadísticas, no a partir de cocientes de medias.

| Nombre | Fórmula |
|---|---|
| ndvi | ND(NIR, RED) |
| ndmi | ND(NIR, SWIR16) |
| nbr | ND(NIR, SWIR22) |
| nbr2 | ND(SWIR16, SWIR22) |
| mndwi | ND(GREEN, SWIR16) |
| bare_soil_index | ND(SWIR16+RED, NIR+BLUE) |
| dry_bare_soil_index | ND(SWIR16, GREEN)−NDVI |
| nir_swir22_nd | ND(NIR, SWIR22) |
| red_swir16_nd | ND(RED, SWIR16) |
| swir16_swir22_ratio | R(SWIR16, SWIR22) |
| nir_swir16_ratio | R(NIR, SWIR16) |
| red_blue_ratio | R(RED, BLUE) |
| green_red_ratio | R(GREEN, RED) |

El bloque base model_2/preparation/features/spectral.py divide solo cuando el valor absoluto del denominador supera 1e-6 y utiliza cero en las posiciones restantes. Esto no es equivalente al tratamiento red-edge de denominadores inválidos como NaN.

### 5.1. NDVI

$$
NDVI=\frac{NIR-RED}{NIR+RED}
$$

La vegetación fotosintéticamente activa suele absorber rojo y reflejar NIR. El índice describe contraste de vegetación, no Li. Una superficie árida con bajo NDVI no es automáticamente prospectiva.

### 5.2. NDMI y NBR

$$
NDMI=\frac{NIR-SWIR16}{NIR+SWIR16},\qquad
NBR=\frac{NIR-SWIR22}{NIR+SWIR22}
$$

NDMI representa contraste sensible a agua/vegetación; NBR se utiliza en aplicaciones de severidad de incendio, pero aquí su valor es un descriptor espectral. No se interpreta literalmente como incendio ni como contenido mineral directo. NBR2 compara dos SWIR y aporta otro contraste sensible a condiciones superficiales.

Gao (1996) formuló un índice NIR/SWIR para agua de vegetación con bandas de su contexto instrumental; la implementación Sentinel-2 es una adaptación, no identidad de respuesta espectral.

### 5.3. MNDWI

$$
MNDWI=\frac{GREEN-SWIR16}{GREEN+SWIR16}
$$

Xu (2006) propuso modificar un índice de agua para destacar cuerpos de agua frente a otros fondos. En el modelo es un descriptor de contexto superficial; no prueba presencia de salmuera con Li.

### 5.4. BSI y contrastes secos

$$
BSI=\frac{(SWIR16+RED)-(NIR+BLUE)}
{(SWIR16+RED)+(NIR+BLUE)}
$$

El BSI contrasta exposición de suelo/roca con señales de vegetación y azul. El dry_bare_soil_index implementado resta NDVI al contraste SWIR16/verde. Se documenta su expresión exacta, no se atribuye una equivalencia universal con índices homónimos de otros artículos.

### 5.5. Ratios y redundancia

Las relaciones visibles y SWIR pueden representar contrastes de color, humedad y materiales, pero son sensibles a denominadores pequeños y escala radiométrica. Los nombres nbr y nir_swir22_nd son alias matemáticos exactos. Sus seis estadísticas son redundantes por construcción. Eliminarlas deja 120 descriptores base más 44 red-edge, es decir 164.

Una alta correlación no exacta requiere análisis local. La alternativa de 164 se aplica dentro del tratamiento de entrenamiento, conservando la entrada de 170 cuando lo exige el bundle. No eliminar columnas de un artefacto persistido manualmente.

## 6. Red-edge

El bloque físico convierte DN mediante escala y offset por banda:

$$
\rho_b=a_bDN_b+b_b
$$

$a_b$ debe ser finito y positivo; $b_b$ finito. Se conserva nodata. Para cuatro bandas se construye una máscara conjunta y se utilizan únicamente píxeles válidos comunes. La cobertura se comprueba contra el cutoff requerido por el contrato.

| Prefijo | Banda |
|---|---|
| rededge1_refl | B05 |
| rededge2_refl | B06 |
| rededge3_refl | B07 |
| nir08_refl | B8A |

Cada banda genera seis estadísticas y dos texturas. Los índices adicionales son:

$$
NDRE_1=\frac{B8A-B05}{B8A+B05},\qquad
NDRE_2=\frac{B07-B06}{B07+B06}
$$

En estos índices se requiere que ambos operandos sean finitos y $|a+b|>10^{-6}$; se deja NaN de otro modo. Se resumen los valores finitos. La extracción rechaza cobertura insuficiente y vectores finales no finitos, aunque los resúmenes históricos tienen fallbacks propios.

NDRE describe cambios de contraste en la transición rojo/NIR. En una escena con vegetación puede captar vigor y estructura de cubierta; no es una banda directa de litio.

## 7. Ejemplo de diferencia entre cociente y resumen

Para dos píxeles ficticios con NIR=(0,8; 0,2) y RED=(0,2; 0,1), NDVI=(0,6; 0,3333). Su media es aproximadamente 0,4667. Calcular NDVI de las medias da $(0,5-0,15)/(0,5+0,15)=0,5385$. Son valores diferentes. La implementación utiliza la primera operación.

## 8. Selección, representación e inferencia

El cambio de 126 a 170 amplía regiones espectrales, no agrega 44 mediciones independientes de Li. La variante 164 retira redundancia exacta; otras alternativas (Spearman, KBest48, PCA48) se estudiaron mediante procedimientos TRAIN-only.

```mermaid
flowchart LR
    A[Parche base] --> B[126 descriptores]
    C[Red-edge y QA] --> D[44 descriptores]
    B --> E[170]
    D --> E
    E --> F[Tratamiento aprendido en TRAIN]
    F --> G[Estimador]
```

La extracción fija no sustituye el ajuste de escaladores ni selección. El contrato persistido exige nombres, orden, representación y procedencia. Las coordenadas solo se añaden como entradas al candidato híbrido autorizado, no como descriptores espectrales.

## 9. Fundamento y verificación

Rouse et al. (1974), Gao (1996), Xu (2006), Key y Benson (2006), Drusch et al. (2012) y ESA/Copernicus aportan contexto de índices y sensor. Las expresiones exactas, dimensiones y fallbacks se contrastaron con feature_engineering.py, spectral.py y rededge.py del código vigente. Las relaciones geoquímicas son descriptores implementados, no índices petrológicos certificados.
