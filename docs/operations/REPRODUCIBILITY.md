# Reproducibilidad y verificación

Cada ejecución conserva identidad, configuración efectiva, hashes de entradas, versión del código y librerías, particiones y presupuesto de recursos. Los manifiestos y tablas registran resultados por algoritmo, fold, OOF, controles y ganador, con sus limitaciones. Usar la identidad real del artefacto, no una fecha o nombre parecido.

Estados de ejecución incluyen created, running, completed, partial, failed, cancelled y crashed. Un ganador en una ejecución parcial no convierte la campaña en completa. Conservar checkpoints y Optuna cuando corresponda; reanudar solo con contrato compatible. No reemplazar manualmente manifiestos sellados.

## Pruebas

El validador produce summary.json, junit.xml, coverage.xml, architecture.json, criterion_evidence.json, verification_report.md y reportes tabulares cuando están disponibles. Las ejecuciones integrales viven en results/tests/validation/runs y las focalizadas en results/tests/focused/runs. Logs de cada operación se conservan bajo logs/sessions. La identidad Git inicial/final, cobertura, colección completa y protección de artefactos determinan certificación; cero fallos no basta.

## Evidencia científica

M1 y M2 guardan resultados en sus ámbitos de runs, fine_tuning, eda, diagnostics, experiments y validation. Distinguir archivos originales de representaciones portables/compactadas. Una recuperación exige hashes y equivalencia verificable. No borrar evidencia necesaria para reconstrucción ni publicar datos privados o pesos por defecto.

Las bibliotecas, seeds, CPU/GPU, políticas de concurrencia y manifest de datos forman parte del contexto de ejecución. No utilizar muestras de demostración como holdout independiente. Consultar [validación científica](../theory/VALIDATION.md) y [almacenamiento](../architecture/STORAGE.md).
