# Teoría de decisión integrada

## 1. Complementariedad y alcance

Los modelos describen señales distintas: M1 estima concentración de una muestra y M2 ordena evidencia espacial de superficie. Integrar sus resultados permite una preferencia relativa entre casos, no estimar una nueva variable física. No existe un modelo M1→M2 entrenado con las predicciones de M1.

La decisión adopta una política lexicográfica: primero selección geoquímica, después ranking espacial entre casos preseleccionados. No suma ppm y score, que tienen escalas diferentes. No pretende optimizar una utilidad económica ni demostrar beneficio incremental de M2 sin evaluación específica.

```mermaid
flowchart TD
    A[M1: estimaciones y advertencias] --> C[Emparejar por case_id]
    B[M2: scores y advertencias] --> C
    C --> D[Validar y ordenar M1]
    D --> E[Seleccionar hasta tres]
    E --> F[Comparar M2 utilizable]
    F --> G{Suficiencia y ausencia de empate}
    G -->|Sí| H[Preferencia relativa]
    G -->|No| I[Abstención o insuficiencia]
    H --> J[QA retrospectiva opcional]
    I --> J
```

## 2. Unidad de comparación

Cada caso debe tener case_id único, no vacío. La correspondencia por identificador no garantiza identidad física: deben verificarse fuente de muestra y ubicación de parche. No emparejar una tabla y una colección de imágenes simplemente por orden de archivo.

La función requiere concentración estimada M1, prospectivity_score M2 y advertencias de aplicabilidad para ambos. La ausencia de datos requeridos produce insuficiencia; los IDs duplicados o vacíos son error de contrato.

## 3. Preselección M1

Definimos el conjunto de casos numéricamente utilizables:

$$
V_1=\{i:\hat y_i\in\mathbb R,\ \hat y_i\ge0,\ a_{1i}\in A\}
$$

donde $A=\{OK,OUT\_OF\_DOMAIN,INSUFFICIENT\_PROFILE\}$. Los casos inválidos o con otros estados de insuficiencia quedan fuera. Se priorizan los casos OK sin eliminar automáticamente todo OOD numéricamente utilizable.

### 3.1. Cantidad de orden

Si todos los casos de $V_1$ poseen cota inferior q90 finita $L_i$:

$$
r_i=\max(0,L_i)
$$

En otro caso:

$$
r_i=\hat y_i\quad\forall i\in V_1
$$

Se utiliza la misma cantidad para todos los casos, evitando comparar cotas de unos con estimaciones puntuales de otros. La cota inferior constituye un criterio conservador de orden, no un límite de confianza certificado.

Si todos los casos poseen el mismo q90 y las cotas son positivas, ordenar por cota inferior preserva el orden por estimación. La truncación puede generar empates. No se atribuye a la cota una mejora predictiva independiente.

### 3.2. Orden lexicográfico

Se ordena por validez, estado OK, $r_i$, concentración estimada, todos descendentes, y case_id ascendente para desempate estable. Se conservan hasta tres casos válidos:

$$
S=\operatorname{head}_3(\operatorname{sort}(V_1))
$$

El desempate por ID es una regla de reproducibilidad, no evidencia geológica de superioridad.

## 4. Priorización M2

Dentro de $S$, se conservan scores finitos en [0,1] y estados pertenecientes a $A$. Sea $V_2$ este conjunto y $O_2$ su subconjunto con estado OK.

$$
P=\begin{cases}
O_2&|O_2|\ge2\\
V_2&|O_2|<2
\end{cases}
$$

Cuando existen al menos dos casos aplicables, se compara exclusivamente ese subconjunto. Si no, se permite ranking exploratorio con scores válidos y advertencias. OOD no es un error numérico, pero limita el alcance.

Si $|P|<2$, no se produce ganador. Si los dos mayores scores difieren en valor absoluto ≤1e-9, se registra empate y abstención. En caso contrario se elige el mayor:

$$
i^\ast=\arg\max_{i\in P}s_i
$$

El umbral operativo y la prioridad visual no intervienen en esta regla. Una zona puede ser preferida respecto de otras aun si todas tienen scores bajos. No se interpreta como confirmación absoluta.

## 5. Estados de decisión

| Estado | Condición |
|---|---|
| INSUFFICIENT | Sin predicciones emparejadas/campos requeridos o sin M1 utilizable. |
| ABSTAIN | Menos de dos M2 utilizables en el pool o empate máximo. |
| EXPLORATORY | Hay ganador, pero top M1 incompleto, alguno M1 no OK o menos de dos M2 OK. |
| PROVISIONAL | Tres M1 OK, exactamente dos M2 OK y ganador sin empate. |
| COMPARABLE | Tres M1 OK, tres M2 OK y ganador sin empate. |

