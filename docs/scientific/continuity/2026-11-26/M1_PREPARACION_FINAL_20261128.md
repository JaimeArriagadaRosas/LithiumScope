# M1 — preparación y tratamiento final de datos (28/11/2026)

Plan de seis etapas aprobado por el usuario tras la validación local del EDA.
Implementación publicada; ejecución local y evaluación predictiva pendientes.
No se modifica el combinado congelado, ni M2, main o modelos productivos.

## Flujo operativo

`5 > 2 > 1` ejecuta exclusivamente la nueva preparación M1, no la antigua
campaña de doce brazos genéricos. M2 conserva su ruta anterior. La ejecución
no adquiere fuentes, no reejecuta EDA y no entrena predictores.

1. Verifica el checkpoint EDA 28/11 11:31 UTC y su inventario 11:32 UTC.
   Identidad canónica SHA256 94e78b2662b002184bcfd550be0aacc522f5eec73283d0c12f75be29599bcc94.
   Inventario SHA256 cbed2c7bccc8239ea22ef643f1f066b0e928922fbb4a4597fd0dcc859eae561d.
   Comprueba hashes, configuración, perfiles originales, evidencia histórica,
   snapshot determinista y protocolo de folds. Se resuelven rutas a partir de
   los IDs de ejecución y directorios configurados, no rutas absolutas ajenas.
   Si falta el checkpoint canónico, bloquear; no sustituir por otra ejecución.
2. Aplica decisiones de fuente aprobadas, condicionadas a evidencia íntegra:
   Chen, Meixner y Fernández-Turiel retiradas del EDA activo con ficha histórica;
   Andean Arc restringida a recuperación, Granite/Rhyolite a reconciliación,
   Macusani a cuarentena y diagnóstico de identidad. El retiro se registra en
   results/model_1/source_catalog/retired; no borra originales ni perfiles.
   Repetir preparación no duplica el retiro y un reapertura explícita no se
   revierte por esta aprobación. Si una fuente falta o su evidencia cambia,
   informar bloqueo y preservar las demás decisiones.
3. Reconciliar el antiguo inventario GEOROC (2998 y 8234) con los perfiles
   actuales (2801 y 7996), utilizando claves de comparación de muestra, archivo,
   coordenadas y Li. Las coincidencias de claves no certifican identidad ni
   la causa de las diferencias; el Li solo se usa en esta comparación
   retrospectiva y no en la recuperación de mediciones ni en inferencia.
   Revisar seis andinas y 69 félsicas altas según el cribado verificado, con
   soporte químico exclusivamente TRAIN, grupos y publicaciones conocidas
   de evaluación bloqueados como diagnóstico. Métodos y CRS no certificados.
   No admitir filas por ausencia de alertas.
4. Recuperación: buscar correspondencias sin Li por nombre explícito,
   coordenadas nominales y al menos cinco campos químicos concordantes.
   Excluir hierro de la comparación por diferencias de base. Rechazar enlaces
   ambiguos o reutilizados; comprobar las tres particiones Andean verificadas
   y, para exclusiones QC identificadas, originales históricos con cadena de
   hashes de ensamblaje e ingestión disponible. Las coincidencias son
   propuestas, no certificación. Extraer únicamente valores originales
   numéricos con wt% explícito, no sustituciones de censura ni conversiones
   de Fe. No imputar QC ni modificar el objetivo. Registrar referencias de
   pie resueltas, conflictos de mediciones, 109 exclusiones QC y estado de
   revisión. Las 76 sin óxidos no se dan por recuperadas. Macusani se revisa
   por identidad, no se incorpora. Falta de evidencia de hierro/base
   anhidra/método requiere revisión científica posterior.
