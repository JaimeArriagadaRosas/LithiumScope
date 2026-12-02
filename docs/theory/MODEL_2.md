# Modelo 2 — clasificación y prospectividad espacial

## 1. Pregunta científica

M2 estima una puntuación relativa asociada a una etiqueta de concentración de Li mediante observaciones multiespectrales de superficie. La hipótesis es que patrones radiométricos, contexto y, en el candidato híbrido, proximidad a referencias de entrenamiento contienen información útil para priorizar sitios.

$$
s_i=f_\phi(X_{{\rm espectral},i})
$$

En la variante híbrida se añade un componente geográfico de referencia. No se utiliza concentración estimada por M1, composición química de M1 ni Li observado como predictor espectral.

La etiqueta procede de una observación geoquímica asociada a un sitio, no de una medición satelital de Li. La heterogeneidad superficial limita su significado: una muestra no describe necesariamente toda una ventana de 640 m.

## 2. Fuentes, representación y calidad

### 2.1. Poblaciones

| Cohorte | Función |
|---|---|
| 706 observaciones / 66 grupos | Referencia histórica congelada. |
| 783 | Ampliación histórica, objeto de auditorías de representación y QA. |
| 759 / 81 grupos | Población de preparación dirigida y competencia reciente. |
| 755 | Elegibles para ajuste final tras QA; cuatro no elegibles TRAIN. |

La evaluación exterior conserva los casos definidos de 759. La nueva población incluye 53 registros GEOROC provisionales de desarrollo, como indica la metadata final. No son holdout externo ni etiquetas certificadas de subsuelo.

### 2.2. Parches

El contrato del candidato final contiene seis bandas base ordenadas red, green, blue, nir, swir16 y swir22; ventana 32×32 a 20 m, 640 m, L2A, representación histórica raw_dn. Se agrega evidencia red-edge de la misma escena con escala/offset físico y cuatro bandas (B05/B06/B07/B8A).

| Representación | Dimensión | Interpretación |
|---|---:|---|
| Multibanda | 126 | 48 estadísticas/texturas y 78 índices. |
| Multibanda + red-edge | 170 | Suma de 44 descriptores reales adicionales. |
| Sin redundancias exactas | 164 | Retira seis alias de NBR dentro de tratamiento. |

La entrada del híbrido final conserva 170 características espectrales y dos coordenadas verificadas para el componente geográfico. No se presenta como 172 descriptores espectrales. Los nombres v3_126, v4 y v4_deduplicated se conservan por compatibilidad técnica.

### 2.3. Calidad y etiqueta

La fracción de píxeles válidos conjuntamente y el diagnóstico SCL limitan el uso. Se preserva escala de intensidad entre sitios; no normalizar cada parche a media cero antes de calcular estadísticas.

Se define:

$$
y_i=\mathbb1(Li_i\ge c_{TRAIN}),\qquad c_{TRAIN}=Q_{0.75}(Li_{TRAIN})
$$

El cuantil se calcula en el ámbito permitido según protocolo. El corte histórico fijo 21,6 ppm se conserva para comparaciones retrospectivas. La metadata del fit final registra 22,25 ppm, que no es un límite económico ni necesariamente el corte de cada fold exterior.

## 3. EDA y problemas detectados

El análisis histórico examinó 706 filas, 516 firmas espectrales distintas, 690 QA95, 16 filas deficientes de diez imágenes, y 267 pares altamente correlacionados. La auditoría final de identidad distinguió 25 sitios conflictivos con 77 observaciones. No se confunden esos conteos con número de sitios independientes confirmado.

Las observaciones de mismo parche con etiquetas distintas pueden introducir incertidumbre irreducible para un estimador espectral. El problema no se resuelve aumentando complejidad: si la entrada es idéntica, una función determinista produce el mismo score.

### 3.1. Separación espacial

Las particiones agrupadas preservan separación de grupos y referencia de 706 asignaciones históricas. Se examinaron distribución de clases, regiones, distancias y sensibilidad de buffers. Los grupos no garantizan una distancia mínima real entre todos los sitios ni una separación por publicación.

El EDA revisó QA por banda, cobertura conjunta, radiometría, escena, posible recuperación y redundancia. No retiró TEST por sus resultados. La recuperación de una imagen conserva sitio, pero no identidad de píxeles.

## 4. Preparación dirigida

```mermaid
flowchart TD
    A[Observaciones de Li y sitio] --> B[Cribado de procedencia]
    C[Sentinel-2] --> D[Escena y parche compatible]
    B --> E[Asociación y QA]
    D --> E
    E --> F[Manifest, etiquetas y grupos]
    F --> G[Tratamientos TRAIN]
    G --> H[Competencia espacial]
    H --> I[Refinamiento RF/ET]
    I --> J[Evaluación espectral-geográfica]
```

