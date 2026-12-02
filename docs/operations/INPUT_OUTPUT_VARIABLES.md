# Variables de entrada y salida

## 1. Alcance y contratos

Este diccionario describe las entradas y salidas observables de entrenamiento e inferencia. Distingue variables medidas, contexto, control de calidad, características calculadas, objetivos y productos predictivos. El esquema exacto de un modelo concreto se obtiene de su bundle y metadata, no únicamente de las listas de candidatos de este documento.

| Operación | Entrada principal | Salida |
|---|---|---|
| Entrenamiento M1 | Tabla geoquímica con objetivo medido. | Modelo de regresión y evidencia de evaluación. |
| Predicción M1 | Tabla compatible con su esquema. | Concentración de Li estimada en ppm. |
| Entrenamiento M2 | Manifest de muestras, Li observado e imágenes asociadas. | Clasificador y evidencia de validación. |
| Predicción M2 | Parche multibanda compatible. | Score de prioridad relativa o abstención. |
| Predicción integrada | Entradas independientes asociables por case_id. | Análisis conjunto y entregables. |

M1 y M2 no se encadenan. Li observado no es una feature de ninguno de los modelos. La concentración estimada por M1 tampoco es entrada de M2.

## 2. Modelo 1: variables de entrada

### 2.1. Objetivo

| Campo | Tipo | Unidad | Uso |
|---|---|---|---|
| Li_icpms | Numérico | ppm | Concentración observada; objetivo de regresión y verdad de referencia retrospectiva. |

Es obligatorio para entrenamiento; opcional durante predicción. Nunca debe incorporarse al vector de predictores. No convertir una predicción anterior en una nueva observación de entrenamiento sin un contrato que distinga datos simulados de mediciones.

### 2.2. Óxidos mayores

Los nombres siguientes corresponden al registro de variables candidatas de M1. Los porcentajes en masa deben corresponder a las unidades del dataset y esquema utilizado; no introducir fracciones de 0 a 1 como si fueran porcentajes.

| Nombre exacto | Compuesto | Unidad usual del contrato geoquímico |
|---|---|---|
| SiO2 | Dióxido de silicio | % masa |
| TiO2 | Dióxido de titanio | % masa |
| Al2O3 | Óxido de aluminio | % masa |
| Fe2O3 | Óxido de hierro (III), según reporte/armonización | % masa |
| MnO | Óxido de manganeso | % masa |
| MgO | Óxido de magnesio | % masa |
| CaO | Óxido de calcio | % masa |
| Na2O | Óxido de sodio | % masa |
| K2O | Óxido de potasio | % masa |
| P2O5 | Pentóxido de fósforo, según convención analítica | % masa |

FeO, FeOT y Fe2O3 no son nombres intercambiables. La armonización GEOROC tiene una política explícita de equivalencia de hierro total; no aplicar esa conversión a cualquier columna de una muestra sin verificar su significado y procedencia.

### 2.3. Elementos traza

| Nombre exacto | Elemento | Unidad usual |
|---|---|---|
| Th_icpms | Torio | ppm |
| U_icpms | Uranio | ppm |
| Rb_icpms | Rubidio | ppm |
| Cs_icpms | Cesio | ppm |
| Nb_icpms | Niobio | ppm |
| Ta_icpms | Tantalio | ppm |
| Pb_icpms | Plomo | ppm |
| Ba_icpms | Bario | ppm |
| Sr_icpms | Estroncio | ppm |
| Zr_icpms | Circonio | ppm |
| V_icpms | Vanadio | ppm |
| Hf_icpms | Hafnio | ppm |

El sufijo es parte del contrato de columnas. La aplicación no verifica una medición de laboratorio simplemente porque el nombre termina en _icpms. Conservar método, unidad y referencia original cuando estén disponibles. No mezclar ppm, ppb y porcentajes sin una conversión documentada.

### 2.4. Coordenadas y edad