5. Preparar cuatro contratos aislados en los 5 folds exteriores y 25
   interiores, conservando exactamente la identidad de folds EDA. Esperados
   30 particiones y 120 verificaciones, no ajustes de predictores. El
   control tiene 33 variables; sin categorías 28; ILR sustituye los diez
   óxidos por nueve balances (32 variables, manteniendo derivadas para
   aislar efecto); indicadores de ausencia de química: cantidad variable
   calculada en TRAIN. ILR usa base Helmert ortonormal fija, mediana de
   positivos TRAIN para ausencias y mitad del menor positivo TRAIN para
   ceros, hipótesis experimental (no límite de detección certificado).
   No usar esta representación para QC. Los indicadores solo se crean
   para campos químicos con ausencia variable en TRAIN, no duplicar
   máscara TabNet existente. Se transforma la partición reservada con
   contrato fijo, sin etiquetas reservadas, para comprobar esquema y
   paridad por fila. Se guardan contratos, identidad y hash de matrices
   reproducibles a partir del snapshot, no duplicaciones completas.
6. Exportar informe de preparación, manifiesto SHA256, decisiones, variantes,
   particiones, cobertura por banda/grupo/fuente y diagnóstico de candidatas.
   Un bloqueo de fuente o variante deja estado parcial. Un control o
   protocolo canónico incompatible bloquea preparación. Aprobaciones de
   fuentes no equivalen a aprobación de modelos. Cero filas nuevas
   admitidas, cero ajustes, sin autorización de evaluación automática.

## Evidencias y continuación

Directorio `results/model_1/final_data_preparation/preparation_*/`:
- manifest.json, source_decisions.json, treatment_decisions.json.
- georoc_reconciliation.csv, georoc_membership_differences.csv,
  georoc_review_candidates.csv, candidate_fold_preflight.csv,
  candidate_fold_summary.csv (si hay candidatas).
- recovery_identity_links.csv, publication_recovery_review.csv,
  historical_original_review.csv, oxide_recovery_review.csv,
  qc_recovery_disposition.csv, macusani_identity_review.csv.
- treatments.csv, transform_contracts.json, partitions.json,
  train_concentration_coverage.csv.

Informe de menú en results/eda_verification/eda_verification_*.json.
Ejecutar tras git pull --ff-only: 5 > 3 > 1 (validación software pendiente)
y 5 > 2 > 1 (preparación final). Entregar consola, informe y carpeta de
evidencias; conservar datos originales locales. No ejecutar aún 5 > 3 > 3:
sus rutas históricas general/focalizada no consumen todavía estos contratos.
La evaluación predictiva se adaptará al informe aprobado y a la referencia
congelada, sin repetir campañas descartadas. Variantes de recuperación,
expansión y combinación quedan bloqueadas hasta revisar las mediciones,
metadatos, identidad y resultados de los brazos individuales. La
recuperación espacial 4B no se ejecuta en esta etapa. No hay nueva
promoción, ni se afirma mejora de RMSE o generalización.

## Validación de código

Se incorporan pruebas focalizadas de retiros/reapertura, identidad sin
Li, ortonormalidad e invariancia de ILR, indicadores TRAIN, ablación,
despacho de menú y particiones externas/internas. Las pruebas no han
sido ejecutadas contra el clon local; verificar suite y resultados reales.
Todos los commits de esta intervención incluyen [skip ci].


## Validación local posterior y corrección (28/11, 12:01–12:13 UTC)

Commit probado 76069a3a7f2875aab45d43be21dad60fce48a96f.
Ejecución de suite 20261128T120137Z_93730df54b214f699ead8d9323553997:
1313 casos, 1310 aprobados, cero fallos, cero errores, tres omisiones,
300/300 módulos, 8/8 comprobaciones, cobertura de líneas 57.47%.
Pytest 0, validación integral 10 (incompleta por omisiones), Git limpio.
Criterios con pruebas asociadas aprobadas 161/166; cinco con evidencia
incompleta. Omisiones: dos pruebas de artefactos históricos locales
ausentes y una de la extensión provisional M2 de 783 observaciones.
Datos de consola aportados por el usuario; XML/summary no adjuntados
en este punto de control. No interpretar como cierre científico.

Preparación bloqueada en etapa 1, informe
eda_verification_20261128T121341_88fefb14.json, sin ajustes.
La creación en frío del snapshot M1 importaba prepare_training_data
desde model_1.pipeline después de la reubicación del propietario.
Corregido al módulo canónico model_1.preparation.training_data.
Prueba de regresión de creación real, persistencia, reutilización
y correspondencia de folds con datos sintéticos. Aún pendiente ejecutar
esta nueva prueba en el clon local. No se ejecutaron retiros en la
preparación bloqueada ni se modificó la cohorte.

