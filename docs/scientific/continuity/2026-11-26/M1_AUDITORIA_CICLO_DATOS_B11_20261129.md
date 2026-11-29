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
