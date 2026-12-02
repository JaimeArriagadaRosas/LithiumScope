# Teoría de inferencia predictiva

## 1. Inferencia frente a aprendizaje

El entrenamiento estima parámetros a partir de observaciones. La inferencia aplica una función ya ajustada a nuevas entradas. Si $T_{\hat\alpha}$ representa el preprocesamiento aprendido y $f_{\hat\theta}$ el estimador:

$$
\hat y=f_{\hat\theta}(T_{\hat\alpha}(x))
$$

$\hat\alpha$ y $\hat\theta$ permanecen congelados. Ajustar una nueva mediana, escalador, selección, umbral o calibrador con el archivo de predicción cambiaría el modelo y su contrato de evidencia.

En M1, $x$ contiene variables geoquímicas. En M2, se obtiene una representación espectral de una ventana; el híbrido exige coordenadas verificadas. No se suministra el Li observado como predictor. Ambos modelos se ejecutan independientemente.

```mermaid
flowchart TD
    A[Artefacto congelado] --> B[Esquema y políticas]
    C[Entrada nueva] --> D[Verificación y extracción]
    B --> D
    D --> E[Transformaciones persistidas]
    E --> F[Inferencia]
    F --> G[Aplicabilidad y advertencias]
    G --> H[Salida y evidencia]
```

## 2. Contrato de entrada y procedencia

Una entrada compatible no significa únicamente que el número de columnas coincida. Los predictores deben representar las mismas cantidades, unidades, transformación y contexto de medición. En imágenes deben corresponder banda, resolución, escena, escala y geometría.

| Dimensión | M1 | M2 |
|---|---|---|
| Unidad | Observación de roca. | Parche asociado a sitio. |
| Esquema | Nombres numéricos/categóricos. | Lista ordenada de descriptores y contrato de imagen. |
| Transformación | Censura, derivados y preprocesamiento persistido. | Extracción, radiometría, selección/calibración persistida. |
| Procedencia | Método, unidad y contexto reportado. | Escena, bandas, sidecar, hash, coordenadas cuando exige. |
| Insuficiencia | Faltantes, coordenadas o perfil incompleto. | Cobertura, representación o evidencia espectral inválida. |

Los hashes identifican bytes; no verifican por sí mismos la verdad de método o ubicación. La interpretación debe conservar incertidumbre de fuente.

## 3. Inferencia M1

### 3.1. Estimación puntual

$$
\hat{Li}=f_{\hat\theta}(x)\quad[\mathrm{ppm}]
$$

El valor es una estimación de concentración de la muestra, no una medición química. Una predicción negativa carece de sentido físico y se marca inválida si no existe proyección contractual. Una predicción finita no negativa puede seguir fuera del soporte de entrenamiento.

El candidato academic_domain fue ajustado en 6–43 ppm. No garantiza que cada predicción caiga dentro del intervalo ni que una salida dentro del intervalo sea correcta. La población objetivo de entrenamiento y el perfil de entradas son conceptos diferentes.

### 3.2. Proyección física

En tratamientos que proporcionan evidencia de proyección, una salida inversa negativa puede proyectarse a cero. Una expresión conceptual es $\hat y=\max(0,g^{-1}(\hat z))$. La política registra la transformación y proyección; no se impone a todos los artefactos históricos.

El truncamiento altera distribución de errores, especialmente cerca de cero. No debe ocultarse como corrección científica automática.

### 3.3. Referencia empírica de error

A partir de OOF de desarrollo, se calcula:

$$
q_{90}=Q_{0.9}\big(\{|y_i-\hat y_i^{OOF}|\}\big)
$$

Cuando el bundle contiene un q90 finito no negativo, se construye:

$$
I(x)=[\hat y-q_{90},\hat y+q_{90}]
$$

El predictor limita la cota inferior a cero únicamente cuando dispone de evidencia de proyección de tratamiento. Otros bundles históricos pueden producir cota inferior negativa. No cambiar silenciosamente ese contrato.

Ejemplo didáctico: estimación 25 ppm y q90 8 ppm producen [17,33] ppm. Si la estimación fuera 5 y existiera proyección, [0,13]. Sin proyección, el segundo intervalo sería [-3,13], que debe interpretarse con la limitación física correspondiente.