Consola de validación reorganizada en cinco bloques: resultado general,
integridad, cobertura y criterios, incidencias, evidencias. Agrupa las
omisiones por motivo y distingue pytest de la política de validación.
La tabla completa de responsabilidades, nombres de pruebas omitidas,
tiempos y rutas por comprobación permanece en los informes/logs.
Sin cambios a la política de salida ni reducción de la suite.

Actualizar con git pull --ff-only y ejecutar primero 5 > 2 > 1 para
obtener el resultado real de preparación. Después ejecutar 5 > 3 > 1
para revalidar las correcciones. No repetir EDA ni iniciar 5 > 3 > 3.


## Preparación local y revisión de linaje legado — 28/11, 12:37 UTC

Commit ejecutado 7f6fbb555d062bd980a583718380d8d60d999473.
Suite 20261128T123002Z_a597e295fabf497ea0cd62a421390fcd: 1315 casos,
1312 aprobados, 3 omisiones conocidas, 0 fallos/errores, 300 módulos,
8/8 comprobaciones, cobertura 57.55%, pytest 0 y validación 10.
Evidencia de consola, no XML adjunto para este punto de control.

Preparación preparation_20261128T123705_196730Z_ac7855c5, manifiesto
bf768d1e225d11abd39aade018eaf3f49225c6c29cfe463ec1796c3c285aa47c:
3420 filas, 244 grupos, 30 particiones, 120/120 contratos, 0 fits,
0 filas admitidas. Chen, Meixner y Fernández-Turiel retiradas localmente.
Control 33, sin categorías 28, ILR 32, indicadores 45–48 predictores.
Estado parcial exclusivamente por historical_originals. Las 75 candidatas
GEOROC ya fueron estudiadas históricamente: seis andinas de baja
concentración con soporte químico; 69 félsicas altas sin soporte en
las 30 particiones. No repetir la transferencia masiva. Cero propuestas
de recuperación en esta primera ejecución; no equivale a irrecuperabilidad.

El usuario adjunta source_merge_audit.json, SHA256
9e583d4cc6f7e8add60e85d8274526aa04f34a0ff7a60670539ec54f7d49e8a8.
Registro histórico sin combined_sha256, harmonized_sha256 ni base_sha256:
23910 registros GEOROC leídos, 2999 conservados; combinado 4787 antes
de deduplicar y 4765 después. No reconstruir ni sobrescribir el combinado
con el deduplicador moderno, cuya política es distinta.

Compatibilidad de revisión: solo para ese registro exacto, consultar
el manifiesto archivado de recuperación cruda
20261126T162820_54d9553f (3911c5b0abd24a7fda6b8cf7d47cb88242b1d370525cc2d45e3795c6f8102730)
y verificar sus archivos y vínculo con la fuente congelada. El inventario
archivado registró GEOROC_Andean_Arc_LithiumScope.csv con SHA256 observado
40ee961450b55f708909e5f90ba3bbb686255d3595a16507fb7d09b66c5d104e
pero estado raw_hash_unverified. Si los bytes locales coinciden, revisar
solo las exclusiones QC pertinentes; distinguir identidad de bytes
archivados y procedencia de ensamblaje no certificada. No sustituir
hashes faltantes por hashes actuales ni certificar una cadena inexistente.
Cualquier registro moderno parcial o incompatible debe bloquearse.
La normalización de nombres se comparte con el cribado histórico;
se mantienen coordenadas redondeadas a cinco decimales, al menos cinco
mediciones concordantes, unicidad y prohibición de usar Li en el enlace.
Ninguna propuesta altera el dataset ni se aprueba para entrenamiento.

El estado reviewed_unverified_lineage conserva la preparación parcial
hasta decidir científicamente si cerrar la recuperación sin incorporación.
La consola muestra motivos de bloqueos y enlaces/propuestas históricos.
Ejecutar 5 > 2 > 1 tras actualizar; no repetir EDA ni ejecutar evaluación
5 > 3 > 3. Las dos nuevas pruebas y la recuperación real están pendientes
de validación local; no se ha entrenado ni promovido ningún modelo.


