# Referencias científicas y procedencia documental

## 1. Criterio de citación

La bibliografía distingue fuentes originales de métodos científicos, documentación técnica de las implementaciones, conjuntos de datos y evidencia propia de desarrollo. Un artículo que describe un método no demuestra que una implementación particular sea correcta ni que el procedimiento se haya aplicado a todos los experimentos. Las referencias de datos identifican procedencia, no certifican automáticamente licencia de redistribución, independencia ni admisibilidad.

Las referencias se presentan con autor, año y localizador DOI o institucional cuando está identificado. Se comprobó una parte de los registros editoriales; los registros históricos se conservaron con sus identificadores originales cuando no fue posible consultar directamente la ficha completa. No se atribuye una lectura íntegra de los artículos ni de sus suplementos a esta revisión.

## 2. Geología, geoquímica y datos

- Mamani, M., Wörner, G., y Sempere, T. (2010). Geochemical variations in igneous rocks of the Central Andean orocline (13°S to 18°S): Tracing crustal thickening and magma generation through time and space. *Geological Society of America Bulletin, 122*, 162–182. https://doi.org/10.1130/B26538.1
- Wörner, G., y Mamani, M. (2021). *Geochemical compositions of igneous rocks of the Central Andean orocline*. GFZ Data Services. https://doi.org/10.5880/digis.e.2024.005
- Meixner, A., Sarchi, C., Lucassen, F., Becchio, R., Caffe, P. J., Lindsay, J., Rosner, M., y Kasemann, S. A. (2020). Lithium concentrations and isotope signatures of Palaeozoic basement rocks and Cenozoic volcanic rocks from the Central Andean arc and back-arc. *Mineralium Deposita, 55*, 1071–1084. https://doi.org/10.1007/s00126-019-00915-2
- Gard, M., Hasterok, D., y Halpin, J. A. (2019). Global whole-rock geochemical database compilation. *Earth System Science Data, 11*, 1553–1566. https://doi.org/10.5194/essd-11-1553-2019
- Chen, C., Lee, C.-T. A., Tang, M., Biddle, K., y Sun, W. (2020). Lithium systematics in global arc magmas and the importance of crustal thickening for lithium enrichment. *Nature Communications, 11*, 5313. https://doi.org/10.1038/s41467-020-19106-z

La compilación GFZ se distingue del mirror utilizado por el software. El DOI editorial y el archivo de datos son objetos diferentes.

- Sarchi, C., Lucassen, F., Meixner, A., Caffe, P. J., Becchio, R. A., y Kasemann, S. A. (2023). Lithium enrichment in the Salar de Diablillos, Argentina, and the influence of Cenozoic volcanism in a basin dominated by Paleozoic basement. *Mineralium Deposita*. https://doi.org/10.1007/s00126-023-01181-z

## 3. Teledetección y descriptores

- Drusch, M., et al. (2012). Sentinel-2: ESA's optical high-resolution mission for GMES operational services. *Remote Sensing of Environment, 120*, 25–36. https://doi.org/10.1016/j.rse.2011.11.026
- Rouse, J. W., Haas, R. H., Schell, J. A., y Deering, D. W. (1974). Monitoring vegetation systems in the Great Plains with ERTS. *Third ERTS Symposium*, NASA. Fuente histórica del índice de vegetación de diferencia normalizada.
- Gao, B.-C. (1996). NDWI—A normalized difference water index for remote sensing of vegetation liquid water from space. *Remote Sensing of Environment, 58*, 257–266. https://doi.org/10.1016/S0034-4257(96)00067-3
- Xu, H. (2006). Modification of normalised difference water index (NDWI) to enhance open water features in remotely sensed imagery. *International Journal of Remote Sensing, 27*, 3025–3033. https://doi.org/10.1080/01431160600589179
- Key, C. H., y Benson, N. C. (2006). Landscape assessment: Ground measure of severity, the Composite Burn Index, and remote sensing of severity, the Normalized Burn Ratio. En *FIREMON: Fire effects monitoring and inventory system*. USDA Forest Service, RMRS-GTR-164-CD.

Estos trabajos fundamentan familias de índices y su interpretación superficial. Las expresiones exactas del extractor (incluido dry_bare_soil_index y los alias de NBR) se contrastan con la implementación; no se atribuyen a las publicaciones fórmulas que no contienen.

## 4. Estadística y análisis de datos

