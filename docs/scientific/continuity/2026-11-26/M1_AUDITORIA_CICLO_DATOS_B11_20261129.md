# B11 — auditoría transversal del ciclo de datos M1

> **Actualización vigente (29/11/2026, Chile):** el usuario aprobó priorizar la [selección y reducción de datos M1](M1_SELECCION_REDUCCION_DATOS_20261129.md). B08 queda cerrado y su reapertura rechazada; no ejecutar instrucciones previas de adquisición, ni repetir campañas. Este documento conserva evidencia histórica y las correcciones verificadas; las propuestas de expansión inferiores ya no son la siguiente acción.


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


## Agrupación verificada y auditoría focalizada de consumidores

9ce5e22, audit_2e80f44c0045457e8b968738ace02661: 17/17 pruebas (2.49 s), 10/10 comprobaciones, cuatro hashes del diagnóstico cotejados con los cinco archivos recibidos; reporte SHA-256 2c0a07c81c36c3bd31621f0b0b773af0fd1227dcc74b627c4add59e98e4ca027. group_mapping.csv 3423 posiciones únicas, 244 grupos espaciales, 239 candidatos, 157 etiquetas modificadas, mayor grupo 294→400; 279/279 vínculos mantienen el mismo grupo candidato, ningún grupo espacial fragmentado. Sensibilidad bibliográfica 110 códigos, 54 multigrupo, 47 grupos hipotéticos y máximo 1584. Dry-run 5×5: TEST externo 685/685/685/684/684, internos 547–548, sin intersección de grupos según diagnóstico. No fits, particiones no persistidas, no certificación de independencia física/bibliográfica. Cierra verificación de esta política experimental, no su admisión. Falta manifiesto del snapshot analítico y su primary_decisions.json original, no confundir con archivos del diagnóstico.

d7aae96: revisión focalizada de consumidores. Defecto confirmado en training/preprocessing/variants.py: reconstruía FeatureSchema sin preparation_policy, perdiendo identidad y protección research-only. Corregido preservando campo opcional para todas las ablaciones. Guarda común research_guard.py aplicada a build_preprocessor, entrada de competencia (antes de RunContext/reanudación) y preflight; bloquea políticas research-only y hashes conocidos de los candidatos, incluso cuando se use esquema histórico. La entrada de competencia comprueba además declaración research-only/metadata_only del manifiesto vecino a dataset.csv para snapshots futuros. No es protección criptográfica contra archivos copiados y editados ni certificación de todos los consumidores; revisar otros puntos de entrada, especialmente generalization y experimentos que reconstruyen esquemas. No cambiar fuente activa/configuración, no lanzar entrenamientos. Diez casos focalizados nuevos (cinco variantes, esquema antiguo, dos hashes, manifiesto y preflight), pendientes ejecución local.

Inventario inicial por lectura directa: competition.py usa build_training_signature antes de preparar, reference_preflight.py y fine_tuning/preflight.py están vinculados a fuente congelada y evidencia fase 5; no reutilizar sus particiones/centros como resultados comparables de una cohorte nueva. core/execution/resume.py incluye hash de dataset, config científica y huellas de código; checkpoint_identity.py añade matrices, objetivo, grupos y particiones. Sin embargo, build_training_signature no recibe política opt-in, y experiments/generalization/prepared.py no persiste la política de preparación en payload; reconstruye por defecto. EDA pipeline usa frame y protocolo para firma y admite prepared explícito, pero no declara la política en su manifiesto; eda_cache.py no incluye la selección opt-in como argumento. save_model.py usa __dict__ para serializar esquema, winner_finalization.py usa vars(schema) y guarda objeto en bundle. El nuevo campo opcional None puede alterar nuevas firmas/metadatos respecto de versiones históricas, aunque los artefactos antiguos permanecen intactos. model_deserialization.py y prediction_data.py soportan el esquema histórico sin atributo mediante getattr; falta comprobar roundtrip real y otros constructores. Pendiente auditar configuración, firmas, persistencia, EDA y consumidores de inferencia desde archivo, experimentos y preprocesamiento fuera de competencia; no activar contrato ni afirmar compatibilidad integral. Próximo paso tras pruebas focalizadas: cerrar fronteras restantes y definir un plan de ablaciones comparables con particiones predeclaradas, presupuesto reducido y métricas antes de nuevo ajuste. No extender auditorías sin impacto ni considerar una mejora de RMSE demostrada.

