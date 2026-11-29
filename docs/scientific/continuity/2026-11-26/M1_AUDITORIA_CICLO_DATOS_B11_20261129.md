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