| Campo canónico | Alias reconocidos | Unidad y uso |
|---|---|---|
| Longitude | Longitude, Longitude (X), Logintude (X), longitude | Grados decimales; predictor cuando está en el esquema y soporte de agrupación. |
| Latitude | Latitude, Latitude (Y), latitude | Grados decimales; predictor cuando está en el esquema y soporte de agrupación. |
| Edad | Age (Ma), Age (ma), Age, age_ma | Millones de años; se selecciona una variante cuando el esquema permite edad. |

La configuración M1 vigente excluye edad mediante include_age: false. Los artefactos históricos pueden tener otro contrato. La cobertura de edad es descriptiva; no seleccionar variables utilizando información de TEST.

El contrato estricto de coordenadas comprueba rangos de longitud [-180, 180] y latitud [-90, 90], consistencia entre aliases y CRS reportado. La tolerancia de acuerdo entre aliases es 1e-5 grados; no representa precisión real de muestreo.

| coordinate_status | Interpretación |
|---|---|
| valid_numeric_coordinates | Par numérico compatible; no certifica exactitud ni datum no reportado. |
| missing_coordinate | Falta al menos un eje. |
| invalid_alias | Algún alias informado es inválido. |
| conflicting_aliases | Aliases numéricos discrepan. |
| requires_crs_review | CRS declarado requiere revisión. |
| possible_axis_swap | Posible intercambio de ejes; no se corrige automáticamente. |

Las columnas de procedencia espacial (CRS, datum, precisión y extensiones min/max) se conservan para diagnóstico cuando existen. No asignar WGS84 como medición certificada cuando no está reportado.

### 2.5. Variables categóricas

| Nombre exacto | Significado |
|---|---|
| Geologycal_age | Edad o clasificación geológica reportada. |
| Sample_type | Tipo de muestra. |
| Rock_type | Tipo de roca. |
| Arc | Contexto de arco geológico. |
| Domain | Dominio geológico reportado. |

El nombre Geologycal_age conserva la ortografía del contrato original. No corregir encabezados sin verificar equivalencia. Las categorías se normalizan según versión de preparación y taxonomía. Un valor desconocido no debe sustituirse por la categoría más próxima inventada.

Los artefactos históricos pueden usar OneHotEncoder con handle_unknown=ignore; stable_v1 utiliza un codificador categórico explícito. La política persistida gobierna el tratamiento, no la preferencia del usuario al predecir.

### 2.6. Control y procedencia

| Campo o familia | Uso |
|---|---|
| SUM (no water), SUM(no water), SUM (water) | Alias de suma geoquímica para control de calidad. |
| Sample, sample_id, source_sample | Identidad de muestra. |
| source_dataset | Identidad de origen. |
| CRS, datum, precisión | Diagnóstico de coordenadas. |
| Campos de método y publicación | Procedencia y revisión de datos. |

Los límites de calidad configurados para M1 son 94–102 en la suma reconocida. No significa que toda fila dentro del intervalo sea una medición válida ni que el total sea automáticamente predictor. La política efectiva y disponibilidad de columna determinan el control.

## 3. Características derivadas M1

El pipeline genera las siguientes variables; no es necesario introducirlas manualmente.

| Variable | Numerador / operación | Denominador |
|---|---|---|
| Alkali_Sum | Na2O + K2O | No aplica. |
| Mg_Number | MgO | MgO + Fe2O3 |
| A_CNK_proxy | Al2O3 | CaO + Na2O + K2O |
| K_Mg_ratio | K2O | MgO |

### 3.1. Versiones de preparación

En la versión histórica 1, los cocientes utilizan un epsilon de 1e-6 añadido al denominador:

```text
Mg_Number  = MgO / (MgO + Fe2O3 + 1e-6)
A_CNK_proxy = Al2O3 / (CaO + Na2O + K2O + 1e-6)
K_Mg_ratio = K2O / (MgO + 1e-6)
```

En la versión 2, se convierten los operandos a valores numéricos, se descartan operandos negativos/no finitos y se exige denominador finito superior a 1e-6. Los resultados inválidos quedan como faltantes. No se añade epsilon al denominador válido.