```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m pytest tests/scientific/data_quality/test_m1_policy_consumers.py tests/scientific/data_quality/test_m1_identity_grouping.py tests/scientific/refinement/test_m1_preparation_policy.py -q
```
No repetir diagnósticos de preparación. Enviar consola y manifiesto y primary_decisions.json originales de results/dataset_candidates/m1_analytical/157dac1f029576df2a803971fb6dd4d76dbb4d13ee8e3eb60666610af97b0736. Sin workflows ni fits.


## Consumidores: primera frontera verificada y aislamiento de matrices experimentales

143fd50: 20/20 pruebas aprobadas en 3.00 s (consumidores, agrupación y preparación). Recibidos manifiesto y decisiones originales del snapshot analítico: identidad canónica recalculada coincide con 157dac1f029576df2a803971fb6dd4d76dbb4d13ee8e3eb60666610af97b0736; decisiones SHA 11cec004b6093161b7272b198bab15d8856145306d17fb9433dbdf534977ca39 verificado; manifiesto SHA e5323d56c34cbeb52f92f6d67208db0fb95a216034ca73b4489b693058f3c7c6. 20 decisiones únicas, 9 censuras, 3 recuperaciones, 2 exclusiones. CSV candidato no recibido; hash declarado coincide con diagnóstico local. Evidencia documental completa.

8f841ac: segunda frontera focalizada: prepared.py bloquea fuentes research-only antes de preparar/guardar y bloquea snapshots M1 con hash/política experimental al cargar; EDA explícito de investigación añade política a firma y manifiesto y no se indexa en caché ordinaria; lectura CSV de inferencia individual resuelve política del esquema, conserva Excel y esquema histórico. Se añade guarda para EDA ordinario sin política explícita, limitada a M1. No activar configuración ni entrenar. Siete nuevas pruebas: fronteras de preparación/guardado/cache, roundtrip real Joblib y JSON de esquema sin estimador, tres casos lector de inferencia. Pendientes ejecución local y regresión histórica. El consumidor de inferencia integrada, otras reconstrucciones de esquema, firma específica de campaña y verificación integral siguen pendientes; no afirmar que todos los consumidores están certificados. No se reutilizan firmas históricas ni se cambia su formato para habilitar una campaña nueva. La huella de código puede invalidar cachés futuras; conservar históricos intactos.

## Diseño propuesto para la primera evaluación de rendimiento (no implementada ni autorizada)

Objetivo: cuantificar ganancia incremental antes de invertir en Optuna. Comparación exploratoria, no holdout independiente ni demostración de superioridad académica. Dos algoritmos prioritarios RF y HGB, parámetros fijos predeclarados, mismos cinco folds externos construidos con agrupación conservadora de la cohorte común histórica de 3420; no elegir hiperparámetros por métricas de esos TEST. Cuatro brazos: A congelado histórico, B metadatos restaurados con clasificación histórica, C lectura estable y clasificación explícita, D corrección analítica y tres nuevas filas únicamente cuando pertenecen a grupos TRAIN. Todos evalúan exactamente las mismas 3420 filas originales con mismos folds, mismo target y mismas columnas. Las tres filas añadidas no entran a TEST de comparación principal y nunca se ajustan si pertenecen a un grupo TEST. Reportar su evaluación por separado cuando corresponda, sin seleccionar con ella. Agrupación conservadora aplicada a todos los brazos para aislar efectos de datos de cambio de partición; no comparar números directamente con fase 6 de otros folds. Preprocesamiento aprendido solo TRAIN, sin sintéticos, sin tuning, sin final fit, sin promoción. Presupuesto inicial 2 familias × 4 brazos × 5 folds = 40 fits de desarrollo tras autorización explícita. Métricas RMSE OOF global, RMSE medio por fold, MAE, R², RMSE por grupo y cola alta, y cobertura fuera de soporte; incluir predicciones por fila, cambios pareados, tiempos y memoria. Si Macusani queda íntegramente en TEST, recuperar tres filas del mismo grupo no da ejemplos de esa zona a TRAIN; ampliación independiente de datos de alto Li es prioridad posterior. Evitar interpretar una reducción de RMSE como efecto garantizado. Separar comparación académica con protocolo y cohorte equivalentes, cuando disponibles. La referencia académica 5.361 ppm no es directamente comparable con validación espacial.