El candidato M1 final registró P90 global de error absoluto 7,890058 ppm en desarrollo académico. No se afirma que este valor sea idéntico al q90 persistido de cualquier artefacto sin examinar su metadata.

### 3.4. Diferencia respecto a incertidumbre calibrada

Un intervalo de confianza de parámetros, una banda de predicción individual y una referencia empírica de residuos no son lo mismo. La referencia OOF no garantiza cobertura externa 90%. La dependencia de sitios, adaptación del modelo y cambio de distribución pueden modificarla.

Los métodos conformales requieren condiciones y un procedimiento de calibración especificados. El proyecto conserva estudios de incertidumbre agrupada; no se atribuye al intervalo ordinario una certificación conformal no demostrada.

## 4. Aplicabilidad

El dominio de aplicabilidad pregunta si las entradas están suficientemente representadas por la población de ajuste. No puede conocer el error verdadero sin etiqueta.

### 4.1. Perfil marginal

Sea $P$ el conjunto de predictores numéricos esperados con cuantiles de TRAIN $l_j=Q_{0.01}(X_j)$ y $u_j=Q_{0.99}(X_j)$. La fracción de variables fuera de rango se expresa como:

$$
a(x)=\frac1{|P|}\sum_{j\in P}\mathbb1(x_j\ \text{no utilizable o fuera de }[l_j,u_j])
$$

La interpretación exacta de faltantes depende del contrato de cada predictor; M1 los incluye en su fracción marginal. Se exige perfil completo. El umbral vigente marca OUT_OF_DOMAIN si la fracción supera estrictamente 0,25. Exactamente 0,25 no activa ese corte.

Ejemplo ficticio: cinco de veinte predictores fuera de perfil corresponden a 0,25; seis corresponden a 0,30 y activan advertencia. El indicador no es probabilidad de error ni porcentaje de concentración incorrecta.

### 4.2. Perfil conjunto

Dos entradas pueden estar dentro de todos los límites individuales y formar una combinación inédita. Un perfil multivariante puede examinar distancias y soporte en el espacio aprendido. M1 conserva un diagnóstico adicional cuando existe en el bundle; no reemplaza las guardas de insuficiencia física o de coordenadas.

Una distancia grande no demuestra error inevitable. Una distancia pequeña tampoco acredita verdad. La aplicabilidad es advertencia y evidencia de alcance.

### 4.3. Estados M1

| Estado | Interpretación |
|---|---|
| OK | Perfil marginal completo y corte no superado, sin otra advertencia aplicable. |
| OUT_OF_DOMAIN | Fracción marginal superior al límite. |
| INSUFFICIENT_PROFILE | Perfil requerido incompleto o ausente. |
| INSUFFICIENT_INPUT | Guarda de insuficiencia numérica (todos los predictores numéricos ausentes). |
| INVALID_PHYSICAL_PREDICTION | Salida no finita o negativa. |
| INSUFFICIENT_COORDINATE_EVIDENCE | Coordenadas requeridas no resueltas. |
| Advertencia multivariante | Estado adicional según perfil persistido. |

El código conserva la distinción entre valor numérico y evidencia insuficiente. La advertencia puede impedir uso integrado según estado; no equivale siempre a excepción técnica.

## 5. Inferencia M2

### 5.1. Score y etiqueta

Un clasificador espectral estima $s=f_\phi(X_e)$, finito en [0,1] si el contrato se cumple. La etiqueta de entrenamiento deriva de Li observado con umbral geoquímico $c$; el score es una cantidad distinta.

La decisión de clasificación usa $\hat c=\mathbb1(s\ge \tau)$. $\tau$ se aprende o fija según política y se conserva en el bundle. La predicción individual utiliza 0,5 como fallback histórico cuando falta umbral.

| Cantidad | Ejemplo del candidato final | Significado |
|---|---:|---|
| Umbral geoquímico final | 22,25 ppm | Construcción de etiqueta final. |
| Umbral operativo | 0,308611 | Corte de score seleccionado en desarrollo. |
| Prioridad media | 0,40 | Corte visual fijo del scorer. |
| Prioridad alta | 0,70 | Corte visual fijo del scorer. |

Una salida de 0,35 puede ser positiva operativamente en el híbrido final y todavía tener prioridad visual baja. No existe contradicción: responden a reglas diferentes.