Estas expresiones son descriptores del pipeline; A_CNK_proxy no debe presentarse como un cálculo molar riguroso de saturación de alúmina. Mg_Number es la razón implementada, no una determinación mineralógica independiente.

### 3.2. Valores censurados y faltantes

| Entrada ilustrativa | Tratamiento de versión 2 en una columna analítica |
|---|---|
| <0.2 | Sustitución 0.1 con fracción inferior 0.5. |
| <=2 | Sustitución 1 con la política anterior. |
| >100 | Valor de límite 100; conserva la naturaleza censurada cuando se registra evidencia. |
| BDL, ND, n.d. | Faltante no cuantificado. |
| <abc | Límite malformado; faltante. |
| <-2 | Límite inválido; faltante. |
| Celda vacía | Faltante; no cero medido. |

La versión 2 aplica limpieza de censura a columnas analíticas reconocidas; la versión histórica aplicaba una expresión más simple a las columnas. La evidencia de limpieza registra original, tipo, límite y valor sustituido cuando se solicita. El valor sustituido no es una medición exacta.

La política de ceros del target vigente es retain. No transformar todos los ceros en faltantes ni todos los faltantes en ceros. Las conversiones de coma decimal dependen del contrato de lectura y token analítico.

### 3.3. Preprocesamiento aprendido

| Familia / política | Tratamiento |
|---|---|
| XGBoost | Variables numéricas passthrough; tratamiento nativo compatible. |
| TabNet | Imputación constante cero; variante de máscara bajo política específica. |
| SVM | Imputación mediana y escalado estándar. |
| Otras familias base | Imputación mediana. |
| knn_v1 | Escalado robusto e imputación por vecinos en política específica. |
| legacy | Codificación categórica e imputación históricas. |
| stable_v1 | Codificación explícita y contrato estable de variables. |

Los transformadores aprendidos se ajustan en TRAIN. Para inferencia se utiliza el transformador ya guardado; no se ajusta de nuevo con el archivo entrante. El conjunto exacto de columnas numéricas y categóricas se encuentra en FeatureSchema del bundle.

## 4. Entrada de predicción M1

Formatos seleccionables en consola: CSV, XLSX y XLS. La disponibilidad de XLS requiere un lector compatible en el entorno. Utilizar encabezados inequívocos, una fila por caso y unidades acordes al esquema.

Ejemplo parcial ilustrativo, no datos medidos ni garantía de suficiencia:

```csv
case_id,SiO2,TiO2,Al2O3,Fe2O3,MgO,CaO,Na2O,K2O,Rock_type
A001,65,0.5,15,4,2,3,3,4,granite
```

El ejemplo no contiene todas las variables posibles. Añadir los predictores requeridos por el artefacto real y procedencia disponible. Li_icpms puede omitirse en una inferencia sin verdad observada.

La preparación aplica limpieza de censura, normalización de faltantes, evaluación de coordenadas, categorías, derivados y coerción numérica. Si faltan columnas esperadas, las crea como faltantes para el preprocesador y registra diagnóstico. No presentar esa capacidad como autorización de inferencia fiable con información insuficiente.

## 5. Salida M1

| Campo | Tipo / unidad | Significado |
|---|---|---|
| Li_icpms_predicted | Número, ppm | Estimación del modelo. |
| Li_icpms_interval_low_q90 | Número, ppm | Límite inferior empírico, si existe q90 válido. |
| Li_icpms_interval_high_q90 | Número, ppm | Límite superior empírico. |
| out_of_training_range_fraction | Fracción | Predictores numéricos fuera de q01–q99 o faltantes bajo perfil completo. |
| applicability_warning | Texto | Estado de aplicabilidad. |
| coordinate_status | Texto | Estado de coordenadas cuando el contrato lo requiere. |
| Campos de dominio multivariado | Dependiente del bundle | Evidencia adicional de aplicabilidad. |