Antes de campaña: pruebas focalizadas y regresión, cerrar ruta de consumidores específica de la campaña con firma de insumos/políticas/grupos/particiones/algoritmos/parámetros/entorno y guarda de autorización explícita; revisión pendiente de independencia por publicación y muestras ambiguas, sin equiparar nombre con identidad física. No usar preflight/centros congelados fase 5/6 como evidencia del candidato. Esta propuesta no autoriza ejecución; siguiente decisión del usuario tras pruebas.

```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m pytest tests/scientific/data_quality/test_m1_policy_persistence.py tests/scientific/data_quality/test_m1_policy_consumers.py tests/regression/historical/test_model_deserialization.py -q
```

Solo consola; no repetir auditorías ni pedir archivos anteriores.


## Segunda frontera verificada y predeclaración de campaña pareada

7cc1720: 24/24 pruebas aprobadas en 3.71 s (consumidores, persistencia y deserialización histórica). Se cierra la validación focalizada de las fronteras implementadas; no equivale a auditoría exhaustiva de toda configuración ni a certificación de independencia física/bibliográfica. No repetir diagnósticos de preparación ni solicitar evidencia anterior.

f966ed3: implementación no-fitting de experiments/model_1/studies/refinement/paired_plan.py y cinco pruebas focalizadas. Verifica fuentes selladas exactas y reproducción de referencia histórica, prepara cuatro brazos A congelado, B metadatos, C clasificación y CSV estable, D candidato analítico con agrupación conservadora. Exige mismas 3420 posiciones originales, mismos targets y 33 predictores, tres nuevas filas 3749–3751, cambios A→B y B→C solo Rock_type, C→D entre comunes solo MgO/Mg_Number. D agrupa en 239 grupos y no fragmenta grupos históricos. Cinco folds GroupKFold sobre las posiciones comunes y etiquetas de D, sin utilizar Li ni métricas para asignar. Las tres filas adicionales de D se asignan a TRAIN o reserva según grupo completo; nunca entran al TEST principal. Cada fila común y adicional queda reservada exactamente una vez. Se separa el efecto de datos del cambio de agrupación; no comparar directamente con fases históricas de folds distintos.

Presupuesto predeclarado 40 ajustes (RF 350 árboles, HGB 350 iteraciones sin early stopping, semilla 42, hiperparámetros fijos, presupuesto cuatro hilos, target identity y preprocesamiento stable_v1 TRAIN-only), sin Optuna, sintetización, ajuste final, selección por TEST o promoción. Métricas: RMSE OOF global, RMSE promedio por fold, MAE, R², RMSE por grupo y MAE de Li >=100 ppm (umbral descriptivo fijo, no selección). Se mantienen análisis de soporte y resultados adicionales como obligaciones de la futura ejecución. El plan contiene huellas de matrices, objetivo, grupos, insumos, configuración, código, entorno, esquemas y particiones, plan_id de JSON canónico y manifiesto de hashes. Se materializa únicamente bajo results/model_1/diagnostics/paired_ablation_plan, no en rutas entrenables. La implementación no crea estimadores ni habilita guardas research-only. Parámetros y umbral son decisiones de diseño propuestas, deben revisarse antes de autorizar. La ejecución efectiva, validación de identidad al arrancar, registro de recursos/predicciones y autorización siguen pendientes. No usar los 40 fits para declarar superioridad frente al RMSE académico 5.361 ppm ni independencia externa. El objetivo inmediato es medir el impacto incremental, antes de más búsqueda de hiperparámetros o ampliación de datos.