- Aitchison, J. (1986). *The statistical analysis of compositional data*. Chapman and Hall.
- Tukey, J. W. (1977). *Exploratory data analysis*. Addison-Wesley.
- Hastie, T., Tibshirani, R., y Friedman, J. (2009). *The elements of statistical learning: Data mining, inference, and prediction* (2.ª ed.). Springer. https://doi.org/10.1007/978-0-387-84858-7
- Chawla, N. V., Bowyer, K. W., Hall, L. O., y Kegelmeyer, W. P. (2002). SMOTE: Synthetic minority over-sampling technique. *Journal of Artificial Intelligence Research, 16*, 321–357. https://doi.org/10.1613/jair.953

## 5. Algoritmos y optimización

| Referencia primaria | Fundamento |
|---|---|
| Breiman, L. (2001). Random forests. *Machine Learning, 45*, 5–32. https://doi.org/10.1023/A:1010933404324 | Bagging y aleatorización de árboles. |
| Geurts, P., Ernst, D., y Wehenkel, L. (2006). Extremely randomized trees. *Machine Learning, 63*, 3–42. https://doi.org/10.1007/s10994-006-6226-1 | Extra Trees. |
| Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. *Annals of Statistics, 29*, 1189–1232. https://doi.org/10.1214/aos/1013203451 | Gradient boosting. |
| Chen, T., y Guestrin, C. (2016). XGBoost: A scalable tree boosting system. *KDD '16*, 785–794. https://doi.org/10.1145/2939672.2939785 | Boosting regularizado y optimización de segundo orden. |
| Prokhorenkova, L., Gusev, G., Vorobev, A., Dorogush, A. V., y Gulin, A. (2018). CatBoost: Unbiased boosting with categorical features. *NeurIPS 31*. https://proceedings.neurips.cc/paper_files/paper/2018/hash/14491b756b3a51daac41c24863285549-Abstract.html | Ordered boosting y categorías. |
| Cortes, C., y Vapnik, V. (1995). Support-vector networks. *Machine Learning, 20*, 273–297. https://doi.org/10.1007/BF00994018 | Máquinas de soporte. |
| Drucker, H., Burges, C. J. C., Kaufman, L., Smola, A., y Vapnik, V. (1997). Support vector regression machines. *Advances in Neural Information Processing Systems 9*. | SVR. |
| Arık, S. Ö., y Pfister, T. (2021). TabNet: Attentive interpretable tabular learning. *AAAI, 35*(8), 6679–6687. https://doi.org/10.1609/aaai.v35i8.16826 | Atención secuencial tabular. |
| Bergstra, J., Bardenet, R., Bengio, Y., y Kégl, B. (2011). Algorithms for hyper-parameter optimization. *NeurIPS 24*. https://proceedings.neurips.cc/paper/2011/hash/86e8f7ab32cfd12577bc2619bc635690-Abstract.html | TPE y optimización secuencial. |
| Akiba, T., Sano, S., Yanase, T., Ohta, T., y Koyama, M. (2019). Optuna: A next-generation hyperparameter optimization framework. *KDD '19*, 2623–2631. https://doi.org/10.1145/3292500.3330701 | Framework de optimización. |

## 6. Validación, incertidumbre y calibración

- Varma, S., y Simon, R. (2006). Bias in error estimation when using cross-validation for model selection. *BMC Bioinformatics, 7*, 91. https://doi.org/10.1186/1471-2105-7-91
- Roberts, D. R., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography, 40*, 913–929. https://doi.org/10.1111/ecog.02881
- Saito, T., y Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLOS ONE, 10*(3), e0118432. https://doi.org/10.1371/journal.pone.0118432
- Brier, G. W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review, 78*, 1–3.
- Platt, J. C. (1999). Probabilistic outputs for support vector machines and comparisons to regularized likelihood methods. En *Advances in large margin classifiers*. MIT Press.

La validación espacial, anidamiento y calibración están sustentados por métodos publicados; el diseño exacto, los cortes y los objetivos compuestos del proyecto son contratos propios.

## 7. Documentación técnica primaria

| Recurso | Consulta |
|---|---|
| Scikit-learn, métricas de clasificación | https://scikit-learn.org/stable/modules/model_evaluation.html |
| Scikit-learn, validación cruzada | https://scikit-learn.org/stable/modules/cross_validation.html |
| XGBoost, parámetros (versión 2.1 documentada históricamente) | https://xgboost.readthedocs.io/en/release_2.1.0/parameter.html |
| CatBoost, funciones de pérdida de regresión | https://catboost.ai/en/docs/concepts/loss-functions-regression |
| Optuna | https://optuna.readthedocs.io/ |
| ESA/Copernicus, procesamiento Sentinel-2 | https://sentiwiki.copernicus.eu/web/s2-processing |
| Copernicus Data Space, Sentinel-2 L2A | https://documentation.v1.dataspace.copernicus.eu/APIs/SentinelHub/Data/S2L2A.html |
| STAC | https://stacspec.org/ |
| GEOROC | https://georoc.eu/ |

