# M1 — recuperación acotada de estabilidad espacial

Aprobación del usuario: continuar la revisión dirigida tras el bloqueo de
fase 4. No se reabre la adquisición ni se modifica M2, main o producción.
Run de integración de origen 20261126T232226_c7612b4d, manifest SHA256
0ec679dfe7c15a318869bbcdb65bbb5e148dfba089ade5d993da5649db9b5d72.
124 pruebas aprobadas; 90 ajustes verificados. Fase 5 sigue bloqueada.

## Hipótesis y alcance

Las falsas concentraciones elevadas de boosting dañan la estabilidad entre
grupos. No está demostrada su causa química. Se investiga si desacuerdo de
estimadores y soporte de concentraciones en vecinos químicos de TRAIN
identifican predicciones poco fiables. Un RF de perfil fijo (500 árboles,
min_samples_leaf=1, max_features=.8, semilla42; preprocesador canónico)
actúa como respaldo; no es el RF conservado con hiperparámetros por fold.
Este perfil proviene del puente académico previo. Los OOF históricos de RF
conservado y SVM sirven exclusivamente como referencias espaciales.

## Protocolo predeclarado

Reutilizar los OOF de integración de HGB y Ridge, verificar manifiesto,
seis hashes, fuente, identidad, grupo, verdad y fold. Repetir comprobación
de paridad del contrato canónico sin Li en entrada. Mismas 3420 filas/244
grupos espaciales y 3263 académicas aleatorias, cinco folds por protocolo.
Entrenar solamente un RF en cada TRAIN exterior, 10 fits nuevos; no
reentrenar HGB, XGB ni Ridge. No incluir valores de evaluación en la
regla de corrección ni recalibrar el stacking con estos TEST.

Soporte geoquímico: reutilizar multivariate_support de expansion/identity.py,
22 posibles mediciones químicas, sin coordenadas ni target en la distancia,
mediana e IQR TRAIN, campos no constantes con cobertura >=50%, al menos
cinco campos válidos, indicadores de ausencia; distancia al vecino más
cercano frente a q95 de distancias leave-one-out de TRAIN. Además, hasta
15 vecinos de TRAIN dentro de dos veces ese radio; contar grupos distintos
con concentración medida >= max(40 ppm, 0.5*predicción Ridge). Considerar
respaldo de concentración alto si existe soporte químico básico y >=2
grupos. Sin cobertura suficiente, el soporte se declara falso. Esto es
un indicador heurístico, no prueba de equivalencia mineralógica o de
independencia de grupos. Vecindad química no equivale a vecindad geográfica.

Desacuerdo de riesgo: predicción Ridge >40 ppm, >2 veces RF y diferencia
Ridge−RF >20 ppm. Se mantiene Ridge salvo que se active una regla:

| Política | Activación del respaldo RF |
|---|---|
| ridge_disagreement | Desacuerdo de riesgo |
| ridge_supported | Desacuerdo y falta de soporte químico básico |
| ridge_high_support | Desacuerdo y falta de respaldo de concentraciones altas |

La última es la política primaria fija, no se elige con resultados TEST.
Las otras dos son diagnósticos. Umbrales heurísticos predeclarados para
esta campaña (no optimizados ni garantizados); los 40 ppm ya son el
umbral de cola de anteriores campañas. La concentración usada para
contar grupos corresponde exclusivamente a etiquetas de TRAIN. No usar
row_id, grupo TEST, región concreta, etiqueta TEST, ni las nueve
observaciones >696 como reglas de inferencia. Riesgo: el respaldo puede
reducir falsas alarmas pero también subestimar verdaderos extremos.
Se conservan todas las filas y se evalúan los dos protocolos por separado.

## Criterios y evidencias

Usar better() de integración sin relajar guardas. La primaria debe
mejorar HGB canónico académico en RMSE medio/global, cola no peor,
MAE global <= control+.1, R² medio >.499. En espacial debe superar
SVM, RF conservado y HGB canónico en RMSE medio/global, cola >40,
extremos >696 no peores y MAE global <= cada control+.1.
No seleccionar retrospectivamente política diagnóstica aunque tenga
mejores métricas. Ningún resultado es independiente: la hipótesis surge
de observar errores en folds de desarrollo ya reutilizados. Si falla,
registrar bloqueo; no prolongar barridos arbitrarios ni rebajar guardas.
Si pasa, revisar persistencia de la metodología completa y viabilidad de
fase 5 antes de guardar candidato. Objetivo OASIS descriptivo separado.

Salida esperada: 46.938 predicciones (8 políticas espaciales, 6 académicas),
6683 filas de diagnóstico de soporte y activaciones, diez trazas TRAIN/TEST,
14 resúmenes, decisión primaria y manifest con hashes. Seis tests nuevos,
130 esperados frente a 124 comprobados. No se ha ejecutado localmente;
no se ha ajustado ni guardado modelo en esta intervención.
No incorporar muestras o modificar código productivo.

CMD desde raíz (ruta canónica actualizada; revisar también la sección posterior):
```cmd
git pull --ff-only && set "PYTHONPATH=%CD%\src" && python -m pytest tests/scientific/experiments/test_integral_spatial_recovery.py -q && python -m lithiumscope.experiments.model_1.studies.integration.spatial_recovery
```

Salida results/generalization/model_1_integral_spatial_recovery/<run>.
Enviar consola y archivo completo. Verificar activaciones, identidad,
exclusiones, métricas y guardas. Examinar soporte de los grupos problemáticos
con el diagnóstico exportado; no declarar su causa a priori.