La expansión priorizó déficits de clase y cobertura por grupo, limitó contribución de grupos y publicaciones, conservó una representación por cluster y revisó distancias. No se amplió indiscriminadamente con datos de salmuera/suelo, litologías incompatibles o fuentes expuestas.

Se prepararon 408 alternativas con contratos por fold: referencia, pesos por clase/sitio/grupo, agregación, caps, remuestreo, SMOTE intragrupo, representaciones alternativas, filtro Spearman, KBest48, PCA48 y extremos NDRE.

El cierre efectuó 12 ajustes lineales exploratorios (cuatro configuraciones fijas × tres folds internos) sin competencia exhaustiva. Ponderación sitio+grupo: AUC 0,5889 y AP 0,3570 frente a referencia 0,5746 y 0,3402. Se aprobaron referencia y sitio+grupo cruzados con V4 y V4 sin seis alias para competencia; no se integró remuestreo ni doble ponderación de clase.

## 5. Competencia de clasificadores

Se compararon seis familias: RF, Extra Trees, HGB, XGBoost, CatBoost y SVM-RBF, usando cinco folds exteriores y tres interiores, 759 casos, 755 elegibles TRAIN, 81 grupos.

El baseline de prevalencia ofrece referencia sin discriminación. La referencia geográfica del vecino TRAIN permite determinar cuánto valor se explica por proximidad. El estimador espectral debe evaluarse contra ambos, no solo contra score constante.

La etiqueta, pesos, selección de características, calibración y umbral se calculan dentro de TRAIN. En SVM, score de decisión sirve para AUC; calibración interna proporciona puntuaciones probabilísticas cuando corresponda.

| Familia relevante | AUC media | AP media |
|---|---:|---:|
| RF original | 0,623058 | 0,387962 |
| ET original | 0,619980 | 0,396150 |

Run de competencia: training_20261201_182816_m0300_3035cd8b. RF original presentó GAP 0,3095. El diagnóstico señaló debilidad común del fold 3, lo que motivó ajustar regularización y tratamientos sin repetir adquisición.

## 6. Fine-tuning dirigido

El refinamiento restringió familias RF/ET y preservó población, preparación, folds y etiquetas. Se utilizaron 12 trials por estudio con profundidad 3–8, hojas mínimas 10–35, división 20–60 y 200–450 árboles. Los cuatro tratamientos iniciales compartieron configuraciones comparables; no se repitió cierre de datos.

$$
U=\overline{AUC}+0.10\overline{(AP-\pi)}
-0.15\overline{\max(0,GAP)}-0.10sd(AUC)
$$

El criterio penaliza brecha y variación interior; las metas 0,65 AUC, 0,40 AP y GAP<0,20 son orientativas de desarrollo. La sigmoide se acepta bajo mejora mínima Brier y tolerancias de discriminación y utilidad.

| Variante | AUC media | AP media | GAP |
|---|---:|---:|---:|
| RF refinado | 0,610990 | 0,383823 | 0,2343 |
| ET refinado | 0,622999 | 0,394587 | 0,2200 |

Run training_20261201_203920_m0300_bb47f714. RF reduce brecha a costa de AUC; ET mantiene resultados cercanos al original. No se afirma que la regularización por sí sola superara la competencia.

## 7. Evaluación espectral-geográfica

### 7.1. Hipótesis

La espectralidad sola puede perder información de contexto regional. Se introdujo un control de vecino TRAIN mediante distancia haversine, promediando etiquetas en empate. El componente no se evalúa en resustitución (cada caso podría ser su propio vecino).

$$
s_h=(1-w)s_e+ws_g
$$

Se compararon pesos 0, 0,25, 0,50 y 0,75 por fold, seleccionados en OOF interior mediante AUC, lift AP, Brier y estabilidad. Se aplicó calibración monotónica opcional y umbral operativo interno. No se usa TEST exterior para elegir mezcla. La evidencia de nivel dos reutiliza OOF de nivel uno, por lo que sigue siendo desarrollo.

### 7.2. Resultado real de la evaluación final

Se verificó el run local training_20261201_222035_m0300_3a5b1f90, estado completed. No se hicieron nuevos fits exteriores; se reutilizaron las predicciones y referencias archivadas verificadas.