La tabla conserva columnas originales. El intervalo empírico se forma con la predicción y el cuantil q90 de error absoluto OOF. En tratamientos con proyección física se limita inferiormente a cero; no todos los artefactos históricos tienen esa proyección. No es un intervalo calibrado con garantía externa.

| applicability_warning | Significado |
|---|---|
| OK | Perfil disponible y comprobación marginal sin superar límite; no certifica exactitud. |
| OUT_OF_DOMAIN | Fracción superior a 0.25 en el perfil marginal. |
| INSUFFICIENT_PROFILE | Perfil incompleto o no disponible. |
| INSUFFICIENT_INPUT | Predictores numéricos insuficientes según guarda. |
| INVALID_PHYSICAL_PREDICTION | Predicción no finita o negativa. |
| INSUFFICIENT_COORDINATE_EVIDENCE | Coordenadas requeridas no resueltas. |
| Advertencia multivariada | Evaluación adicional cuando existe perfil compatible. |

### 5.1. Diagnóstico JSON

| Campo | Contenido |
|---|---|
| algorithm | Familia del estimador. |
| treatment_policy | Política de tratamiento persistida. |
| effective_target_transform | Transformación efectiva del objetivo. |
| treatment_projection | Evidencia de proyección cuando aplica. |
| rows | Filas procesadas. |
| expected_columns | Predictores requeridos. |
| missing_raw_input_columns | Columnas esperadas ausentes originalmente. |
| generated_during_preparation | Columnas producidas durante preparación. |
| missing_expected_columns | Columnas faltantes según evidencia de preparación. |
| prepared_missing_counts | Faltantes por predictor. |
| profile_complete | Existencia de perfil marginal completo. |
| invalid_physical_predictions | Número de predicciones inválidas. |
| insufficient_evidence_rows | Filas con insuficiencia de evidencia. |
| out_of_domain_rows | Recuento fuera de dominio marginal. |
| mean_out_of_training_range_fraction | Fracción media o ausencia. |
| oof_absolute_residual_q90 | Referencia de intervalo. |
| coordinate_report | Evidencia de coordenadas. |
| input_sha256, model_sha256 | Identidad de entrada y artefacto en predicción individual. |

### 5.2. Transformaciones del objetivo

El entrenamiento puede usar identity o transformaciones de objetivo admitidas por su protocolo. Históricamente se estudiaron log1p, variantes de raíz, ponderación y otros objetivos. El contrato vigente de competencia ordinaria declara identity para todas las familias. No atribuir automáticamente la lista histórica de variantes al entrenamiento vigente.

Las salidas de regresión y errores comparables se expresan en ppm tras la inversión que corresponda. No calcular RMSE en logaritmos y presentarlo como ppm.

## 6. Modelo 2: entrada de entrenamiento

### 6.1. Manifest

| Campo | Tipo / unidad | Función |
|---|---|---|
| Li_icpms | Numérico, ppm | Referencia geoquímica para etiqueta y evaluación. |
| image_path | Ruta | Archivo de imagen vinculado. |
| sample_id | Texto | Identidad de muestra. |
| spatial_group | Texto / ID | Grupo de validación. |
| Longitude / Latitude | Número, grados | Localización reportada. |
| sentinel_scene_id | Texto | Identidad de escena. |
| sentinel_cloud_cover | Número, % | Cobertura de nube de escena, si se registra. |
| sentinel_datetime | Fecha/hora | Tiempo de adquisición. |
| Campos QA y procedencia | Dependiente del manifest | Calidad, asociación e identidad de origen. |

Li_icpms e image_path son mínimos del constructor histórico de matriz; el protocolo vigente exige evidencias adicionales de preparación, identidad, calidad y grupos. No utilizar un manifest de dos columnas para sustituir una cohorte congelada o su contrato de cierre.

### 6.2. Etiqueta

El objetivo binario se construye mediante una política de umbral de Li. En la configuración vigente, target_mode es high_lithium_quantile, cuantil 0.75 y umbral fijo null. La estimación del umbral se limita al conjunto permitido por el protocolo.

```text
Li observado >= umbral de referencia  -> positivo
Li observado <  umbral de referencia  -> negativo
```