```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m pytest tests/scientific/experiments/test_m1_paired_plan.py -q
python -m lithiumscope.experiments.model_1.studies.refinement.paired_plan
```

Enviar la consola y tres archivos plan.json, report.json y manifest.json de la carpeta indicada por el diagnóstico. No ejecutar entrenamientos, workflows ni merge.


## Plan pareado verificado y ejecutor aislado pendiente de autorización

92242db: cinco pruebas aprobadas (2.91 s). Plan plan_c6272244ce8346e59e9fc86e227a9019, identidad canónica recalculada 776a70d6033d2a62bcebd4ca248e0387e4f0fd9df41bcf34d91b61b82ab25f67. Dos hashes de artefactos verificados: plan.json 696e47414e55787e047e60e54810bf986c2a5eb99f60e0239d600af42d7e4dbd, report.json c359ff2e8f36ddaa0fdae984ac3c8c5cd55ee20bef829953ba240b7cd7f0d1e3. Cotejo externo de todas las particiones con group_mapping.csv previo: 3420 posiciones TEST exactamente una vez, cinco TRAIN 2736 y TEST 684, 0 intersecciones de grupos incluso con las tres filas adicionales de D. Las posiciones 3749–3751 entran a TRAIN solo en folds 1–4 y se reservan en fold 5. Grupos TEST 43,48,48,50,50. DtypeWarning del brazo B esperado (lector histórico); no implica cambio de valores de predictores. No se requiere repetir el plan ni enviar nuevamente los archivos.

596859e: paired_contract.py verifica manifiesto, identidad aprobada del plan, hashes, código y entorno originales, reconstrucción de matrices, objetivos, grupos, esquemas y particiones; rechaza divergencias. paired_execution.py por defecto realiza preflight sin ajustes ni escritura de resultados; ejecución real exige --execute y --authorize-plan con identidad exacta, no habilitar hasta autorización expresa del usuario. Se mantiene research-only y guardas de los consumidores ordinarios. El ejecutor de desarrollo aislado emplea los mismos componentes stable_v1 (imputador mediana con keep_empty_features y ExplicitCategoryEncoder) y RF/HGB de sklearn con parámetros del plan. La composición explícita está limitada al estudio, no elimina preparation_policy ni modifica fábrica ordinaria. Cuatro hilos, secuencial, sin Optuna ni ajuste final, monitorización de recursos (no límite duro RAM). Evidencias por fila, predicciones y tiempos persistidos por ajuste, métricas OOF, promedio folds, grupo, cola alta, deltas pareados, soporte descriptivo TRAIN, reservas adicionales separadas. Reporte de estado parcial ante interrupción/error, manifiesto de archivos; sin reanudación automática. Firma del ejecutor adicional al plan, sin alterar huella científica original de preparación. El plan no representa una autorización. Diez pruebas focalizadas nuevas (incluyen mocks sin ajustar estimadores, comprobación de componentes, verificación de plan, aislamiento y evidencia OOF). No ejecutadas aún en Windows. No se ha medido RMSE nuevo ni certificado independencia bibliográfica.

Validar desde raíz (no entrena):
```cmd
git pull --ff-only
set "PYTHONPATH=%CD%\src;%CD%"
python -m pytest tests/scientific/experiments/test_m1_paired_execution_contract.py tests/scientific/experiments/test_m1_paired_plan.py -q
python -m lithiumscope.experiments.model_1.studies.refinement.paired_execution --plan "%CD%\results\model_1\diagnostics\paired_ablation_plan\plan_c6272244ce8346e59e9fc86e227a9019"
```
Enviar solo consola. Tras preflight y autorización explícita, proporcionar comando de campaña de 40 fits de desarrollo. Mantener fuera de producción, no workflows ni merge.

