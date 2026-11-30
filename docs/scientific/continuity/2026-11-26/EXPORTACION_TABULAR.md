# Estándar de exportación tabular de LithiumScope

Aprobación: revisión de exportadores y normalización de informes Excel. Base b713af8. Alcance exclusivo de presentación; sin cambios de algoritmos, datos, métricas, menús, adquisiciones ni modelos activos.

## Contrato

- CSV canónico sigue separado por coma, en UTF-8, con encabezados y los parámetros históricos. No se cambia su delimitador, ruta, bytes, esquema, hash o lectores para acomodar Excel regional.
- XLSX real para consumo humano: fila 1 encabezados, una celda por valor, estilo verde uniforme, bandas alternadas, filtros, congelación A2, ancho limitado, números reconocidos como numéricos. Identificadores, ceros iniciales y enteros de más de 15 dígitos se preservan como texto. No ejecutar fórmulas procedentes de datos.
- Diccionario por hoja/columna con descripción, unidad, tipo y estado. Métricas principales documentadas; campos específicos todavía sin definición se marcan explícitamente como pendientes, sin inventar unidades. Encabezados canónicos no se traducen destructivamente. Las matrices con índice anónimo se etiquetan row_label.
- Los libros consolidados tienen índice; las copias de CSV incluyen Fuentes (ruta relativa, hoja, SHA-256). Los libros son vistas, no reemplazan evidencia científica. Excel limita precisión numérica a ~15 cifras significativas y texto por celda a 32767 caracteres. No se truncan tablas silenciosamente.
- Escritura atómica del XLSX; se conserva el archivo previo si falla la escritura. Las tablas CSV complementarias que excedan los límites o resulten inválidas se enumeran en Omisiones para no perder el informe principal; la reconstrucción histórica es estricta y rechaza publicar si alguna tabla falla.

## Productores conectados

| Área | Productor / salida |
|---|---|
| Exportación común | results/excel_exporter.py, export_workbook y export_csv_workbook |
| EDA M1 y M2 | results/eda_artifacts.py, exports/eda_results.xlsx antes del manifiesto |
| Competencia M1 | training/execution/winner_finalization.py, model_1_results.xlsx con ranking, folds, predicciones y CSV adicionales (tratamiento, exclusiones, diagnósticos) |
| Competencia M2 | training/competition.py y training/execution/winner_finalization.py, model_2_results.xlsx con evidencia complementaria |
| Fine-tuning M1 | productores evidence.py, academic/evidence.py, finalization.py ya usan export_workbook; mismo contrato y nombres de archivo |
| Predicción | reporting/workbook.py, evaluation.xlsx con índice y diccionario |
| Laboratorio de tratamientos | cli/scientific_lab_command.py, exports/<run_id>/experiment_results.xlsx externo al directorio sellado; sin alterar sus conjuntos exactos de evidencias |
| Empaquetado | results/packaging/audit.py, packaging_audit.xlsx sellado junto al inventario |
| Validación de software | scripts/validation/run_tests.py y test_reporting/evidence.py, validation_report.xlsx; los resultados de pruebas siguen siendo JUnit/JSON/XML |

CSV históricos, snapshots de datasets y checkpoints siguen siendo técnicos. Los productores secundarios, scripts experimentales directos y diagnósticos cerrados no se declaran migrados exhaustivamente: requieren inventario local de llamadas y consumidores; no reabrir campañas para crear vistas.

## Históricos sin reentrenamiento

Una vez terminada la ejecución activa, para un directorio histórico concreto:

```cmd
python scripts/maintenance/recovery/export_historical_workbooks.py --source "results/model_1/runs/<run_id>" --output "results/packaging/excel_views/<run_id>"
```

El destino debe ser nuevo y externo al directorio original. Se recopilan CSV bajo la fuente, se verifica SHA-256 antes/después, se genera un libro más un manifiesto de la vista, sin modificar los originales ni modelos. No publicar sin revisar rutas/datos privados. Las fuentes con columnas mixtas, límites de Excel o separadores distintos necesitan revisión explícita; no se transforman silenciosamente.

## Validación y continuidad

Pruebas focalizadas en tests/unit/utilities/test_excel_exporter.py: encabezados, tipos, separadores, IDs, fórmulas literales, hojas, atomicidad, hashes y reconstrucción. Pendiente ejecución local y regresión integral. No hacer git pull mientras el entrenamiento M1 esté activo: los productores modificados pueden formar parte de las firmas de código científico; no invalidar una ejecución en curso. La conversión histórica real permanece pendiente por falta de acceso al equipo local.