El umbral en ppm no es el umbral operativo de score. No utilizar la etiqueta ni Li como variables espectrales.

## 7. Modelo 2: imágenes y representación

### 7.1. Bandas base

El orden declarado es exacto.

| Posición (1–6) | Nombre | Banda Sentinel-2 | Región |
|---:|---|---|---|
| 1 | red | B04 | Rojo |
| 2 | green | B03 | Verde |
| 3 | blue | B02 | Azul |
| 4 | nir | B08 | Infrarrojo cercano |
| 5 | swir16 | B11 | Infrarrojo de onda corta |
| 6 | swir22 | B12 | Infrarrojo de onda corta |

El contrato canónico de parche para candidatos nuevos utiliza seis bandas, 32 × 32 píxeles, 640 m de lado y 20 m por píxel. La colección es sentinel-2-l2a y el bloque base del contrato se identifica como raw_dn. Un modelo histórico puede tener un contrato de entrada diferente.

No usar una imagen RGB de tres bandas o reorganizar las bandas por orden alfabético. El extractor necesita arrays [bandas, alto, ancho].

### 7.2. Sidecar de procedencia

Para un parche con contrato verificado debe existir exactamente un sidecar JSON, por ejemplo parche.tif.json o parche.json, no ambos. Sus campos deben corresponder al archivo real:

| Campo | Contrato canónico |
|---|---|
| bands | Lista ordenada de las seis bandas. |
| patch_pixels | 32 |
| patch_size_m | 640 |
| pixel_size_m | 20 |
| collection | sentinel-2-l2a |
| radiometric_representation | raw_dn |
| image_sha256 | SHA-256 de bytes de imagen. |
| scene_id | Identificador de escena no vacío. |
| latitude, longitude | Coordenadas válidas del parche. |

En GeoTIFF se verifican también CRS métrico, dimensiones, descripciones de bandas, resolución y concordancia del centro con coordenadas declaradas dentro de la tolerancia de 10 m. En NPY la geometría proviene del sidecar; no se certifica georreferenciación independiente. No fabricar metadata o hashes para una escena desconocida.

### 7.3. Descriptores multibanda (126)

El extractor base genera ocho descriptores por cada banda: seis estadísticas y dos de textura. Para seis bandas son 48 atributos. Trece mapas derivados producen seis estadísticas cada uno, 78 atributos adicionales, para un total de 126.

| Sufijo de estadística | Significado |
|---|---|
| _mean | Media. |
| _std | Desviación estándar. |
| _p10 | Percentil 10. |
| _p50 | Mediana. |
| _p90 | Percentil 90. |
| _iqr | Rango intercuartílico P75−P25. |
| _texture_mean | Media de diferencias absolutas de píxeles vecinos. |
| _texture_p90 | Percentil 90 de esas diferencias. |

Las texturas se calculan para las bandas, no para todos los índices derivados. Ejemplos de nombres: red_mean, swir16_iqr, nir_texture_p90, ndvi_p50.

Definición operativa ND(a,b) = (a−b)/(a+b); ratio(a,b) = a/b, bajo las guardas del extractor.

| Prefijo del mapa derivado | Operación |
|---|---|
| ndvi | ND(nir, red) |
| ndmi | ND(nir, swir16) |
| nbr | ND(nir, swir22) |
| nbr2 | ND(swir16, swir22) |
| mndwi | ND(green, swir16) |
| bare_soil_index | ND(swir16 + red, nir + blue) |
| dry_bare_soil_index | ND(swir16, green) − ND(nir, red) |
| nir_swir22_nd | ND(nir, swir22) |
| red_swir16_nd | ND(red, swir16) |
| swir16_swir22_ratio | ratio(swir16, swir22) |
| nir_swir16_ratio | ratio(nir, swir16) |
| red_blue_ratio | ratio(red, blue) |
| green_red_ratio | ratio(green, red) |

