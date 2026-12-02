# Scripts

[scripts/](../../scripts/) contiene puntos de ejecución explícitos, no una segunda implementación de los modelos.

| Carpeta | Función |
|---|---|
| benchmarks | Medición acotada de recursos y aceleración. |
| maintenance/model_2 | Mantenimiento específico y recuperación de evidencia M2. |
| maintenance/recovery | Recuperación histórica, saneamiento y empaquetado verificado de dependencias. |
| scientific/model_1, model_2, integrated, shared | Lanzadores y auditorías de estudios por responsabilidad. |
| validation | Validación estática, suite, progreso y producción de informes. |

El runner oficial es scripts/validation/run_tests.py. La lógica reutilizable reside en src/lithiumscope. Las herramientas de recuperación requieren entradas explícitas y comprobación de hashes; no son una fase obligatoria del entrenamiento normal. Los informes generados se escriben en resultados. No colocar README dentro de scripts.

[Uso](../operations/USAGE.md) · [Tests](TESTS.md).