### Corrección de ubicación de pruebas de campaña

93aa166: pytest detuvo colección antes de ejecutar pruebas por ruta no canónica tests/scientific/refinement/paired_study/test_execution_contract.py (cinco componentes; se requieren cuatro). Se trasladan pruebas de plan y ejecución a tests/scientific/experiments/test_m1_paired_plan.py y test_m1_paired_execution_contract.py, respectivamente. refinement tenía 21 módulos; ahora 20, experiments pasa de 18 a 20. Se actualizan referencias de comandos y scopes m1/training. No se cambia código científico, configuración, plan ni guardas; no se ejecutó preflight ni ajuste. Pendiente validar 15 pruebas y preflight sin fits.


## Preflight del ejecutor aprobado

7d4b292: validación local satisfactoria según consola recibida: 15/15 pruebas en 2.90 s y execution_preflight_passed. Plan 776a70d6033d2a62bcebd4ca248e0387e4f0fd9df41bcf34d91b61b82ab25f67; firma del ejecutor ba9426104987356f54e6681bc4dca1c10f43b2c98cad9719589a22846f0d8b19. Cuatro matrices reconstruidas, 3420 filas comunes, 3423 analíticas, 239 grupos del candidato. DtypeWarning histórico del brazo B esperado. 40 ajustes previstos, cero ejecutados, sin admisión ni cambios de producción. No hace falta repetir plan o preflight ni enviar archivos adicionales. Pendiente autorización expresa del usuario para ejecutar exclusivamente la campaña de desarrollo pareada RF/HGB. No autorizar entrenamiento ordinario, ajuste final, Optuna, promoción ni workflows. La independencia bibliográfica y física sigue sin certificarse.


## Autorización de campaña de desarrollo

Usuario autorizó continuar después del preflight aprobado. Autorización limitada a 40 ajustes de desarrollo RF/HGB del plan 776a70d6033d2a62bcebd4ca248e0387e4f0fd9df41bcf34d91b61b82ab25f67, firma preflight ba9426104987356f54e6681bc4dca1c10f43b2c98cad9719589a22846f0d8b19. Ejecución local mediante paired_execution --execute --authorize-plan con identidad exacta; sin ajustes ordinarios, Optuna, final fit, promoción, workflows o merge. Cero ajustes ejecutados al registrar autorización; resultados pendientes. No se modifica código científico ni plan.


## Campaña pareada: resultados verificados (30-11-2026)

Run local run_af83dbd5b26c44ea8ebd8ab6d8c6f904, commit 119a945, plan 776a70d6033d2a62bcebd4ca248e0387e4f0fd9df41bcf34d91b61b82ab25f67, firma ba9426104987356f54e6681bc4dca1c10f43b2c98cad9719589a22846f0d8b19. Estado complete, 40/40 fits; ZIP recibido, 10/10 hashes de manifiesto verificados, identidad canónica del plan reproducida, 27360 predicciones OOF comunes (3420 por brazo/familia) y seis reservadas extra; sin duplicación, mismos objetivos/grupos/folds por fila, ningún grupo candidato compartido entre TRAIN/TEST, incluidas extras, cotejado con group_mapping.csv previo. Recalculados RMSE global, MAE, R² y promedio RMSE fold de las ocho combinaciones. Predicciones SHA-256 932624d2dcf7ba669c7262598769993ee735bff21d13fbf3ea4eeae026a58efb; summary SHA-256 ff59702de0592fd8c886ade4afda23c9d0c99c8ed1b2dc6434b2a4a9c9de7ea9. Evidencias locales preservadas, no se suben datos ni predicciones.