COMPARABLE significa comparabilidad interna relativa, no validación externa. PROVISIONAL significa que la comparación utiliza dos M2 aplicables y no necesariamente los tres. EXPLORATORY conserva las limitaciones de evidencia.

## 6. Ejemplos didácticos

### 6.1. Caso completo

| ID | Li estimado | Cota inferior | M1 | Score M2 | M2 |
|---|---:|---:|---|---:|---|
| A | 36 | 28 | OK | 0,42 | OK |
| B | 34 | 26 | OK | 0,67 | OK |
| C | 28 | 20 | OK | 0,52 | OK |
| D | 40 | 32 | OUT_OF_DOMAIN | 0,90 | OK |

El orden prefiere A/B/C por aplicabilidad M1 aunque D tenga mayor concentración. M2 elige B. El estado es COMPARABLE. No se afirma que B tenga mayor Li real; M1 estima más para A. B es la preferencia de la política conjunta.

### 6.2. Una cota ausente

Si C carece de intervalo, todos los casos M1 utilizables se ordenan por estimación puntual. No se usa 28 de A como cota y 28 de C como estimación. Conservar homogeneidad de criterio es más importante que usar información parcial de intervalos.

### 6.3. Advertencia M2

Si B tiene estado OUT_OF_DOMAIN y A/C OK, se comparan únicamente A/C y C gana con 0,52. El estado es PROVISIONAL si M1 tiene tres aplicables. Si C también tiene OUT_OF_DOMAIN, se comparan los scores válidos disponibles de forma EXPLORATORY.

### 6.4. Empate e insuficiencia

Si A y B comparten score máximo dentro de 1e-9, se abstiene. Si solo uno tiene score utilizable, se abstiene aun si su valor es alto. Esta decisión evita convertir ausencia de comparabilidad en preferencia automática.

## 7. Concordancia y correlación

### 7.1. Pearson y Spearman

Para pares $(\hat y_i,s_i)$, Pearson mide asociación lineal y Spearman asociación monótona de rangos. Las variables tienen unidades distintas; los coeficientes son adimensionales. No demuestran que M2 estime concentración ni que M1 cause cambios de superficie.

La asociación entre error absoluto M1 y score M2 puede identificar estratos donde coinciden dificultades o señales, pero requiere Li observado y no interviene en la decisión.

### 7.2. Concordancia

La concordancia compara estados altos/bajos mediante reglas y umbrales registrados. Puede observar coincidencia alta-alta, baja-baja y divergencias. Depende de los cortes y de la población. No es una prueba de calibración conjunta. Las abstenciones y pares incompletos se conservan como insuficiencias, no como concordancias negativas.

## 8. Evaluación retrospectiva

Después de decidir, el código examina Li observado de los tres seleccionados cuando está completo y finito y existe máximo único. Registra si el primero M1 coincide con el mayor observado y si el ganador M2 coincide. La verdad no participa en selección.

Esta revisión responde a utilidad descriptiva de la decisión, no a una prueba independiente de valor incremental. La demostración de diez casos es conocida. La evaluación de ternas M2 sobre OOF de desarrollo tampoco equivale a validar toda la política integrada M1→M2.

Para evaluar incremento real de utilidad habría que definir y comparar políticas alternativas sobre los mismos casos independientes, con criterio de decisión y evaluación predefinidos. Esto es una exigencia metodológica, no un resultado obtenido.

## 9. Incertidumbre y límites

La cota inferior de residuos, perfil marginal y estado espectral son referencias imperfectas. No se interpretan como probabilidades de éxito. La política es determinista y transparente, pero no demuestra optimalidad geológica ni económica.

La salida indica preferencia de revisión o muestreo adicional. Una localización priorizada exige corroboración de composición, mineralogía y condiciones de terreno. No se certifica depósito viable.

## 10. Verificación

Las expresiones y estados se contrastaron con core/scientific/integration/decision.py: TOP_K=3, tolerancia 1e-9, preferencia OK, fallback común de estimación, pool M2 y QA retrospectiva. El procedimiento no utiliza modelos nuevos, reentrenamiento ni etiquetas durante la decisión.

Los antecedentes científicos de evaluación proceden de Roberts et al. (2017) y de la teoría general de aprendizaje y ranking. Las reglas concretas son decisiones del proyecto, no un método publicado universal. Los ejemplos son ficticios.
