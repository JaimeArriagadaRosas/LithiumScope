# Arquitectura de pruebas

[tests/](../../tests/) organiza casos por finalidad, no por cronología del desarrollo.

| Categoría | Alcance |
|---|---|
| architecture | Límites, contratos y estructura. |
| functional | CLI, entregables, ciclo del modelo y operaciones. |
| integration | Adquisición, preparación, entrenamiento, inferencia y reporting. |
| performance | Recursos y ejecución. |
| regression | Compatibilidad histórica, recuperación y reproducibilidad. |
| reliability | Logging, persistencia, almacenamiento y certificación. |
| scientific | Calidad de datos, EDA, evaluación, expansión, features, metodología y refinamiento. |
| unit | Algoritmos, datos, inferencia, métricas y utilidades. |

conftest.py configura aislamiento y temporales. Los fixtures se limitan a entradas reutilizables; los catálogos de criterios, marcadores y migraciones de tests viven en tests/catalogs. La suite clasifica los ámbitos transversales M1/M2, EDA, training, slow y local_artifacts de forma solapada.

Validar cambios focalizados y luego ejecutar la suite integral con cobertura. No confundir existencia de tests con certificación de criterio; comprobar identidad Git, artefactos protegidos, recopilación y resultados JUnit. Las pruebas sintéticas no demuestran superioridad científica ni independencia externa. La última suite de referencia antes de esta reorganización ejecutó 1.799 pruebas sin fallos y 58,51 % de cobertura; su certificado formal quedó incompleto por cambio de commit durante la ejecución. No se atribuye esa evidencia al nuevo commit.

[Reproducibilidad](../operations/REPRODUCIBILITY.md).