### 5.2. Categorías visuales

$$
P(s)=\begin{cases}
\text{baja}&0\le s<0.40\\
\text{media}&0.40\le s<0.70\\
\text{alta}&0.70\le s\le1
\end{cases}
$$

Un score ausente recibe abstención, no prioridad baja. Los cortes no son niveles de concentración, certeza ni magnitudes económicas.

### 5.3. Fusión geográfica

El candidato híbrido registra un componente espectral $s_e$, geográfico $s_g$ y peso $w=0,25$ en el ajuste definitivo:

$$
s_h=0.75s_e+0.25s_g
$$

La mezcla final utiliza identidad de calibración según metadata; el componente espectral posee su propia política. Ejemplo ilustrativo: $s_e=0,60$ y vecino positivo único $s_g=1$ producen $s_h=0,70$. Un empate de vecinos con etiquetas 0 y 1 produce $s_g=0,5$. El peso no depende del Li de la entrada.

Se exige coordenada de parche verificada. La distancia a vecino TRAIN se compara con P95 interior guardado (54.647,98 m en el candidato final). Una distancia mayor genera advertencia geográfica, separada de la aplicabilidad marginal. No constituye radio de exploración certificado.

### 5.4. Calidad y abstención

| Causa | Por qué importa |
|---|---|
| Extractor no admitido | No se pueden producir las características esperadas. |
| Imagen incompatible | Bandas, dimensiones o contrato incorrectos. |
| Cobertura baja | Evidencia radiométrica conjunta insuficiente. |
| Procedencia no resuelta | Escena y red-edge no verificables. |
| Coordenadas faltantes | Híbrido no puede evaluar componente geográfico. |
| Características ausentes/no finitas | Representación incompatible. |

El scorer puede devolver prospectivity_score=None, operating_positive=None y prioridad abstencion. También puede bloquear por inconsistencia del modelo. No imputar red-edge completo con ceros, ni utilizar otro parche para obtener score. Los estados INSUFFICIENT_SPECTRAL_COVERAGE y INSUFFICIENT_SPECTRAL_EVIDENCE representan insuficiencia, no predicción negativa.

## 6. Inferencia integrada

El emparejamiento usa case_id único. M1 y M2 tienen significados y unidades distintos; se combinan mediante una política de decisión posterior, no mediante concatenación de predicciones como características de otro estimador.

El Li observado se utiliza para evaluación retrospectiva, si está disponible. Correlación de Li estimado con score no prueba que ambas funciones midan lo mismo. El error absoluto de M1 frente a score M2 es diagnóstico, no entrada predictiva.

## 7. Evaluación retrospectiva y reporte

| Evidencia | Alcance |
|---|---|
| Concentración estimada frente a real | Error M1 en casos con verdad. |
| Score frente a etiqueta | Discriminación/clasificación M2 bajo endpoint. |
| Correlación M1–M2 | Asociación entre inferencias. |
| Concordancia | Acuerdo relativo según reglas definidas. |
| Aplicabilidad | Soporte y advertencias, no error conocido. |
| Abstenciones | Cobertura efectiva y límites de decisión. |

La demostración versionada contiene diez casos conocidos. Puede verificar reproducibilidad de inferencia y facilitar interpretación, no medir generalización ciega. Las métricas de diez casos tienen incertidumbre alta y no sustituyen OOF/holdout.

## 8. Límites de utilización

Ni M1 ni M2 cuantifican recursos, reservas, recuperabilidad, explotación o probabilidad económica de un depósito. La inferencia puede orientar muestreo/revisión, pero necesita corroboración geológica y analítica.

La extrapolación a otros materiales, regiones, métodos o escenas exige evidencia. Un modelo activo no equivale a un modelo científicamente validado en cualquier dominio. Las advertencias y abstenciones son parte de la salida y deben conservarse.

## 9. Base teórica y verificación

Hastie et al. (2009), Roberts et al. (2017), Saito y Rehmsmeier (2015), Drusch et al. (2012). La lógica exacta de intervalos, perfil, umbrales y abstenciones se verificó en los predictores M1/M2, contratos de extracción y metadata final M2. Los ejemplos son didácticos; no se ejecutó nueva inferencia.