La versión de una página técnica puede cambiar; las configuraciones y los manifiestos de cada campaña preservan los valores ejecutados. Las páginas institucionales se usan como referencia de conceptos y API, no como evidencia de métricas obtenidas.

## 8. Registros de datos y fuentes candidatas

Los localizadores siguientes se recuperaron del inventario histórico. No todos los registros fueron admitidos ni se pudo verificar la ficha editorial completa de cada uno.

| Registro | Localizador | Papel |
|---|---|---|
| GEOROC Convergent Margins | https://doi.org/10.25625/PVFZCE | Compilación y examen de solapamientos. |
| GEOROC Rock Types | https://doi.org/10.25625/2JETOA | Fuente de candidatos; transferencia y duplicación. |
| GEOROC metadatos bibliográficos | https://doi.org/10.25625/4EZ7ID | Procedencia y exposición. |
| Fernández-Turiel et al., Puna | https://doi.org/10.20350/DIGITALCSIC/10527 | Fuente candidata examinada. |
| Abat et al., Macusani | https://doi.org/10.60520/IEDA/113778 | Fuente candidata, cautela por exposición y cola. |
| Ramírez-Briones et al. | https://doi.org/10.1093/petrology/egaf041 | Literatura investigada. |
| Sarchi et al., Puna | https://doi.org/10.1594/PANGAEA.954626 | Fuente candidata M2. |
| Gard et al., compilación de datos | https://doi.org/10.5281/zenodo.2592822 | Registro original. |
| Gard, distribución 1.1.0 | https://doi.org/10.5281/zenodo.3359791 | Versión examinada. |
| McGee et al., Carrán–Los Venados | https://doi.org/10.60520/IEDA/113990 | Fuente candidata diferida. |
| McGee et al., artículo | https://doi.org/10.30909/vol/kotd5867 | Referencia editorial registrada. |
| La Negra | https://doi.org/10.6084/m9.figshare.32181333 | Fuente candidata diferida. |
| Fregeneda–Almendra | https://doi.org/10.5281/zenodo.4575375 | Biblioteca espectral auxiliar registrada. |
| GREENPEG | https://doi.org/10.5281/zenodo.6518319 | Biblioteca espectral auxiliar registrada. |
| Mirror de datos Mamani09 | https://github.com/inshatazeen/Machine-learning-Rocks-Categorisation | Origen tabular histórico; equivalencia con original no certificada. |
| Castro et al., casos de demostración | https://github.com/siwill22/andes_paleoelevation | Archivo geoch_Castro++2021.csv; commit cc00b161ace1be8bd9ed46d306a8ac3b2dc39ecc. |

## 9. Evidencia de desarrollo (no bibliografía teórica)

Los resultados propios se identifican por archivos, runs y revisión del repositorio. La versión histórica 706f7a3f conserva auditorías de EDA, tratamiento, entrenamiento, postentrenamiento, ablaciones y cierre de ambos modelos. Los capítulos indican el nombre de los registros recuperados y las métricas efectivamente verificadas. Las referencias históricas no se presentan como publicaciones científicas independientes.

| Evidencia | Identidad |
|---|---|
| M1 competencia ordinaria | training_20261130_072318_m0300_4f385550 |
| M1 control refinado | training_20261201_095422_m0300_36870da5 |
| M1 candidato final | training_20261201_130918_m0300_c8ab98f4 |
| M2 competencia | training_20261201_182816_m0300_3035cd8b |
| M2 refinamiento | training_20261201_203920_m0300_bb47f714 |
| M2 candidato final | training_20261201_222035_m0300_3a5b1f90 |

La comparación académica OASIS procede de las métricas transcritas en el cierre histórico M1 (Alarcón Arias y Saud Rauld, 2026, trabajo de grado, secciones 7.7 y 9, tablas 15–20). El documento original no se revisó nuevamente en esta actualización. Se utiliza exclusivamente como antecedente descriptivo, no como fuente de fundamentos ni como evaluación pareada independiente.

## 10. Verificación pendiente de fuentes

Los DOI y enlaces identifican la procedencia recuperada y permiten la revisión posterior. Se verificaron registros editoriales de métodos y compilaciones clave, pero no se obtuvo acceso uniforme a todas las fichas originales, suplementos ni licencias. Los casos con identificación incompleta permanecen declarados como registros históricos, no referencias editoriales completadas por conjetura. No se descargaron nuevos datasets ni se alteró la población científica durante esta actualización.