| Variante | AUC media | AP media | Brier medio | BA operativa media |
|---|---:|---:|---:|---:|
| **Extra Trees híbrido** | **0,659163** | **0,477898** | **0,182272** | **0,638506** |
| RF híbrido | 0,650823 | 0,474509 | 0,186904 | 0,612887 |
| RF original | 0,623058 | 0,387962 | 0,193149 | 0,593073 |
| ET refinado | 0,622999 | 0,394587 | 0,189072 | 0,564170 |
| ET original | 0,619980 | 0,396150 | 0,188583 | 0,571448 |
| Vecino geográfico | 0,614018 | 0,355353 | 0,302630 | 0,613559 |
| RF refinado | 0,610990 | 0,383823 | 0,192845 | 0,620137 |

El híbrido ET obtiene mejor estimación puntual en las cuatro columnas frente a brazos comparados. Respecto a la mejor AUC media original (RF) aumenta 0,036105; respecto a la mejor AP media original (ET), 0,081748. No son diferencias pareadas globales; para ello se utiliza la tabla específica.

### 7.3. Incertidumbre pareada

| Métrica global OOF | RF original | ET híbrido | Delta | IC95 agrupado |
|---|---:|---:|---:|---|
| AUC | 0,634768 | 0,683196 | +0,048428 | [−0,010153; 0,108413] |
| AP | 0,363328 | 0,464367 | +0,101039 | [0,004191; 0,206152] |
| Brier | 0,193686 | 0,183066 | −0,010620 | [−0,028944; 0,002990] |

Los tres intervalos corresponden a 759 casos y 81 grupos. AUC y Brier incluyen cero. La mejora AP frente a RF tiene intervalo descriptivo positivo, pero los folds son reutilizados y no constituyen confirmación externa ni inferencia ajustada por todas las comparaciones.

### 7.4. Priorización de tres sitios

La comparación genera ternas de sitios distintos en el mismo fold y verifica la elección de mayor mediana observada de Li. Se conservaron 1.248 ternas comunes.

| Variante | Aciertos | Top-1 |
|---|---:|---:|
| ET híbrido | 539 | 0,431891 |
| RF original | 532 | 0,426282 |
| RF híbrido | 519 | 0,415865 |
| ET original | 506 | 0,405449 |
| Vecino geográfico | 274 | 0,219551 |

El vecino registra 634 abstenciones por empate. No se confunde abstención con error de clasificación ni se elimina del denominador sin informar cobertura. Las ternas reutilizan sitios, por lo que no son pruebas independientes. La referencia aleatoria ideal es 1/3 cuando hay tres alternativas.

### 7.5. Comparación histórica de 706

Se comparó con el protocolo de release anterior reentrenado sobre folds históricos, a corte fijo de 21,6 ppm. No se usó el artefacto antiguo ya ajustado como si sus datos de desarrollo fueran holdout.

El ET híbrido obtuvo AUC global histórica 0,673354, AP 0,426523 y Brier 0,180961. Conserva los mismos TEST históricos, pero los conjuntos TRAIN y sus políticas no son idénticos: el nuevo entrenamiento incorpora 53 registros provisionales GEOROC. El resultado no aísla el efecto del algoritmo de los cambios de población/representación.

## 8. Contrato del candidato final

| Campo | Valor verificado |
|---|---|
| Run | training_20261201_222035_m0300_3a5b1f90 |
| Familia | Extra Trees |
| Variante | hybrid_extra_trees |
| Representación | Multibanda + red-edge (170) |
| Tratamiento de población | reference |
| Peso geográfico definitivo | 0,25 |
| Calibración de componente espectral | spatial_sigmoid (metadata) |
| Calibración final de la mezcla | identity |
| Umbral geoquímico final | 22,25 ppm |
| Umbral operativo final | 0,30861122373626915 |
| Distancia P95 interior | 54.647,98 m |
| Estado candidato | pending |
| Decisión | candidate_for_review |
| release_gate_pass | false |
| promotion_authorized | false |

La calibración de componente espectral y calibración posterior de mezcla son distintas. El peso definitivo no significa que todos los folds hayan elegido 0,25. La distancia de referencia es empírica, no un radio de validez geológica certificado.

La metadata registra modelo serializado y manifest de integridad, incluidos SHA-256 de modelo 6762ace53a49f24ffa0680d02cc6b79350d4ff6d7306b68bc7a0c997458ef92e. Se inspeccionaron los registros textuales; no se deserializó ni reentrenó el artefacto para esta documentación.

## 9. Inferencia

El scorer exige esquema espectral y procedencia compatible. El híbrido utiliza coordenadas de parche verificadas, no geolocalización aproximada inventada. Registra score espectral, score geográfico, peso y distancia; una referencia lejana recibe advertencia.

