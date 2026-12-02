# Uso de LithiumScope

Desde el checkout ejecutar python main.py; desde una instalación, lithiumscope.

| Ruta de menú | Acción |
|---|---|
| 1 → 1 | Predicción completa con entradas M1/M2 compatibles. |
| 1 → 2 | Demostración integrada automática. |
| 1 → 3 / 4 | Predicción individual M1 / M2. |
| 2 → 1 → 1 / 2 / 3 | Entrenamiento ordinario M1 / M2 / ambos. |
| 2 → 2 → 1 / 2 | Refinamiento M1 / M2. |
| 3 → 1 / 2 | Abrir PDF / Excel existente. |
| 3 → 3 / 4 / 5 | Consultar estado de modelos, EDA o pruebas/simulaciones. |
| 3 → 6 | Empaquetado y limpieza protegida. |
| 4 | Cargar modelo versionado. |
| 5 → 1 | EDA descriptivo por modelo o ambos. |
| 5 → 2 | Preparación y tratamiento por modelo o ambos. |
| 5 → 3 → 1 / 2 / 3 | Validación de software, comparaciones, evaluación integral de tratamientos. |
| 5 → 4 | Salud y diagnóstico de entorno, solo lectura. |

La opción 2 → 2 → 3 está reservada: el refinamiento simultáneo todavía no se ejecuta. La opción 0 vuelve o sale. Entrenamiento y refinamiento conservan checkpoints compatibles y no cambian por sí solos el registro activo. Si faltan datos, contratos o dependencias, resolver el bloqueo antes de continuar. No repetir campañas descartadas únicamente para regenerar un reporte.

## Predicción

Seleccionar entradas compatibles con el artefacto activo; M1 acepta tablas, M2 imágenes multibanda. Para integración emparejar por case_id. La salida incluye predicciones, diagnóstico, manifiesto y, en flujos integrados, PDF/Excel y tablas comparativas. La verdad observada es opcional y se utiliza después de predecir.

La demostración utiliza [examples/integrated_demo](../../examples/integrated_demo/) con diez casos curados del archivo geoch_Castro++2021.csv del repositorio siwill22/andes_paleoelevation, commit cc00b161ace1be8bd9ed46d306a8ac3b2dc39ecc, licencia MIT. El hierro total feo_tot no se convierte silenciosamente a Fe2O3. Las coordenadas permiten obtener parches; la auditoría de solapamiento limita cualquier interpretación externa.

## Validar el software

Desde la raíz:

```text
python scripts/validation/run_tests.py --preflight --coverage -- -q
python scripts/validation/run_tests.py -- tests/architecture -q
```

El primer comando ejecuta la suite y verificaciones completas; el segundo es focalizado. Mantener el checkout limpio e identidad Git constante si se requiere certificación. Los informes permanecen en results/tests y los logs en logs/sessions. La ejecución de tests no debe ajustar modelos de producción, promover candidatos ni descargar fuentes.

[Entradas y salidas](INPUT_OUTPUT_VARIABLES.md) · [Decisión integrada](../theory/INTEGRATED_DECISION.md).
