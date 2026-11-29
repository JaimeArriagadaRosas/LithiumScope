# B11 — auditoría transversal del ciclo de datos M1

Estado: en desarrollo, sin ajustes, sin selección del candidato como fuente activa. Fecha 29/11/2026.

## Diagnóstico de los consumidores y evidencia actual

La fuente activa es resuelta por datasets/management/sources/local.py y el hash congelado en config/model_1.yaml; la adquisición no es automática en esa ruta. GEOROC actual conserva identificadores y metadatos mediante adapters/georoc/schema.py y transformation.py; el déficit hallado corresponde al archivo histórico. La preparación training_data.py registra nueve etapas, exclusiones exactas, hashes, faltantes por fuente/campo y conserva el orden. Los contratos de predicción comparten limpieza, censura, coordenadas, ingeniería de características y selección explícita de columnas; el preprocesamiento aprendido pertenece al estimador TRAIN. Verificar paridad real, no asumirla solo por compartir funciones. No introducir referencias, IDs, ubicación descriptiva o concentración objetivo como predictores.

La cohorte GEOROC de 2744 filas tiene 2314 etiquetas de roca restauradas y 430 ausentes. Reproducción descriptiva de las reglas actuales de category_cleaning.py v2 sobre los 71 rótulos originales de esa cohorte: volcanic 1681, plutonic 321, pyroclastic 170, metamorphic 8, other 134, unknown 430. Entre las 134 otras existen litologías informadas no cubiertas por las reglas: monzodiorita (21), traquidacita (13), traquita (9), pumice (9), andesita traquibasáltica (8), eclogita (8), roca metasedimentaria (8), monzogranito (7), escoria (6) y otras. Algunos casos también pueden requerir taxonomía más específica o prioridad de términos; no clasificarlos automáticamente por coincidencia parcial. Se necesita un contrato de categorías revisado y versionado, preservando versión 2 y las predicciones históricas. Cotejar los resultados con la matriz local antes de implementar la nueva taxonomía. La clasificación other no implica dato ausente ni exclusión.

El combinado contiene 1779 filas Mamani; Sample informado en 1778, source_sample ausente en las 1779, Li informado en 706. PipelineAudit usa source_sample cuando la columna existe: revisar coalescencia de identidad para Mamani sin modificar las evidencias previas. El espejo Mamani no equivale a la fuente oficial OASIS; falta cotejar la descarga local, sus hashes, valores, nombres y exclusiones de integración, así como sus unidades y método. No adjudicar una causa científica del error antes de esa auditoría.

## Implementación incremental

Commit 684fbda: módulo model_1/diagnostics/data_lifecycle.py con tres pruebas de comparación. Verifica snapshot candidato, hash de fuente activa y manifiesto histórico de preparación; reproduce preparación determinística para ambas fuentes explícitas, compara matriz histórica, membresía, esquema, objetivo, grupos espaciales, exclusiones, único predictor Rock_type modificado, paridad determinística de inferencia y ausencia de campos de procedencia como predictores. Genera tablas de etapas, faltantes por fuente/campo, exclusiones y mapeo de litología, informe y hashes. No ajusta estimadores ni encoders, no reasigna folds ni activa candidato. Los grupos iguales no certifican por sí solos las asignaciones de folds: cotejo de partición histórica y solapamiento por publicación/depósito siguen pendientes. El comando escribe solo resultados de auditoría locales bajo results/model_1/diagnostics/data_lifecycle/audit_<id>. Si alguna comprobación es negativa, reporta review_required; exit 10. No se ha ejecutado el módulo ni las nuevas pruebas en el checkout Windows; no declarar B11 cerrado.

```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m pytest tests/scientific/refinement/test_m1_data_lifecycle.py -q
python -m lithiumscope.model_1.diagnostics.data_lifecycle
```

Enviar carpeta generada e incidencias de consola. No repetir campaña ni migración.

## Fuente primaria Macusani