## Actualización tras el cierre de datos — 28/11/2026

Se conserva el protocolo primario ridge_high_support, los tres umbrales
de desacuerdo, la definición de soporte químico, el perfil RF fijo de 500
árboles y los diez ajustes (cinco espaciales, cinco académicos). Los
tratamientos de datos nuevos fueron rechazados; mantener las 33 variables
canónicas y 3420 filas/244 grupos espaciales. La cohorte académica de
3263 filas y sus folds aleatorios sigue siendo un diagnóstico separado,
no una evaluación espacial ni una comparación independiente.

Preflight obligatorio antes del primer fit: comprobar el SHA del combinado,
la preparación aprobada (120 contratos verificados sin ajuste predictivo),
la igualdad de los valores, identidades, grupos y esquema del snapshot
frente a la preparación canónica actual, y la igualdad exacta de membresía
TRAIN/TEST por fold frente al manifiesto histórico. Verificar paridad
de inferencia sin Li. Comprobar el manifiesto de integración de origen y
sus artefactos; alinear todos los OOF requeridos por fila/fold/grupo/verdad
antes de entrenar. No sustituir evidencia faltante ni reconstruir folds.
Si falla una comprobación, bloquear sin iniciar los diez ajustes.

Se exige también el cierre local
closure_20261128T134024_875554Z_1299b8ff, SHA256
31ebe1d061e702f8c7b1d97409c00e4f6c9cb267981f44d24944109759f69bc9,
con sus 13 hashes. ZIP revisado nuevamente: 13/13 coincidencias.
El RF canónico reciente (350 árboles, RMSE global 141.51002877027616)
supera al RF histórico conservado (152.302214). Incorporar sus 3420
predicciones OOF archivadas, sin nuevo ajuste, como control adicional
rf_recent_reference. Las guardas originales contra HGB, SVM y RF histórico
no se relajan. Exigir además better(...,spatial=True) frente al RF reciente
para permitir revisión del candidato. No cambiar la política primaria
por una alternativa diagnóstica; no modificar umbrales tras ver TEST.

Utilizar el catálogo de referencias del cierre únicamente para estratificar
las predicciones espaciales por coincidencia bibliográfica conocida con
TRAIN, ausencia de coincidencia conocida o referencia desconocida.
No incorporar publicaciones a las variables de entrada o la regla de
respaldo; no volver a purgar TRAIN ni reentrenar por publicación.
No afirmar independencia bibliográfica certificada.

Nuevos tamaños esperados: 50.358 predicciones (9 políticas espaciales,
6 académicas), 6.683 filas de soporte, 15 resúmenes y 10 trazas.
Añadir publication_membership.csv y publication_diagnostics.csv a las
evidencias. Las ocho pruebas focalizadas incluyen dos nuevas de paridad
del contrato/folds y guarda frente al RF reciente. La suite integral
previa 1324/1327 pasó sin fallos ni errores y tres omisiones conocidas;
no se han ejecutado todavía las dos nuevas pruebas ni 4B localmente.

Implementación compatible por inspección estática. La comprobación real
de los archivos históricos/snapshot y la ejecución quedan en el entorno
local. No se autoriza fase 5, promoción, merge ni cambios productivos.
No repetir EDA, recuperación, tratamientos ni los 340 ajustes previos.

Comando vigente (CMD desde la raíz, entorno Python del proyecto):
```cmd
git pull --ff-only && set "PYTHONPATH=%CD%\src" && python -m pytest tests/scientific/experiments/test_integral_spatial_recovery.py -q && python -m lithiumscope.experiments.model_1.studies.integration.spatial_recovery
```

Salida: results/generalization/model_1_integral_spatial_recovery/<run>.
Enviar consola y carpeta completa comprimida. Revisar guardas de la
primaria, activaciones por grupo, métricas de cola y extremos, y
diagnóstico bibliográfico antes de tomar la decisión de fase 5.


## Cierre local revisado — 28/11/2026

Run `20261128T140304_53dc238d`, commit `517b4e5a2e1015d7dbe7afe4fc5102061005afd0`. Ocho pruebas focalizadas aprobadas (4.70 s); preflight compatible; 10/10 fits, 50358 predicciones, 6683 diagnósticos de soporte, 15 resúmenes, 10 trazas, 3420 membresías y 27 diagnósticos bibliográficos. Siete hashes de salida comprobados; manifiesto SHA256 `0ca38f9795abbe7ba112e41b0442a2f311fba55d0fc82ddecb756490a58963cf`; RAR SHA256 `8251090fdddf6d9a5604f1ff8a9b5035af257a33255a3af121f96c2b0ab9b397`. No publicar originales locales ni datos identificables. Validación de evidencias, no repetición independiente de fits.

Primaria ridge_high_support: espacial RMSE global 138.786905, medio 87.341437, MAE 16.910435, R² global .278539, cola RMSE 550.419681, extremos RMSE 2544.342308; académico RMSE medio 7.195736, R² medio .616674. 22 activaciones espaciales y una académica. Guarda académica verdadera; espacial y frente a RF reciente falsas. No elegible. No cambiar umbrales ni repetir campaña. No modelos guardados ni promoción. Cerrar 4B como experimento revisado, no como mejora integrada aceptada. El usuario aprueba reformular fase 5 hacia candidato canónico; ver [plan](M1_FASE_5_REFERENCIA_CANONICA.md). Fases 6–7 pendientes.