## Cierre operativo de preparación — 28/11, 12:44 UTC

Commit local 56f5334c2eb24064630ba9080d4a01e0fd32d5bc, ejecución
preparation_20261128T124459_687884Z_45f50894, informe
eda_verification_20261128T124509_0ba5e295.json. Manifiesto SHA256
b0c0492c6fc75274e7f2a0faa7de5364a9defc2bf3db46859cb8d6f43957040d.
Se contrastaron los bytes del manifiesto con el informe adjunto y los
17/17 hashes de artefactos del ZIP: todos coinciden. Los 120 contratos
están listos, en 30 particiones; no hay solapamiento de posiciones
TRAIN/TEST exterior ni TRAIN/validación interior con TEST exterior
en partitions.json. No se recalcularon matrices desde el snapshot
local (no adjunto). Cohorte y protocolo congelados sin cambios.

Recuperación Andean: 2740 aristas, 2734 únicas y seis ambiguas
correspondientes a tres filas históricas, excluidas de la propuesta.
10–21 campos químicos compartidos por arista, mediana 21. Ningún
enlace utiliza Li. 2734 registros con referencia resuelta, 110 IDs
bibliográficos individuales distintos, 111 combinaciones distintas
de IDs. Todos siguen identity_review_required: no son 2734 estudios,
ni identidad certificada, ni predictores autorizados. 104 de las 109
exclusiones por QC faltante tienen referencia propuesta, incluidas
las 33 con nueve óxidos; el resto de los registros bibliográficos
no se presume miembro de la cohorte preparada sin cruzar el snapshot.
Preservar como tabla lateral, auditar solapamiento bibliográfico
por fold con identidades del snapshot, sin cambiar folds o incorporar
publicación como predictor. No asumir independencia por falta de
referencia. Macusani permanece en cuarentena; cero aristas bajo el
criterio estricto no demuestra ausencia de duplicación.

El CSV histórico se pudo revisar con SHA256 observado coincidente;
33/33 exclusiones parcialmente medidas tienen enlace único, cero
mediciones propuestas en originales o precompilados. Quedan excluidas
las 25 sin SiO2, seis sin P2O5, una sin MnO y una sin Fe2O3. La política
omite recuperación de Fe2O3 por base analítica no certificada; no
afirmar ausencia de toda medición de hierro. Las 76 exclusiones sin
óxidos continúan fuera. No imputar para superar QC, no rehacer el
ensamblaje ni seguir buscando sin una fuente primaria nueva.
Cierre operativo recomendado de la recuperación sin incorporación,
con reserva explícita de procedencia. El manifiesto original conserva
partial por linaje no certificado; no cambiarlo ni simular éxito íntegro.

Reconciliación y candidatas: se conservan los hashes de estas tablas
respecto de la ejecución anterior. Los 10797 actuales coinciden por ocurrencia de clave con el histórico
de 11232 (435 menos, causa de filtrado aún no determinada). Las 6
andinas tienen soporte en las 30 particiones; 60 de sus 180 membresías
presentan grupo reservado. Las 69 altas félsicas tienen 0/2070
membresías con soporte. Cero incorporaciones. Chen, Meixner y
Fernández-Turiel conservan retiros previos (already_retired).

Preparación lista para proponer evaluación limitada de los cuatro
contratos sin nuevas filas. La evaluación todavía no está autorizada
ni conectada a 5 > 3 > 3. Reutilizar esta preparación exacta; verificar
manifiesto, hashes, snapshot, contratos y particiones; permitir solo
la reserva conocida de linaje bajo decisión explícita, sin aceptar
otros bloqueos. Comparar contra control emparejado, selección en
folds interiores, métricas externas descriptivas, guardas de cola,
sesgo, estabilidad por fold y fuente, y auditoría de referencias
recuperadas. Presupuesto y familias por aprobar antes de implementar
o ejecutar. No repetir campañas de datos, ajuste masivo ni 4B aún.
Las dos pruebas añadidas tras la última suite siguen pendientes;
no se ha realizado ningún fit, ni modificación de producción o M2.


## Evaluación integral de tratamientos — implementación posterior