La descarga local indicada por el usuario debe conservarse intacta en data/raw/model_1/primary_sources/macusani/3778-1_EC_BulkSample_Analyses_TorroetalMACUSANI.xlsx. Este directorio pertenece a datos crudos de investigación M1, está ignorado por Git y fuera de data/raw/model_1/georoc/*.csv. No usar data/external/independent_geochemistry: esta publicación comparte muestras con GEOROC 30009 y no constituye holdout independiente. El archivo no ha sido recibido en este chat ni leído; su disponibilidad, hash, hoja, unidades, LOI y correspondencias individuales están pendientes. Cotejar los 20 registros históricos, nueve extremos y cinco exclusiones; no alterar QC sin evidencia. Solicitar también data/raw/model_1/Mamani09_Table_DR2.csv (ruta del registro de fuentes) para completar la auditoría de adquisición/integración Mamani.

## Próximos pasos

B07: Excel primario, método, LOI, Fe, censura y decisión de recuperación. B11: completar cotejo raw→armonización→combinado de ambas fuentes, matriz e inferencia, reglas categóricas versionadas, identidad de filas, control de duplicados y solapamiento de publicaciones/folds. Revisar explícitamente diferencias de convención química y pérdidas por densidad/QC. B08: expansión con fuentes independientes verificadas. B09: ablación controlada y presupuesto adaptativo. B10: contrato e identidad nueva antes de ejecutar cualquier ajuste. A03/A04/A06/A07/A11/A14 permanecen abiertos. No workflows, merge ni cambios en configuración científica activa.


## Validación local y alcance transversal del descubrimiento

Commit 313e22c, ejecución audit_9c9c8250d8ca4abf8c2d2bf9bece2c31. Tres pruebas focalizadas aprobadas (3.17 s). ZIP recibido, CRC íntegro y nueve hashes coincidentes con el manifiesto; report.json SHA-256 5d0496f7df1d41e430dae9f8c4f30674f644a53211942bd270265385c3ad67ff. Estado passed, 11/11 comprobaciones. Matriz, objetivo y grupos históricos reproducidos; 3420 filas, 33 predictores, 244 grupos, exclusiones idénticas (hash 54d1053044f3a900a636419fba652606b189a0736a234f84d9943ff40753913b). Solo Rock_type cambia; paridad de preparación determinística con inferencia en ambos datasets; sin campos de procedencia como predictores, cero fits, fuente activa intacta. No se evaluaron estimadores ni encoders ajustados, ni se reprodujeron asignaciones explícitas de folds. La advertencia DtypeWarning de lectura CSV candidata es real: tipos mixtos en 14 columnas, incluida Cs_icpms; investigar inferencia de tipos y lectura estable antes del próximo entrenamiento, sin silenciar advertencia ni alterar retroactivamente contratos. Las comprobaciones aprobadas confirman que en esta ejecución no introdujo diferencias no autorizadas en la matriz.

**Decisión de continuidad:** la pérdida histórica de metadatos y las deficiencias de admisión/deduplicación son problemas del ciclo completo del M1, no del optimizador ni exclusivos del fine-tuning. Deben formar parte del diseño de cualquier futura reconstrucción o entrenamiento desde cero, desde adquisición, armonización e integración hasta QC, preparación, características, CV, entrenamiento, ajuste, evaluación, inferencia, artefactos y release. No basta corregir una campaña experimental o una ruta del laboratorio. Antes de adoptar un nuevo dataset/contrato: auditar y verificar productores y consumidores, versionar esquema, reglas y linaje; documentar diferencias de cohortes, valores y exclusiones; comprobar paridad de entrenamiento/inferencia y guardas de no fuga; invalidar/recalcular cachés, EDA y firmas incompatibles; reconstruir los artefactos derivados únicamente bajo una nueva identidad autorizada. Conservar releases, modelos, resultados y datasets históricos con sus reglas originales. No cambiar predicciones históricas ni promover candidato automáticamente. Los experimentos anteriores describen sus cohortes, no certifican que la adquisición y preparación fueran exhaustivas. Ninguna mejora de RMSE está demostrada por la restauración. Esta decisión se aplica al flujo común M1; M2 permanece en su propio hito.

## Cotejo de la fuente primaria Macusani (B07)

Archivo recibido en ubicación registrada, SHA-256 ee8a26efb260015035930bc5199e4f94fd078b8dabccfd839aaeec9305ba1666. Cinco hojas; 29 muestras analíticas de roca total en 3 Data. El cruce de los 20 registros históricos 2021-MAC (retirando solo el prefijo de exportación s y espacios) con 2 Samples y 3 Data es uno a uno, Li coincide en los 20, coordenadas coinciden a precisión de redondeo (diferencia máxima 4.27e-14 grados). El encabezado de Li declara microgramos/gramo (equivalente ppm), código 3, y 4 Primary Analytical Metadata informa ICP-MS, paquete ME-ICP82b, ALS Vancouver. Los diez óxidos son XRF código 1, LOI por ignición código 2, Total calculado código 8. Hay nueve muestras primarias no presentes en el combinado; no implica independencia ni admisión automática.

| Muestra | Suma histórica sin agua % | LOI primaria % | Total primario % |
|---|---:|---:|---:|
| MAC-049 | 86.264 | 13.451 | 99.717 |
| MAC-050 | 89.243 | 8.146 | 97.388 |
| MAC-051 | 84.688 | 13.089 | 97.777 |
| MAC-052 | 93.077 | 4.381 | 97.455 |
| MAC-053 | 86.959 | 10.597 | 97.558 |

Las cinco exclusiones históricas tienen balance total informado dentro del intervalo 94–102, pero ese balance incorpora LOI y no es la misma magnitud que el umbral histórico de suma sin agua. Las cuatro primeras son brechas volcaniclásticas y la quinta mudstone tobácea según la hoja de muestras; todas Mioceno. El contraste de los diez óxidos primarios (incluyendo celdas b.d.l. no numéricas) con los totales históricos exige reconciliar redondeos, Fe y censura. Los 20 valores de Li son concordantes. La LOI explica buena parte del déficit; es evidencia para una política de QC específica por base analítica, no permiso para sumar LOI a cualquier fuente, normalizar óxidos o recuperar las cinco automáticamente. No se certifica equivalencia química de todos los predictores ni CRS explícito. Una eventual versión ampliada debe preservar mediciones crudas, registrar base/unidad/método, controlar comparabilidad y evaluar efecto sobre particiones y métricas. La fuente es la misma publicación que GEOROC 30009: nunca holdout independiente.

## Cotejo inicial de Mamani

Espejo local recibido: SHA-256 8aa9c04aa5ad3837ae70bc0e9f9c1e37b4012f0e293e47c1ffe855ee13c56d7a (coincide con huella histórica admitida por csv_reader.py), codificación cp1252, 1788 filas y 101 columnas, 707 valores Li no nulos. Combinado: 1779 filas Mamani y 706 valores Li no nulos; conserva las 101 columnas del espejo. Cruce por nombre y coordenadas a cinco decimales, incluyendo clave vacía histórica: 1779 claves distintas en ambas, todas reconciliadas. Ocho grupos repetidos explican reducción de nueve filas. Dos grupos son repeticiones idénticas (incluido un par de filas vacías por clave), seis contienen diferencias de valores o metadatos (DBF 03-11, ELR-N, LP199, P24-4, SJ25-2 y T20); siete registros removidos pertenecían a grupos con filas distintas. DBF 03-11 incluye dos Li 21.9 ppm con química/edad distintas. No afirmar que los siete son observaciones independientes ni que son errores analíticos: verificar por publicación, réplica y base de medición; resolver explícitamente diferencias, no eliminar por clave redondeada. El productor actual de deduplicación no es necesariamente equivalente a la regla histórica; revisar y probar el nuevo flujo de integración. La preparación posterior conserva 676 Mamani; 1073 exclusiones por objetivo faltante/no interpretable, 26 QC bajo mínimo, cuatro QC faltante/no interpretable. GEOROC: 134 QC bajo mínimo, tres sobre máximo, 105 faltantes/no interpretables. La regla de identidad por fuente debe coalescer Sample cuando source_sample está ausente; el espejo no está certificado como copia oficial de OASIS. Pendiente cotejo exhaustivo de valores campo por campo y de posibles duplicados entre fuentes.

La ejecución B11 de paridad determinística está verificada; B11 integral sigue abierto. B07 avanzado con evidencia primaria, pendiente política analítica y reconciliación completa. No se cambian configuraciones, datasets, código, modelos, workflows ni se autorizan fits en este commit documental.

### Intervención 1 — QC y censura analítica

Ver [revisión de base analítica](M1_QC_BASE_ANALITICA_20261129.md). El cotejo primario muestra nueve MgO b.d.l. registrados como cero en el combinado (siete retenidos, dos excluidos). Se añade diagnóstico reproducible sin admisión automática; pendiente ejecución local. Este requisito se aplica a todo futuro entrenamiento M1. No cambiar umbral ni recuperar filas hasta nueva política versionada.


## Intervención 3 — clasificación litológica candidata versionada

Commit 9fa6695: módulo preparation/rock_taxonomy.py (reported_lithology_v1), selección explícita y opt-in en clean_categories, diagnóstico lithology_review y 18 casos nuevos (15 parametrizados de clasificación, uno de aislamiento y dos de rechazo de políticas incompatibles). Las reglas históricas v1/v2 permanecen por defecto; no se modifica config/model_1.yaml ni FeatureSchema ni se conecta todavía la política al flujo activo de preparación/inferencia. La integración común y serialización del contrato están pendientes de consolidación. No se usa química, coordenadas, Li ni resultados del TEST para inferir tipos de roca. El candidato utiliza una tabla de rótulos revisados, normaliza mayúsculas, espacios y separadores, no infiere por substrings ni fusiona arbitrariamente etiquetas compuestas. Los rótulos ambiguos quedan other y los no informados unknown. Referencias de clasificación: British Geological Survey Rock Classification Scheme https://www.bgs.ac.uk/technologies/bgs-rock-classification-scheme/ ; USGS Lithologic classification https://apps.usgs.gov/thesaurus/thesaurus-full.php?thcode=4 ; USGS tuff https://volcanoes.usgs.gov/volcanic_ash/glossary/tuff.html ; USGS volcaniclastic https://volcanoes.usgs.gov/vsc/glossary/volcaniclastic.html ; BGS lamprophyre https://webapps.bgs.ac.uk/bgsrcs/rcs_details.cfm?code=LMPY . Los grupos del modelo no representan una taxonomía petrográfica oficial ni validan geológicamente cada muestra. Los tipos raros permanecen explícitos para evaluar soporte y codificación TRAIN-only, no se agrupan según el rendimiento TEST.

Evaluación descriptiva local de la función de clasificación sobre los archivos adjuntos (dataset.csv candidato y prepared histórico; cotejo de etiquetas normalizadas con candidate_rock_mapping.csv de auditoría B11): 3420 filas, 2744 GEOROC y 676 Mamani. GEOROC antes → candidato: volcanic 1681→1714; plutonic 321→356; pyroclastic 170→163; metamorphic 8→34; other 134→6; unknown 430→430; nuevos volcanic_fragmental 15, ultramafic 9, igneous_other 8, volcaniclastic 5, altered 2, sedimentary 2. En particular PYROXENITE, OLIVINE-HORNBLENDE (7) se clasificaba como pyroclastic por coincidencia de prefijo pyro; ahora ultramafic. Los 128 previously other que se mapean y esas 7 filas dan 135 cambios, todos GEOROC; Mamani no cambia (649 volcanic, 21 plutonic, 5 metamorphic, 1 other). Se conservan 7 filas ambiguas en cohorte total (hornblendite 3, breccia 2, quartzite 2); 430 ausentes. No se atribuye origen específico a brecha genérica ni se convierte quartzite ambiguo en metamórfico automáticamente. Los rótulos primarios tuffaceous mudstone y volcaniclastic breccia están previstos pero no se sustituyen los rótulos GEOROC por los de Macusani en esta ablación. Mapeo explícito no supone recuperación de campos nuevos ni mejora predictiva.

Validación focalizada y ejecución de diagnóstico integrado pendientes en Windows. El diagnóstico prepara el candidato con reglas actuales y compara la clasificación alternativa en una copia de la matriz, verificando misma identidad, esquema, Li, grupos y que solo Rock_type cambia. Exporta all_rows.csv, prepared_mapping.csv, prepared_summary.csv, report.json, manifest.json bajo results/model_1/diagnostics/lithology_review/audit_<id>. No ajusta encoders ni estimadores ni crea particiones. Ejecutar desde raíz:

```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m pytest tests/unit/data/test_model_1_category_cleaning.py tests/scientific/refinement/test_m1_lithology_review.py -q
python -m lithiumscope.model_1.diagnostics.lithology_review
```

Enviar carpeta nueva y carpeta source_overlap/audit_415008648a2b4f618ce255a974b56df2 ya generada. Luego revisar lectura CSV, consolidar política común QC/censura/identidad/litología, firma de preparación e inferencia y verificar consumidores. Mantener sin cambios histórico, candidato metadata-only y modelos activos. Sin entrenamientos, workflows ni promoción.


## Validación litológica e intervención 4: lectura CSV

3b9f34a: 20/20 pruebas aprobadas (3.40 s), audit_4e34d7b78c254d8c88892d63f794cd85, 6/6 comprobaciones, cuatro hashes verificados de los cinco archivos recibidos. Reporte SHA 1bb707055da5f4bb14e9c6ac82ce258ce151f9784c3b43c20539a375ec6f7e45. all_rows 4765 posiciones únicas; las tablas agregadas coinciden con el reporte y 3420 filas preparadas; 135 cambios solo GEOROC, 2983 rótulos mapeados, 430 ausentes, siete ambiguos (tres hornblendite, dos breccia, dos quartzite). Sin fits ni activación. La lectura candidata repite DtypeWarning en 14 columnas.

Revisión directa de los archivos adjuntos con pandas 2.2.3: dataset candidato 4765×131, 14 columnas en advertencia, 402 celdas Cs_icpms cambian de tipo numérico a texto entre lectura chunked y whole-file (382 en cohorte). Sin cambios de faltantes, conversión numérica de Cs idéntica; tres tokens <3 se conservan. El combinado congelado 4765×114 y espejo Mamani 1788×101 no presentan cambios de valores/dtypes entre ambos lectores en este entorno. No extrapolar los recuentos a pandas 3.0.6 sin ejecución local. La advertencia no demuestra por sí sola corrupción química. No basta silenciarla: se propone política explícita whole_file_v1 (low_memory=False), opt-in, sin alterar el default histórico. Mantiene codificación, delimitador, estructura, hash y semántica NA actuales; no certifica preservación léxica de IDs ni semántica NA específica de fuente. Usa más memoria que la inferencia por bloques; no cambiar lectura general de grandes exports GEOROC. El lector común y preparación M1 aceptan opción explícita; sin activación en configuración. Tres pruebas nuevas y diagnóstico csv_policy_review: compara ambas lecturas en congelado y candidato, matrices, objetivo, grupos, esquema, exclusiones, censura, faltantes, paridad inferencia y reproducción de referencia histórica, conserva avisos en consola e informe. No modifica dataset, cache ni ajusta modelos. Pendiente ejecución local y posterior consolidación de políticas y consumidores. Ejecutar:

```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m pytest tests/unit/data/test_csv_encoding.py tests/scientific/refinement/test_m1_csv_policy.py -q
python -m lithiumscope.model_1.diagnostics.csv_policy_review
```

Enviar results/model_1/diagnostics/csv_policy_review/audit_<id> y la carpeta source_overlap/audit_415008648a2b4f618ce255a974b56df2 aún pendiente. Sin nuevas campañas.


## Lectura CSV verificada y primera consolidación del contrato común

a5a928f: 4/4 pruebas aprobadas (3.36 s), audit_fc29f1ba701a480ca23c70929290171e, 21/21 comprobaciones, 3/3 hashes de artefactos verificados. Reporte SHA-256 85d576b9cd3c8aa478657ae7868b12f7f5b6ee9701dd2fec2fb01377df4eed2c. Perfil de congelado 114 campos sin diferencias; candidato 131 campos, exclusivamente Cs_icpms con 402 cambios de tipo object→str, cero cambios de representación textual y faltantes. Confirmación local pandas 3.0.6. Cero DtypeWarning en whole_file_v1, X/y/grupos, exclusiones, evidencia de censura, esquema y paridad determinística intactos; referencia histórica reproducida. No repetir diagnóstico. Los hashes del diagnóstico source_overlap siguen pendientes porque no se recibieron sus artefactos.

Primera fase de consolidación (d9bac64): contrato explícito m1_reported_metadata_v1 en preparation/policy.py. Vincula whole_file_v1 y reported_lithology_v1 en prepare_training_data mediante argumento opt-in; conserva la preparación versión 2 y registra el nombre de política en FeatureSchema. prepare_prediction_data resuelve la misma clasificación a partir del esquema. No activa configuración ni altera QC, censura, agrupación espacial o datasets. No utilizar para entrenar: research_only y bloqueo de construcción de preprocesador aprendido en build_preprocessor; esta guarda focalizada no certifica todos los consumidores. No incorpora cambios analíticos de Macusani, no recupera filas omitidas, no resuelve identidad física. La selección de CSV de inferencia a partir de archivos, serializadores específicos, restauración de modelos, EDA, cachés/firmas y demás consumidores deben auditarse antes de activación; el campo opcional nuevo del dataclass podría cambiar firmas o serializaciones incluso con valor None, revisar regresión y compatibilidad de artefactos históricos. La prueba roundtrip JSON directa del esquema no sustituye la verificación de persistencia real. No crear snapshots entrenables ni ajustar estimadores.

Diagnóstico preparation_policy_review: compara flujo real opt-in con candidato metadata-only de lectura estable, coteja matriz histórica y mapeo previamente revisado, exclusiones, censura, selección de lector, esquema y paridad de inferencia; 13 comprobaciones. Cinco pruebas focalizadas (incluidos casos parametrizados y guarda research-only). Validación de integración en entorno Windows pendiente. Ejecutar:

```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m pytest tests/scientific/refinement/test_m1_preparation_policy.py tests/scientific/refinement/test_m1_lithology_review.py tests/scientific/refinement/test_m1_csv_policy.py -q
python -m lithiumscope.model_1.diagnostics.preparation_policy_review
```

Enviar results/model_1/diagnostics/preparation_policy_review/audit_<id> y source_overlap/audit_415008648a2b4f618ce255a974b56df2. Siguiente fase: definir QC por base analítica y censura con evidencia por muestra, identidad/agrupación conservadora, verificación de consumidores y firmas; nueva identidad y autorización explícita antes de cualquier ajuste. No activar política, no workflows ni promoción.


## Consolidación fase 1 verificada; fase 2 candidata analítica

5dbe85b, audit_ba580edc6c4047539f80171b420e8c7d: 26 pruebas aprobadas (3.25 s), 13 comprobaciones, dos hashes verificados, informe SHA-256 17743055d6587188ac236df51595d5454bf8e4de177ba63dbf7cbec8be61e4e1. mapping.csv: 3420 posiciones únicas, 3420 correspondencias entre clasificación revisada y vinculada, 135 diferencias respecto de reglas v2. Paridad determinística de preparación e inferencia, esquema serializado directamente en JSON y lector estable aprobados. La guarda research-only sigue vigente. Recibidos además los cinco archivos de solapamiento: cuatro hashes verificados, 2986 enlaces, 13 omitidas, 417 pares, 279 con ambos preparados, nueve pares en distintos grupos. No se certifica independencia. No repetir ambas auditorías.

8e6bc63: segunda fase de consolidación, m1_reviewed_analytical_v1, opt-in y research-only. Se construye snapshot aislado y content-addressed bajo results/dataset_candidates/m1_analytical a partir de metadata-only sellado y Excel Macusani de hashes conocidos; se vuelve a ejecutar cruce analítico, exige correspondencia de identidad, base, Li/coordenadas, ausencia de conflictos y evidencia de censura. Siete campos de auditoría nuevos, incluyendo source_qc_effective_balance, base, total/LOI informados, MgO crudo histórico/primario y SHA del libro. Preserva 4765 filas, 131 campos previos salvo nueve MgO que cambian de cero a marcador bdl reconocido por parser v2; token primario b.d.l. preservado en campo de procedencia. Sin inventar límite, sustituir por cero ni normalizar óxidos. Valor histórico de SUM (no water) intacto. Predictor MgO queda faltante; Mg_Number también deja de representar cero medido. K_Mg_ratio ya era faltante por denominador cero. La nueva columna de balance es solo para QC, no predictor. Regla de balance inclusivo únicamente para las 11 muestras con todos los óxidos cuantificados y concordancia verificada; para nueve censuradas y demás fuentes conserva criterio histórico, sin certificarlo. Selección conservadora de tres de cinco exclusiones (MAC-051/052/053, posiciones 3749–3751, Li 2760/2890/3620 ppm), dos excluidas censuradas permanecen fuera hasta resolver límite/base. No cambiar umbral 94–102 ni usar magnitud Li para seleccionar; Li se verifica exclusivamente para identidad. Esta decisión es un diseño experimental, no aceptación científica definitiva, puede evaluarse posteriormente sensibilidad de las otras dos. Siete de nueve MgO restaurados pertenecen a cohorte histórica, dos a excluidas. Esperado 3423 filas, 33 predictores, sin pérdidas de filas ni cambios de grupos de filas comunes; no se crean folds. Inferencia recibe los valores crudos/markers del candidato, no busca muestras por nombre ni aplica reglas de recuperación retrospectiva a entradas nuevas sin evidencia. El modelo histórico no cambia y no se autoriza ningún ajuste.

Preparación exige snapshot verificable, contrato y hashes de insumos; guarda de preprocesador bloquea políticas research-only. Diagnóstico compara contra m1_reported_metadata_v1; 12 comprobaciones, siete pruebas nuevas, sin entrenamiento. La revisión de fuentes fuera de Macusani, censura sin evidencia primaria, agrupación por identidad/publicación, persistencia real de esquema y consumidores, firmas y autorización de entrenamiento continúan pendientes. Validación local integrada aún no ejecutada. No publicar candidato como release. Ejecutar:

```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m pytest tests/scientific/refinement/test_m1_analytical_policy.py tests/scientific/refinement/test_m1_preparation_policy.py tests/scientific/refinement/test_m1_analytical_balance.py -q
python -m lithiumscope.model_1.diagnostics.analytical_policy_review
```

Enviar carpeta de ejecución results/model_1/diagnostics/analytical_policy_review/audit_<id> y manifest.json del nuevo candidato, sin necesidad de enviar dataset.csv por ahora. Siguiente fase: independencia/grupos y consumidores. Sin workflows ni merge.


## Consolidación analítica verificada; agrupación conservadora candidata

5fd2a9f: 23 pruebas aprobadas y 12 comprobaciones; 4/4 hashes del diagnóstico audit_c77f33f581ea450aa366fefc784e387a. 3423 filas, 33 predictores, 244 grupos espaciales, tres recuperadas (3749–3751), ninguna retirada. Nueve MgO con bdl sin límite ni sustitución, siete retenidos; solo MgO y Mg_Number cambian entre filas comunes; paridad determinística. Ver M1_QC_BASE_ANALITICA_20261129.md. Manifiesto del snapshot y primary_decisions.json de su raíz todavía pendientes de recepción; diagnóstico recibido y verificado, no repetirlo. Dataset candidato según informe local: 157dac1f029576df2a803971fb6dd4d76dbb4d13ee8e3eb60666610af97b0736, SHA-256 093462406df09844711222144de8bb1c2d06fcc32f31957961d3246b5a7f5c82.

9f8e90c: política opt-in m1_grouped_analytical_v1, conserva toda preparación analítica anterior y añade spatial_cross_source_name_v1. Unión transitiva de grupos espaciales completos cuando existen nombres reportados coincidentes entre GEOROC y Mamani (normalizar espacios extremos, prefijo GEOROC s y mayúsculas; sin imputar nombres ausentes ni usar Li, química o resultados TEST). No elimina observaciones ni certifica identidad física; todas las coincidencias se consideran restricciones conservadoras para evitar separarlas, incluso cuando coordenadas o Li difieren. No modifica configuración, snapshot previo, grupos históricos ni artefactos entrenables. Research-only y guarda existente para impedir ajuste. Si no hay grupos espaciales completos, falla sin fallback aleatorio.

Cálculo descriptivo directo sobre candidato metadata-only, grupos históricos y tres nuevas posiciones en mismas celdas: 279 pares preparados, nueve cruzan grupos espaciales, 244→239 grupos y 157 filas cambian etiqueta de grupo (representante lexicográfico determinista), mayor grupo 294→400. No se usa el objetivo para definir vínculos. Siete nombres numéricos genéricos (1–7) aparecen dentro de una sola fuente en grupos distintos; no se fusionan automáticamente solo por nombre. La revisión de identidad por publicación, réplicas, aliases y muestras omitidas permanece abierta. Sensibilidad adicional con los códigos bibliográficos GEOROC: 110 códigos, 54 abarcan varios grupos después de unión por nombre; unión indiscriminada por código llevaría a 47 grupos, mayor componente 1584/3423. Es una prueba de estrés, no una partición aprobada ni holdout independiente; falta concordancia bibliográfica Mamani–GEOROC y protocolo específico por publicación/depósito. No adoptar unión masiva por publicación sin evaluar viabilidad y definir objetivo de generalización. El hecho de que grupos no crucen folds no garantiza independencia física ni bibliográfica.

Diagnóstico grouping_policy_review sobre el snapshot analítico exacto, diez comprobaciones, cinco nuevas pruebas (incluye invariancia a Li, orden, unión transitiva, fallo sin grupos y bloqueo research-only), dry-run GroupKFold 5×5 sin usar y ni persistir particiones entrenables, tamaños de folds y ausencia de intersección de grupos en el ensayo. Evidencia: group_mapping.csv, name_links.csv, publication_sensitivity.csv, report.json, manifest.json. Pending ejecución local. Siguiente intervención: inventario/verificación de consumidores, persistencia de esquema, firmas y cachés, rutas de entrenamiento/fine-tuning/inferencia/EDA, política de independencia por publicación y admisión de datos aún abierta. Mantener bloqueados fits hasta autorización expresa.

```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m pytest tests/scientific/data_quality/test_m1_identity_grouping.py tests/scientific/refinement/test_m1_analytical_policy.py tests/scientific/refinement/test_m1_preparation_policy.py -q
python -m lithiumscope.model_1.diagnostics.grouping_policy_review
```

Enviar carpeta results/model_1/diagnostics/grouping_policy_review/audit_<id> y manifest.json y primary_decisions.json de results/dataset_candidates/m1_analytical/157dac1f029576df2a803971fb6dd4d76dbb4d13ee8e3eb60666610af97b0736. No repetir diagnóstico analítico ni enviar archivos históricos.