Los nombres nbr y nir_swir22_nd corresponden a la misma expresión y generan seis descriptores redundantes. La representación v4_deduplicated de 164 variables pertenece a estudios/contratos de entrenamiento diferenciados. No asumir que cualquier vector de 164 variables es una entrada admitida por el scorer v4.

### 7.4. Bloque red-edge (44 adicionales)

| Nombre | Banda |
|---|---|
| rededge1 | B05 |
| rededge2 | B06 |
| rededge3 | B07 |
| nir08 | B8A |

El bloque obtiene reflectancia mediante escala y offset de STAC, preservando nodata. Ocho descriptores por cada una de las cuatro bandas proporcionan 32 variables, con prefijos rededge1_refl, rededge2_refl, rededge3_refl y nir08_refl. Dos índices aportan 12 estadísticas:

| Prefijo | Operación |
|---|---|
| ndre1_refl | ND(nir08, rededge1) |
| ndre2_refl | ND(rededge3, rededge2) |

Total v4: 126 + 44 = 170. El scorer v4 verificado exige la lista compatible de 170 variables; puede recuperar el bloque red-edge desde evidencia congelada, caché o escena correspondiente. No sustituir esas 44 características por ceros ni concatenar imágenes de otra fecha.

La versión de representación, orden de features, normalización y contrato del artefacto gobiernan inferencia. Los nombres v4_deduplicated y kbest48 identifican alternativas de estudio/selección; no prueban compatibilidad directa de un parche con cualquier bundle.

### 7.5. Calidad y cobertura

Se calcula la fracción de píxeles donde todas las bandas requeridas tienen valores finitos. La política de calidad de entrenamiento declara 0.95; la inferencia utiliza el cutoff persistido cuando existe. El bloque red-edge v4 también verifica su cobertura. Una banda totalmente inválida produce insuficiencia; no sustituirla con una constante para obtener score.

Las estadísticas, índices y texturas representan contexto superficial. No equivalen a detección espectral directa de litio ni a concentraciones en ppm.

## 8. Salida M2

| Campo | Tipo / unidad | Significado |
|---|---|---|
| image | Ruta | Entrada evaluada. |
| prospectivity_score | [0,1] o ausencia | Score relativo. |
| priority | baja/media/alta/abstencion | Categoría visual. |
| operating_positive | Booleano o ausencia | Score >= umbral operativo. |
| operating_threshold | Número [0,1] | Umbral persistido o fallback admitido. |
| algorithm | Texto | Familia. |
| out_of_training_range_fraction | Fracción o ausencia | Fuera del perfil marginal. |
| applicability_warning | Texto | Aplicabilidad/insuficiencia. |
| quality_status | Texto | Calidad o causa de abstención, cuando corresponde. |
| joint_valid_fraction | Fracción | Cobertura conjunta disponible. |
| warning | Texto | Alcance o causa. |

| Score válido | Prioridad visual |
|---|---|
| Menor que 0.40 | baja |
| 0.40 a menos de 0.70 | media |
| 0.70 o mayor | alta |

El umbral operativo se guarda en el artefacto; el scorer individual usa 0.5 como fallback histórico si falta. Las categorías visuales no son clases de concentración.

### 8.1. Abstenciones

| quality_status | Motivo |
|---|---|
| ABSTAIN_UNSUPPORTED_EXTRACTOR | Versión no admitida. |
| ABSTAIN_INVALID_IMAGE_SCHEMA | Archivo, dimensiones o bandas incompatibles. |
| ABSTAIN_LOW_SPECTRAL_COVERAGE | Cobertura insuficiente. |
| ABSTAIN_INVALID_FEATURE_SCHEMA | Lista de features inválida. |
| ABSTAIN_MISSING_SCENE_PROVENANCE | Falta procedencia de escena requerida. |
| ABSTAIN_MISSING_VERIFIED_COORDINATES | Faltan coordenadas verificadas de híbrido. |
| ABSTAIN_REDEDGE_UNAVAILABLE | Bloque red-edge no recuperable. |
| ABSTAIN_LOW_REDEDGE_COVERAGE | Cobertura red-edge insuficiente. |
| ABSTAIN_MISSING_FEATURES | Descriptores requeridos ausentes. |
| ABSTAIN_NONFINITE_FEATURES | Predictores no finitos. |