El score final pertenece a [0,1]. Se distingue clase operativa (comparación con 0,3086 en este candidato), prioridad visual (cortes 0,40 y 0,70) y aplicabilidad. Una salida alta no certifica depósito; una salida ausente es abstención, no cero.

La incertidumbre de etiqueta, cobertura, variación entre escenas y dependencia de sitios limitan la generalización. No se debe transferir sin revisión a materiales, regiones o dominios no representados.

## 10. Evidencia de cierre

Fundamentos: Drusch et al. (2012), ESA/Copernicus, Roberts et al. (2017), Breiman (2001), Geurts et al. (2006), Saito y Rehmsmeier (2015). Historia del proyecto: MODEL_2_METHODOLOGY, M2_EDA_INTEGRAL_20261201, M2_PHASE_C_CONTROLLED_ABLATIONS y M2_PHASE_E_SITE_PATCH_QUALITY (706f7a3f). Cifras finales: run.json, manifests/final_evaluation_decision.json, tables/competition_ranking.csv, final_evaluation_paired.csv, three_zone_competition_summary.json y old_release_protocol_comparison_summary.json del run final local, más metadata.json y candidate_status.json.

Se actualiza así la estimación metodológica provisional anterior con evidencia del run final real. No se afirma una validación independiente ni se autoriza promoción.

## Anexo científico: ablaciones controladas de noviembre

La fase C del 12 de noviembre utilizó CatBoost fijo (160 iteraciones, profundidad 5, tasa 0,065, L2=5, semilla 42), conservando los cinco folds espaciales y 706 observaciones de test históricas. Las 77 observaciones provisionales GEOROC solo se incorporaban si pertenecían al TRAIN del fold. El propósito era contrastar intervenciones, no seleccionar retrospectivamente el mayor resultado.

| Brazo histórico | ROC-AUC OOF | AP OOF | Brier | Recall a 0,5 |
|---|---:|---:|---:|---:|
| 706 históricos | 0,6207 | 0,3827 | 0,1841 | 0,1695 |
| Con GEOROC provisional | 0,6318 | 0,3766 | 0,1839 | 0,1695 |
| Adicionales y buffer 5 km | 0,6436 | 0,3641 | 0,1838 | 0,1130 |
| Adicionales y buffer 10 km | 0,6193 | 0,3507 | 0,1874 | 0,1017 |
| Escenas de test excluidas de TRAIN | 0,6128 | 0,3738 | 0,2039 | 0,2203 |
| Sitios mixtos excluidos de TRAIN | 0,6335 | 0,3680 | 0,1879 | 0,1469 |
| 48 predictores de banda directa | 0,6182 | 0,3542 | 0,1897 | 0,1243 |
| Peso inverso por sitio | 0,6090 | 0,3789 | 0,1875 | 0,1921 |

Los 320 remuestreos agrupados de los 66 grupos históricos produjeron intervalos exploratorios de AUC que incluían cero para todos los contrastes. La incorporación provisional frente al brazo histórico dio delta AUC +0,0111, intervalo [-0,0189; 0,0538], y delta AP -0,0061, intervalo [-0,0467; 0,0285]. El buffer de 5 km frente a la incorporación provisional dio delta AUC +0,0118, intervalo [-0,0316; 0,0486]. El buffer de 10 km no replicó esa ganancia. Por tanto, no se justifica una relación monótona entre distancia de exclusión y mejora predictiva.

La exclusión de escenas redujo TRAIN hasta un mínimo de 251 filas: su resultado confunde la separación de escenas con pérdida de soporte. Compartir identificador de escena no prueba por sí solo que los datos se hayan filtrado. Las diferencias de etiqueta entre muestras de un mismo sitio exigieron revisión física, no sustitución de etiquetas para aumentar métricas.

En un segundo contraste predefinido, el umbral aprendido mediante tres folds internos espaciales elevó recall histórico de 0,1695 a 0,3729 y el brazo buffer 5 km de 0,1130 a 0,4802; la precisión respectiva fue 0,3708 y 0,3455, y BA 0,5806 y 0,5879. Esto muestra que mover el umbral modifica el compromiso operativo sin cambiar el ranking de scores. No se realizó calibración en esa prueba ni se instalaron los umbrales en modelos activos.

Procedencia: M2_PHASE_C_CONTROLLED_ABLATIONS_2026.md, revisión histórica 706f7a3f; tablas all_oof_arms.csv, fold_metrics.csv y cluster_bootstrap_exploratory.csv identificadas en el registro. Los resultados pertenecen al protocolo histórico de 706 casos; no se comparan directamente con las medias exteriores de la cohorte de 759 ni constituyen validación independiente.
