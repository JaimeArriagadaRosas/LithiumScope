# M1 — Cierre científico y selección del candidato final (01/12/2026)

## Decisión y alcance

Se cierra la búsqueda de optimización científica de M1: el candidato **XGBoost · academic_domain** queda seleccionado por el usuario para el próximo release, sin activar ni publicar automáticamente. La campaña final completó preflight y evidencia, sin algoritmos fallidos; el manifiesto mantiene `release_gate_pass: false`. La certificación de software, evaluación del artefacto, flujo integral reproducible y revisión de las guardas de publicación permanecen pendientes. No ejecutar nuevas campañas de optimización salvo evidencia que obligue a reabrir la decisión.

- Run: `training_20261201_130918_m0300_c8ab98f4`.
- Commit de ejecución: `1dd56264041fea0ee213b7b3e7cd5bb46662b7cb`.
- Firma: `cf2164cfac1a3d48309445b909f94ca8af2686eb6f9080b3fede42bffb7edc28`.
- Artefacto local: `models/model_1/trained/training_20261201_130918_m0300_c8ab98f4/model.joblib` (ruta declarada en manifiesto, no se inspeccionó el binario).
- Duración: 23 min 40 s. 3.028 muestras, 33 predictores, 229 grupos espaciales. Dominio inclusivo 6–43 ppm.
- Retención: 3.028/3.263 = 92,80%; 235 excluidas (141 <6, 94 >43). Se verificaron valores y causas en stage_exclusions.csv; los originales se conservan.

## 1. Comparación académica con la memoria original

Fuente: Alarcón Arias y Saud Rauld (2026), *Predicción de concentraciones de litio mediante modelos de aprendizaje automático aplicados a datos geoquímicos y geoespaciales*, §7.7.1–2, §9.1–9.2, tablas 15–20 (pp. 111–135 del PDF). El trabajo usa 681 muestras en los cuatro modelos locales, validación cruzada anidada aleatoria 5×5. GPT usa un conjunto fijo de prueba de 50 observaciones. ND = No declarado numéricamente para esa métrica y protocolo. No se atribuye a los compañeros una métrica no publicada.

| Modelo | N evaluado | RMSE medio (ppm) | DE RMSE | R² medio | DE R² | MAE medio (ppm) |
|---|---:|---:|---:|---:|---:|---:|
| **LithiumScope XGBoost final** | **3028** | **4.700720** | **≈0.1399** | **0.656599** | **≈0.0274** | **3.126058** |
| OASIS Random Forest | 681 | 5.361 | 0.595 | 0.499 | 0.086 | No declarado |
| OASIS XGBoost | 681 | 5.528 | 0.589 | 0.467 | 0.087 | No declarado |
| OASIS TabNet | 681 | 5.828 | 0.650 | 0.399 | 0.150 | No declarado |
| OASIS SVM | 681 | 6.124 | 0.536 | 0.348 | 0.086 | No declarado |
| OASIS GPT (test fijo) | 50 | No declarado | No declarado | No declarado | No declarado | No declarado |

GPT: RMSE global 6.934 ppm, R² global −0.157, MAE global 5.162 ppm, sobre 50 muestras (tabla 19). No son medias de folds. La DE de SVM aparece como 0.073 en el texto y 0.086 en tablas 17/20; se usa 0.086 de las tablas. La DE propia es aproximada (ddof=0 a partir de los cinco folds redondeados de consola); DE MAE ≈0.1569 ppm. No se recibió la tabla de folds de precisión completa.

### Métricas globales OOF (o test fijo, GPT)

| Métrica | LithiumScope XGBoost | OASIS RF | OASIS XGBoost | OASIS TabNet | OASIS SVM | OASIS GPT (test fijo) |
|---|---:|---|---|---|---|---:|
| RMSE (ppm) | 4.703078 | No declarado | No declarado | No declarado | No declarado | 6.934 |
| R² | 0.657453 | No declarado | No declarado | No declarado | No declarado | −0.157 |
| MAE (ppm) | 3.125875 | No declarado | No declarado | No declarado | No declarado | 5.162 |
| Mediana error absoluto (ppm) | 1.891740 | No declarado | No declarado | No declarado | No declarado | No declarado |
| Varianza explicada | 0.657601 | No declarado | No declarado | No declarado | No declarado | No declarado |
| Sesgo predicción − real (ppm) | +0.097929 | No declarado | No declarado | No declarado | No declarado | No declarado |
| P90 error absoluto (ppm) | 7.890058 | No declarado | No declarado | No declarado | No declarado | No declarado |