Un estado de abstención puede devolver score y clase operativa ausentes. Otros errores de consistencia del estimador pueden bloquear la operación. No interpretar NaN como score cero.

### 8.2. Componentes geográficos

Cuando el modelo incluye fusión compatible:

| Campo | Significado |
|---|---|
| spectral_score | Componente espectral. |
| geographic_score | Componente geográfico. |
| geographic_weight | Peso persistido. |
| nearest_train_m | Distancia al vecino TRAIN elegible, en metros. |
| variant_id | Identidad de variante. |
| geographic_applicability_warning | OK o DISTANT_GEOGRAPHIC_REFERENCE según referencia de distancia. |

La fusión no utiliza predicción M1. Los componentes deben mantenerse al interpretar un score y las coordenadas deben corresponder al parche.

El diagnóstico incluye además expected_features, missing_features, profile_complete, feature_extractor_version, evidencia de cobertura/escena, threshold_ppm, target_quantile, operating_threshold y su objetivo, y hashes de entrada/modelo en predicción individual.

## 9. Entradas y salidas integradas

Proporcionar case_id único en ambos inputs. Si no existe, se reconocen Sample, sample_id, sample, ID e id o se generan identificadores. Las colisiones se resuelven con sufijos; no usar esa resolución como prueba de identidad física.

Ejemplo ilustrativo de manifest local (los archivos deben existir y cumplir su contrato):

```csv
case_id,image_path,Li_icpms
A001,patches/A001.tif,20
A002,patches/A002.tif,35
```

Los valores son ficticios. Li observado es opcional para inferencia, y solo se utiliza después de predecir. Las rutas relativas se resuelven respecto de la ubicación del manifest de entrada. Sin columna de ruta, el flujo intenta preparar imágenes a partir de información geográfica.

| Evidencia conjunta | Contenido |
|---|---|
| joined_cases.csv | Casos emparejados y resultados independientes. |
| correlations.csv | Pearson y Spearman según pares disponibles. |
| concordance.csv | Acuerdo, divergencia y estados asociados. |
| training_vs_external.csv | Métricas de entrenamiento frente a comprobación retrospectiva, con alcance. |
| interpretation.txt | Interpretación determinista de evidencia. |
| evaluation.xlsx | Vista tabular integrada. |
| report.pdf | Entregable predictivo. |
| prediction_manifest.json | Identidad, entradas, modelos, métricas y artefactos. |

Estas son rutas lógicas de la vista integrada. La publicación física model-owned conserva manifest.json por modelo, predicciones bajo tables/ y productos conjuntos bajo joint/ de M1. Consultar el catálogo de archivos y hashes del manifest para localizar cada producto.

## 10. Demostración

El CSV versionado conserva case_id, variables compatibles con M1, coordenadas, Li observado y campos de procedencia. La fuente corresponde a Castro et al. 2021 mediante siwill22/andes_paleoelevation, commit cc00b161ace1be8bd9ed46d306a8ac3b2dc39ecc. Los parches se obtienen de las coordenadas correspondientes.

La demostración es una referencia conocida de aceptación/regresión. No proporciona independencia ciega. No rellenar variables químicas no medidas ni convertir feo_tot en Fe2O3 sin contrato de origen.

## 11. Fuente de verdad y comprobación

Consultar el directorio del artefacto bajo models/<grupo>/trained/<run_id>/ o la ubicación instalada registrada. El estimador, metadata, esquema y configuración asociada identifican la versión concreta. El conjunto de archivos depende del contrato de ese bundle.

Antes de inferir, comprobar nombres de variables, unidades, representación, fuente y advertencias. Después de inferir, verificar identidad de modelo, número de casos, estados de insuficiencia y archivos de evidencia. Este diccionario no convierte una entrada incompatible en válida ni sustituye el contrato persistido.
