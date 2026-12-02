# Auditoría de configuración y distribución — 29/11/2026

Base auditada: 035de6e, rama feat/m1-fine-tuning. Primera intervención independiente publicada en bf0494a. No se cambiaron los siete YAML operativos ni el JSON de particiones, el cargador, el esquema, los módulos científicos o las firmas. No se modificó el checkout local.

## Implementado

- Se elimina el JSON vacío de excepciones de tamaño y su parámetro baseline; el control Git-tracked impone 300 líneas, incluye main.py y setup.py. El diagnóstico de archivos físicos mantiene su finalidad separada; queda revisar consolidación de ambos controles.
- setup.py conserva responsabilidad de build, con lista explícita de siete YAML y JSON de particiones. MANIFEST.in incluye exactamente los mismos defaults; ausencia de un archivo requerido bloquea build. La lista no incorpora YAML/JSON arbitrarios locales. Limpieza limitada a defaults generados en el directorio de build, nunca config/ del usuario.
- Se añaden fsspec, aiohttp, tifffile, imagecodecs al inventario de imagery y pypdf al inventario dev-only. pyproject.toml continúa siendo fuente de requisitos. La prueba de paridad considera que dev contiene dependencias también declaradas en ml/imagery; el grupo dev-only no las duplica.
- Tres nuevos casos de regresión (tamaño sin excepciones, defaults explícitos, correspondencia de inventario con pyproject). Pendientes de ejecución local. No se ha construido wheel/sdist ni instalado un paquete nuevo.

## Matriz inicial de campos y consumidores

Esta matriz documenta consumidores inspeccionados en la rama; no se afirma una búsqueda exhaustiva de cada clave en los 1701 elementos del árbol. Las referencias históricas y los manifiestos no se reescriben para ocultar divergencias. Antes de cambiar un campo, inventariar todos los consumidores directos/indirectos, pruebas y huellas; demostrar el efecto o ausencia de efecto.

| Configuración / campos | Consumidor o contrato comprobado | Hallazgo / acción pendiente |
|---|---|---|
| app.app.version | pyproject.toml contiene la misma versión 0.3.0 | Dos declaraciones; verificar consumidores, definir fuente única de versión. |
| app.app.prefer_gpu | train_command._run_impl y preboot.run_preboot usan prefer_gpu=True; fine_tuning_command usa False | No gobierna esos puntos de entrada; distinguir preferencia general de política científica CPU. |
| app.app.random_seed y reproducibility | core.execution.resume._scientific_config_payload incluye ambas | No asumir sin efecto; revisar uso real y relación con semillas por modelo y políticas obligatorias. |
| app.paths | core.paths construye DATA_DIR, MODELS_DIR, RESULTS_DIR, LOGS_DIR a partir de PROJECT_ROOT/LITHIUMSCOPE_HOME | YAML no gobierna estas constantes; decidir si retirar campos o aplicar una única política de rutas portable. |
| logging.file_level, console, console_level, max_bytes, backup_count | core.logging.session.configure_logging | Consumidos; revisar niveles válidos, rotación y retención de evidencia en operaciones prolongadas. |
| logging.retention_days, error_retention_days | session.configure_logging difiere retirada histórica (removed=0) | No activos en ese flujo; comprobar otros consumidores antes de retirar. |
| logging.capture_warnings | runtime.lifecycle instala captura incondicionalmente | Desalineación en ese punto; determinar si es una garantía obligatoria o una opción efectiva. |
| logging.spinner_interval_seconds | runtime.console_status declara intervalos propios | Revisar consumidores antes de retirar; interfaz compacta independiente. |
| resources.* | resources.allocation.policy.ResourcePolicy y resources.manager | Contrato efectivo con presupuestos centrales, serialización, estimaciones; preservar valores actuales, evaluar rendimiento con recursos.jsonl. |
| prediction.interpretation / demonstration | Dos dominios en prediction.yaml | Identificar consumidores y separar configuraciones de demo/predicción si procede. |
| distribution.github.* | Contrato de releases | Mantener; verificar todos los consumidores, límites y seguridad de descargas. |
| model_1.data_sources/data/validation/optimization/competition/baseline/robustness | preflight M1 y contratos de preparación, competencia y fuente | Conservar bytes; revisar parámetros y usos antes de reestructurar. |
| M1 fine-tuning POLICY, academic_contract, Ridge y robustez | model_1/fine_tuning/configuration/contracts.py, academic/protocol.py, otros contratos | Variables de diseño en código: 3 familias, 5x5 folds, 16 trials/fold, objetivo espacial 65/25/10, políticas de semillas y guardas. No sustituir por n_trials de competencia. Externalizar solo parámetros aprobados de una nueva identidad; las guardas quedan en código. |
| model_2.validation.anchor_legacy | archivo de folds 706 y hash fijados en YAML | Función científica vigente; revisar consumidores y renombrar según contrato congelado al hito C, sin modificar asignaciones. |
| model_2.optimization.calibration_policy | model_2.training.calibration.policy acepta legacy y spatial_sigmoid | legacy es política funcional, no código muerto. Inventariar semántica por algoritmo antes de renombrar. |
| model_2.decision_threshold.fallback | model_2.validation.configuration.validate_canonical_config exige 0.5 e informa fallback_used=False | Metadato histórico fijo no usado por camino canónico; revisar todos los consumidores antes de retirar. |
| model_2.training.expansion / prospective_evaluation | Configuradas enabled:false | Opciones desactivadas, no necesariamente obsoletas; revisar en fase C y no eliminar insumos históricos. |
| model_2_frozen_spatial_folds_706.json | Contrato congelado y hash configurado | Preservar bytes, referencia y entrega; propuesta de ubicación científica se aplaza. |
| schema_version y secciones | core.configuration.schema.validate_config; preboot._configs_available | Esquema general superficial; preboot verifica existencia, no contenido. Validación exhaustiva futura sin aprovisionamiento/escritura implícita. |
| core.config / config_schema | aliases sys.modules; test_canonical_execution_packages los exige | Retirar después de migrar consumidores y verificar carga histórica; no sustituir por fachada. |
| Dependencias pyproject/runtime | runtime.dependencies verifica find_spec, instalación editable | No verifica versión mínima. Diseño futuro: fuente única de declaraciones y metadata instalada, mapeo distribución→importación, validación de versiones/markers y reparación en venv. No confundir importación con compatibilidad efectiva. |