El usuario aprueba sustituir los modos general/focalizado y piloto/completo
por un flujo único. La selección de M1, M2 o ambos se mantiene.
Cierre operativo de recuperación sin incorporación: se permite únicamente
el manifiesto exacto preparation_20261128T124459_687884Z_45f50894,
SHA256 b0c0492c6fc75274e7f2a0faa7de5364a9defc2bf3db46859cb8d6f43957040d,
con la reserva explícita de linaje histórico. Cualquier otro bloqueo o
diferencia de evidencia invalida esta autorización. No cambiar el
manifiesto parcial a completo ni admitir observaciones.

M1: 4 contratos x 2 familias (HGB y RF) x 5 folds exteriores x
(5 interiores + 1 exterior) = 240 ajustes diagnósticos, 200 interiores
y 40 exteriores. HGB max_iter 350, learning_rate .06, max_leaf_nodes 31,
l2 .1, squared_error, sin early stopping aleatorio; RF 350 árboles,
max_features 1, min_samples_leaf 1, min_samples_split 2, bootstrap.
Misma semilla por partición y configuración por familia en todos los
brazos. Control contemporáneo, no afirmar equivalencia con el ganador
Optuna archivado ni con el protocolo académico aleatorio. Sin Optuna,
sin SVM ni otras familias en esta primera comparación acotada. No combinar
tratamientos automáticamente: justificar una etapa posterior con resultados
individuales. 120 matrices/contratos se verifican antes de cualquier fit,
incluyendo hashes de matrices, configuración, versiones, membresía
exterior/interior, ausencia de aumento y coincidencia del estado TRAIN.
No reevaluar adquisición ni repetir EDA. La selección se realiza por
familia y fold exterior antes de conocer las predicciones exteriores:
RMSE interior agrupado por observaciones, exigir mejora estricta frente
al control, MAE no peor, ninguna predicción negativa, RMSE y magnitud del
sesgo de cola >40 no peores. Si no pasa ningún brazo, conservar control.
Los cuatro brazos se evalúan externamente de forma descriptiva, y se
recupera la predicción del elegido internamente sin un ajuste adicional.
No seleccionar por resultados exteriores. Reportar métricas agrupadas,
por fold, rango de concentración, fuente, cola >40 y extremo >696,
sesgo, métricas TRAIN, diferencias frente al control y dispersión.
Auditar coincidencias bibliográficas conocidas mediante tabla lateral,
sin añadir referencias a los predictores ni alterar folds congelados.
La ausencia de coincidencias no certifica independencia. No existe
holdout independiente: es desarrollo, no validación para release.

Ruta: 5 > 3 > 3 > 1. No aparecen preguntas g/f ni s/n.
M2 conserva su evaluador y tratamientos anteriores; ejecuta todas
sus familias configuradas cuando se elige M2 o ambos. No ejecutar
M2 en esta intervención. Las campañas históricas M1 no se lanzan
desde este menú. M1 exporta results/model_1/final_treatment_evaluation/
evaluation_*/manifest.json, fits.csv, predictions.csv, inner_selection.csv,
summary.csv, segments.csv, paired_fold_deltas.csv, outer_predictions.csv,
publication_overlap.csv, publication_overlap_summary.csv.
Reutilizar una evaluación completa previa solo con identidad científica,
versiones, firmas y hashes de todos los artefactos coincidentes. Los
resultados parciales no se declaran completos ni se reutilizan como tales.
El informe común se escribe en results/scientific_simulations/
treatment_verification_*.json. Ejecutar localmente y entregar consola,
informe y carpeta de resultados. No guardar modelos ni promover.
Pruebas nuevas pendientes de ejecución local, cero ajustes realizados
por esta implementación. No ejecutar recuperación espacial 4B todavía.

## Continuación aprobada

Ver [cierre científico de datos](M1_CIERRE_CIENTIFICO_DATOS_20261128.md). La evaluación de 240 fits ya está archivada y no se repite. El menú 5 > 3 > 3 > 1 ejecuta ahora el cierre de procedencia y los últimos experimentos acotados a 100 nuevos ajustes. Integración y entrenamiento pendientes de la revisión local.