Se superan numéricamente las dos metas frente al ganador RF: RMSE 12.32% inferior, R² +0.157599 (31.58% relativo); 4.45 veces la población. Dispersión entre folds menor que los cuatro modelos locales reportados. Comparación descriptiva: muestras y folds no idénticos, límites de OASIS aproximados visualmente (figs. 5 y 9), no hay predicciones OOF originales ni holdout externo independiente. No afirmar superioridad estadística ni desempeño sobre métricas no declaradas.

## 2. Comparación académica interna pareada (3.028 filas TEST comunes)

| Variante | RMSE medio | MAE medio | R² medio | RMSE global | MAE global | R² global |
|---|---:|---:|---:|---:|---:|---:|
| Control refinado histórico | 5.137018 | 3.310945 | 0.590430 | 5.136906 | 3.310431 | 0.591342 |
| Identidad histórica RMSE | 5.226931 | 3.337118 | 0.576277 | 5.228965 | 3.336176 | 0.576564 |
| **XGBoost final** | **4.700720** | **3.126058** | **0.656599** | **4.703078** | **3.125875** | **0.657453** |

La evaluación post hoc de predicciones históricas en el dominio es diagnóstica; la nueva campaña entrena dentro del dominio y conserva asignaciones externas retenidas. Reduce RMSE medio 8.49% respecto al control sobre TEST común. No repetir cribado (0 fits). Todos los objetivos numéricos académicos se cumplen.

## 3. Comparación espacial interna (global OOF; 3.028 filas comunes)

| Variante | RMSE (ppm) ↓ | MAE (ppm) ↓ | R² ↑ | Mediana EA (ppm) ↓ | Varianza explicada ↑ | Sesgo (ppm) →0 | P90 EA (ppm) ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|
| xgboost__academic_domain | 5.676760 | 4.049919 | 0.500935 | 2.778819 | 0.501003 | 0.066289 | 9.743597 |
| release | 8.100972 | 5.164533 | -0.016321 | 3.120473 | -0.009892 | 0.644309 | 12.283164 |
| control_refined | 6.824794 | 4.575087 | 0.278667 | 2.886011 | 0.293943 | 0.993147 | 11.151832 |
| prior_rmse_identity | 6.452215 | 4.373887 | 0.355276 | 2.777250 | 0.366446 | 0.849288 | 10.298530 |
| OASIS (todos los modelos) | No declarado | No declarado | No declarado | No declarado | No declarado | No declarado | No declarado |

Frente al release de referencia archivado: RMSE −29.92%, MAE −21.58%, R² +0.517255 absoluto; mejora las siete métricas (sesgo absoluto menor). Frente al último candidato espacial, RMSE −12.02%; su mediana EA (2.777250) es marginalmente menor que la final (2.778819), por lo que no se afirma superioridad universal frente a todos los experimentos. Evaluación espacial restringida de desarrollo con parámetros seleccionados académicamente; no holdout independiente. La memoria presenta mapas de muestras, no métricas de CV espacial.

## 4. Evidencias y cierre operativo

Archivos recibidos y cotejados: manifiesto, tablas diagnóstica, académica y espacial, exclusiones. SHA-256 de los archivos entregados (rutas relativas a la ejecución):

| Archivo | SHA-256 |
|---|---|
| `run.json` | `902dcf0e603736eef1f9d76a590cf7a57f9fdbbf1e4ee74b7b6f66ef91644aaa` |
| `tables/academic_domain_diagnostic.csv` | `9264c5501c23c06cacee1838d961370899f8ef145bfc1b0bd843b9fe3358d91e` |
| `tables/academic_domain_comparison.csv` | `0f36e06679d8de9bf2e7ecd5bddb77af5561039dc76872ca80c80785db5edc11` |
| `tables/academic_domain_spatial_comparison.csv` | `9cb388139055402a703a3af4421a46f9338cbe363b24aa70b3e883e16b68f309` |
| `tables/stage_exclusions.csv` | `d0780b13cf90e43861589440ff8dc104da8ebae63c8e8289effe917b6aa66902` |

Pendiente: evaluación del candidato desde Métricas y resultados; verificación del artefacto y de las guardas de publicación (el manifiesto no autoriza release); consolidación de 2 → 1 → 1 y 2 → 2 → 1 como flujo integral reproducible en el empaquetado final, sin IDs históricos obligatorios; validación completa del software. Advertencias de preflight: precisión/CRS no certificados, 2 duplicados exactos predictor+target, 1.239 pares de coordenadas repetidos y conflictos de observaciones por revisar. El modelo no queda validado para concentraciones fuera de 6–43 ppm. No alterar modelos activos, M2, main, ni promover por este cierre documental.