## Condiciones de aceptación de siguientes fases

- Congelar y verificar evidencia de fase 6 antes de cambios en app.yaml, resources.yaml, model_1.yaml, loading.py, schema.py o fine_tuning/. El preflight valida bytes de archivos y firma de código. No relajar hashes ni forzar reanudación con distinta identidad.
- Revisar errores claros para YAML inválido, claves duplicadas/desconocidas, tipos/rangos, secciones completas, relaciones de campos y rutas relativas; validar semántica científica en componentes por modelo sin acoplar core a modelos. Configuración general no debe convertirse en fachada ni código de entrenamiento.
- Nueva estructura solo tras matriz completa: app/distribution/logging/resources/prediction/demonstration y modelos por responsabilidades completas. No crear archivos vacíos ni fine-tuning M2 sin implementación.
- Verificación independiente: pruebas de contratos, límites 300 líneas y 20 archivos Python por directorio, regresión de rutas y releases, wheel/sdist en entorno aislado, defaults exactos, instalación desde fuera del checkout y preservación de configuración local. No publicar ni ejecutar CI remota.
- Decisiones científicas pendientes se resolverán junto a resultados finales M1. Registro operativo: [PENDIENTES_VIGENTES.md](../scientific/continuity/2026-11-26/PENDIENTES_VIGENTES.md).

## Actualización tras fase 6

model_1_fine_tuning.yaml incorporado a defaults (nueve), preboot y contrato efectivo. configuration/policy.py valida claves/tipos/rangos/identidades; contracts.py consume presupuesto espacial, búsqueda y objetivo; academic/protocol.py y search.py consumen presupuesto y poda académicos; search_space.py consume tratamientos; robustness.py y extrapolation/estimator.py consumen parámetros congelados. Preflight incluye snapshot y SHA del YAML. Lector general rechaza YAML duplicado y estructura/esquema inválido. Falta inventario exhaustivo de consumidores generales, versiones de dependencias, retiro aliases y revisión M2. No se modificó model_1.yaml; pruebas y wheel/sdist pendientes.


## 30/11 — estructura por responsabilidades aprobada y migrada

La fase 6 original está cerrada y el entrenamiento ordinario M1 reducido terminó en b713af8. Se reorganiza la configuración sin cambiar parámetros, algoritmos, política de datos ni evidencia. Se sustituye la distribución plana de los modelos por:

```text
config/
├── app.yaml
├── distribution.yaml
├── logging.yaml
├── prediction.yaml
├── demonstration.yaml
├── resources.yaml
├── model_2_frozen_spatial_folds_706.json  # contrato congelado; traslado reservado al hito C
└── models/
    ├── model_1/
    │   ├── data.yaml
    │   ├── training.yaml
    │   └── fine_tuning.yaml
    └── model_2/
        ├── data.yaml
        ├── imagery.yaml
        └── training.yaml
```

No se crea fine_tuning M2 sin implementación. Se retiran los tres YAML monolíticos de la configuración viva. Cada sección original de M1, M2 y prediction se verificó textualmente sin cambios; fine_tuning conserva el blob exacto. Los valores científicos son iguales; las huellas de código y configuración física nuevas no son intercambiables con las antiguas.

- layout.py declara archivos, grupos y secciones; el cargador canónico combina los fragmentos disjuntos de cada modelo y rechaza claves/ubicaciones repetidas. Predicción y demostración se cargan separadamente.
- Preboot valida existencia y estructura; setup y MANIFEST distribuyen 13 archivos, preservando rutas relativas. En instalación existente, no se sustituyen configuraciones monolíticas personalizadas por defaults; requieren migración explícita. No se crean copias monolíticas en config/.
- RunContext conserva los archivos físicos y hashes relativos en nuevas ejecuciones y genera snapshots efectivos completos model_1.yaml/model_2.yaml exclusivamente dentro de cada ejecución para persistencia. Los run.json, manifests y snapshots anteriores no se tocan. Auditoría de almacenamiento revisa los fragmentos M2 verificados.
- El protocolo histórico fase 6 verifica su snapshot original y rechaza configuración viva divergente. No se relajan guardas, no se reabre fase 6 y el ajuste especializado del candidato actual queda como decisión posterior. No se cambia M2 científico.
- Verificación remota de equivalencia textual completada. No se ejecutó suite, wheel/sdist ni instalación local en esta intervención. El inventario exhaustivo de consumidores secundarios no pudo certificarse: la búsqueda de código no devolvió resultados y no hay conexión al checkout. Validar localmente los contratos de configuración, preboot, empaquetado y regresión completa antes de nuevas ejecuciones. A03/A06/A07/A11 y validación integral de campos siguen separados; no se eliminan aliases ni parámetros no auditados.