| Familia | Brazo | RMSE global | MAE | R² | RMSE medio fold | MAE Li>=100 |
|---|---|---:|---:|---:|---:|---:|
| RF | A | 75.353906 | 12.508429 | .787320 | 54.833808 | 231.129472 |
| RF | B | 75.988835 | 12.649678 | .783721 | 55.650890 | 235.635185 |
| RF | C | 75.522281 | 12.501682 | .786368 | 54.993087 | 230.636646 |
| RF | D | 80.597004 | 12.844661 | .756694 | 57.519001 | 243.067701 |
| HGB | A | 119.379963 | 21.829781 | .466200 | 92.849890 | 364.196475 |
| HGB | B | 117.406934 | 21.331689 | .483699 | 90.320055 | 354.677376 |
| HGB | C | 117.663698 | 21.321070 | .481438 | 90.581801 | 352.966482 |
| HGB | D | 124.629678 | 21.968833 | .418220 | 95.375743 | 386.866537 |

RF A mejor RMSE/R², C MAE marginalmente mejor (-0.006747 ppm vs A) y MAE alto ligeramente inferior. HGB B mejora RMSE 1.973028 ppm sobre A; C mejora MAE 0.508711 ppm sobre A. D empeora RMSE frente a A 6.96% RF y 4.40% HGB; no aislar efecto de censura vs tres recuperaciones porque D los combina. No revertir corrección de procedencia para seleccionar por TEST. HGB registra 154–170 negativos; RF cero. En RF A 89/3420 observaciones Li>=100 concentran 92.50% SSE; dos grupos g_151_218 (25 filas, 78.94%) y g_151_219 (48 filas, 15.96%) concentran 94.89%; en D 95.89%. Folds 3+5 representan 96.44% SSE RF A. Las tres extras de D, reservadas fold 5, Li 2760/2890/3620 ppm, RF predice 1290.75/2177.87/1632.74; HGB 1202.75/1546.10/435.64. No incorporadas a métrica común. Baseline media TRAIN-only descriptiva recalculada RF A RMSE 163.81, D 163.98. Monitor 118.469 s (RF ajustes/predicción/soporte 89.184 s, HGB 24.828 s), 58 muestras, pico RSS 322904064 bytes, RAM sistema 52.9%, sin señales de saturación ni avisos. No estimar significancia ni superioridad fuera de este diseño.

### Limitación determinante del protocolo
Cotejado dataset metadata-only de hash conocido con predicciones: publicación Macusani [30009], 15 filas comunes, 12 g_151_218 fold 5 y tres g_152_218 fold 4 (3745,3746 y 3736). Tres adicionales g_151_218 fold 5. Celdas adyacentes dividen el mismo depósito: 3744 y 3745 tienen coordenadas a ~0.27 km. Fold 5 contiene en TRAIN Li hasta 3230 ppm (3746), misma publicación; por ello no representa depósito desconocido. La afirmación anterior de generalización a toda esa región debe corregirse: se reservó un grupo, no un depósito. No equiparar menor RMSE que fase 6 con ganancia de tratamiento: particiones diferentes; no equiparar tampoco con RMSE académico 5.361 ppm. No seleccionar configuración definitiva ni promover.

### Próxima decisión propuesta
Cerrar esta campaña como evidencia de desarrollo (no repetir). Priorizar RF, mantener C como candidato científicamente defendible sin declararlo ganador; conservar D como evidencia y diseño, separar corrección censura y ampliación en futuros brazos si procede. B08: ampliación dirigida con fuentes primarias independientes de alto Li, depósitos distintos de Macusani/San Rafael, roca total, unidades/métodos, coordenadas, procedencia y descarte de solapamientos. No admitir automáticamente ni evaluar selección contra TEST histórico. Definir agrupación por depósito y publicación conocida, incluyendo unión de las dos celdas Macusani, y evaluar holdout de depósito (no union indiscriminada de los 110 códigos); comparar sobre misma cohorte y particiones predeclaradas. En paralelo reconstruir comparación académica con cohorte/protocolo/métrica equivalentes para evaluar objetivo del usuario. Solo después fijar un nuevo plan de optimización RF (HGB secundario, transformaciones no negativas y tratamientos de cola TRAIN-only), con nueva autorización. No hay nuevas adquisiciones, fits, cambios de configuración, promoción ni workflows en este commit.
