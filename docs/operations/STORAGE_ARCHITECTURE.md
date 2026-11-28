# Organización aprobada del almacenamiento, logging, caché y CLI — 28/11/2026

Estado A/E1: ampliación del inventario implementada; pruebas e inventario local pendientes. A/E3: centralización inicial de caché implementada, sin migrar datos históricos. B/5.4: entrenamiento M1 en curso según último reporte del usuario. No intervenir checkout activo, workflows ni M2. E4 y E5 diferidas hasta cierre científico de ambos modelos.

## Caché

Raíz dinámica `.cache/` ignorada por Git, separada de .venv. Subdirectorios pytest/cache, pytest/temporary, ruff, python, matplotlib, test_logs. El runner oficial usa temporales por ejecución y los elimina al salir del contexto; JUnit, cobertura, resumen y logs oficiales permanecen en results/tests y logs/sessions. Pytest invocado directamente usa su directorio de caché configurado y temporales administrados por pytest (no basetemp compartido). Se respetan variables de entorno explícitas en el arranque normal; el runner oficial aísla sus procesos. El prefijo Python afecta importaciones posteriores a la configuración; no garantiza que importaciones previas no creen __pycache__. La caché antigua no se elimina hasta revisar E1. .github y .venv no son caché desechable del flujo. %DST% y otros directorios no conocidos se protegen hasta identificar su contenido.

## Logs: conservar las sesiones

La raíz final debe contener sessions/ y .gitkeep, no errores, preboot, prediction ni training paralelos. Los productores vigentes examinados ya escriben dentro de sessions. La captura local indica 158 sesiones, tres directorios vacíos y un preboot histórico; falta comprobarlos mediante inventario. E1 ahora reporta storage_diagnosis.json, incluyendo directorios vacíos, marcadores activos, dependencias detectadas y clasificación de raíz. No elimina nada. E2 revisará rutas antiguas, preservará archivo preboot si aporta evidencia y eliminará directorios vacíos autorizados. No mover sesiones completas por razones estéticas. Mantener el contrato interno vigente.

Extender session.py, retention.py, operations.py, formatters.py y training.py sin crear catálogos redundantes. El cierre normal y Ctrl+C deben liberar recursos, sellar estados y cerrar manejadores antes de limpiar temporales que les pertenezcan; no eliminar checkpoints, resultados, logs científicos ni sesiones activas. Retención ordinaria y de errores se conservará como criterio configurable; la política definitiva de sesiones reemplazadas exige inventario, referencias, respaldo y autorización. La limpieza profunda se realiza por la opción 3 → 6, no al cerrar la aplicación. No se ha añadido todavía limpieza histórica ni mantenimiento automático nuevo.

## Results y Excel

Mantener results/model_1 y model_2, con eda/, runs/, fine_tuning/, experiments/, validation/ por identidad. Compartidos: predictions, tests, diagnostics, packaging, release_candidates. Las investigaciones antiguas generalization y scientific_simulations se clasifican con E1; no desplazar rutas congeladas. Manifiesto por ejecución, report.xlsx por operación, dashboard si corresponde, evidencia procesable, figuras y checkpoints necesarios. Consolidar hojas por responsabilidad (resumen, ranking, preparación, folds, OOF, parámetros, robustez, extremos, comparación, recursos e integridad), con columnas algorithm/variant_id/row_id/fold para datos compatibles. No perder valores ni formato fuente: CSV/JSON/SQLite/XML/JSONL y modelos pueden ser contratos científicos. Reusar excel_exporter.py y reporting/workbook.py, no duplicar exportadores. Proponer layout.py/manifests.py solo si responsabilidades no pertenecen a los módulos existentes. Mantener las firmas científicas congeladas y evaluar el alcance de sus dependencias antes de alterar identidades.

## CLI — arquitectura aprobada, migración pendiente

Raíz: __init__.py, menu.py. Subpaquetes (con __init__.py):
- shared: display, prompts, file_picker, report_viewer.
- prediction: predict_command.
- training: train_command, fine_tuning_command.
- results: results_command, packaging_command.
- distribution: model_release_command, candidate_admin.
- diagnostics: scientific_lab_command, data_preparation_command, eda_console, eda_verification, model_comparison_command, m1_targeted_command, legacy_simulations (revisar uso antes de trasladar o retirar).

Conservar navegación 2 → 1/2 y 3 → 6 (flujo único). Actualizar imports de código, scripts, tests y documentación, incluidos entrypoints ejecutados por -m; no mantener shims muertos. Antes de mover, obtener búsqueda exhaustiva de dependencias del HEAD de trabajo; el conector de búsqueda devolvió cero referencias y no se dispone de checkout verificable en este entorno. No mover módulos a ciegas. Límites 300 líneas y 20 módulos Python directos por carpeta.

## Migración y empaquetado

E2 limpieza solo tras revisar inventario; E3 migración temporal de logs y resultados, consolidación de tablas, sanitización y comprobación de referencias/hashes; preservar originales y contratos, retirar herramientas temporales al completar. La estructura operativa queda lista para M1/M2. E4/E5 solo en cierre integral, con ambos modelos seleccionados y verificados:
- artifacts.zip: instalable existente.
- scientific-evidence.zip: por modelo, 01_data, 02_eda, 03_training, 04_fine_tuning, 05_validation; incluir logs pertinentes junto con cada etapa, software, integración, documentación, índice y checksums.
- development-history.zip: archivo extraordinario de antecedentes, investigaciones, descartes, recuperación y decisiones. Releases posteriores referencian este paquete por versión/hash, no lo duplican si sigue disponible y verificable.
No publicar rutas privadas, secretos ni datos sin derechos. No eliminar releases anteriores sin decisión explícita.

## Próximo paso

Completar entrenamiento actual y conservar sus evidencias. Cambiar a la rama de trabajo, validar software (opción 5), ejecutar 3 → 6 y revisar inventario real. Continuar en iteraciones pequeñas: E2, E3, cierre M1 y M2; después E4/E5. No se han ejecutado pruebas locales de esta ampliación.
