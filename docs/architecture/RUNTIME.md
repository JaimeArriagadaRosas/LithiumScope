# Runtime

## 1. Responsabilidad

Runtime establece el entorno de ejecución, verifica prerrequisitos, controla el ciclo de vida de la aplicación y finaliza recursos propios. La ejecución de los modelos se delega a sus pipelines. La salud de una instalación y la disponibilidad científica de datos y artefactos son estados diferentes.

## 2. Organización interna

| Archivo | Responsabilidad |
|---|---|
| lifecycle.py | Secuencia de arranque, límites de excepción y cierre. |
| preboot.py | Orquestación de requisitos iniciales y guardas de entrenamiento. |
| preboot_checks.py | Comprobaciones locales y presentación de resultados. |
| preboot_report.py | Contrato PrebootReport y persistencia de evidencia. |
| dependencies.py | Inventario, estado y reparación controlada de dependencias. |
| dataset_provisioning.py | Inspección y aprovisionamiento de fuentes requerido por operación. |
| cache_manager.py | Configuración de caché y temporales propios. |
| graceful_shutdown.py | Coordinación de interrupciones y finalización. |
| maintenance.py | Mantenimiento de recursos temporales de la sesión. |
| progress_events.py | Eventos de progreso síncronos y acotados a contexto. |
| console_status.py | Spinner, barra y coordinación de presentación. |

## 3. Secuencia de arranque

```mermaid
flowchart TD
    A[Configurar caché] --> B[Instalar control de cierre]
    B --> C[Capturar warnings y configurar gráficos]
    C --> D[Recuperar runs abandonados]
    D --> E[Preboot]
    E --> F{core_ready}
    F -->|No| G[Salida 2]
    F -->|Sí| H[Entrada de CLI]
    H --> I[Finalización]
    G --> I
```

`run_application(entrypoint)` recibe la función de interfaz como dependencia. Así no necesita implementar el menú. Instala el controlador de cierre, configura captura de advertencias y visualización, recupera ejecuciones abandonadas y ejecuta preboot. Solo inicia la interfaz si el estado esencial es adecuado.

Se distinguen salida normal, interrupción, fallo de requisitos y error fatal. La sección finally finaliza el controlador y presenta el resumen de sesión, incluso cuando la operación no llega a abrir el menú.

## 4. Preboot

### 4.1. Comprobaciones

`run_preboot(verbose=True, provision_datasets=False)` crea raíces necesarias y configura logging. Realiza reparación de dependencias esenciales cuando procede, consulta el estado de Python, configuración, directorios, extras ML/imagery/dev, dispositivos y backend gráfico. El requisito mínimo de Python es 3.11.

| Estado | Alcance |
|---|---|
| core_ready | Condiciones esenciales de arranque. |
| ml_ready | Disponibilidad del conjunto científico correspondiente. |
| imagery_ready | Dependencias de procesamiento de imágenes. |
| model_1_ready / model_2_ready | Prerrequisitos específicos y estado de fuentes. |

La existencia de un archivo de configuración es una comprobación inicial; la validación de sus parámetros efectivos ocurre en los lectores y contratos respectivos. La presencia de una librería o GPU no garantiza compatibilidad con todos los estimadores.

### 4.2. Inspección y aprovisionamiento

El preboot normal utiliza `inspect_required_datasets`; no reconstruye cohortes. `provision_required_datasets` se invoca con autorización explícita de la operación. El proveedor conserva las diferencias entre fuente congelada, expandida y candidata de investigación.

La adquisición y reconstrucción no se activan simplemente porque un informe esté incompleto. Los métodos require_model_1_dataset, require_frozen_model_2_manifest y require_expanded_model_2_manifest exponen requisitos específicos. Si faltan datos o hashes válidos, la operación se bloquea en su frontera.

### 4.3. Evidencia

PrebootReport conserva versión de Python, plataforma, grupos de dependencias, disponibilidad de directorios/configuración, estado de datos, acelerador, entorno virtual, visualización y resultado de reparación. El reporte pertenece a la operación identificada. No certifica por sí mismo la calidad científica de una fuente.

## 5. Dependencias y recursos

Los grupos de dependencias permiten distinguir el funcionamiento esencial de los extras de ML, imágenes y desarrollo. `ensure_runtime_dependencies` conserva información de intento y resultado de reparación. La instalación de extras no debe confundirse con una prueba de backend funcional. Resources realiza detección y planificación computacional; los estimadores mantienen sus adaptadores particulares.

La guarda de entrenamiento verifica requisitos completos antes de permitir una competencia. Un entorno capaz de abrir la aplicación puede no estar preparado para entrenar las seis familias.

## 6. Caché y temporales

El cache manager establece rutas centrales para archivos regenerables y directorios temporales acotados. Una operación debe conservar propiedad e identidad de sus recursos. El mantenimiento de finalización retira temporales propios según contrato; no elimina resultados, modelos, fuentes originales ni sesiones históricas.

La limpieza científica o histórica es una operación de Results con inventario, guardas y comprobantes independientes. Un cierre de aplicación no autoriza limpieza general del workspace.

## 7. Interrupciones y observabilidad

| Situación | Tratamiento |
|---|---|
| Cancelación antes de ajuste | Retorno sin declarar entrenamiento ejecutado. |
| Interrupción durante ejecución | Conservar evidencia y checkpoints; solicitar cierre coordinado. |
| Error ordinario de comando | Registrar detalle y permitir retorno controlado. |
| Fallo fatal de aplicación | Registrar traza, finalizar y devolver código de error. |
| Run abandonado | Recuperar estado como crashed cuando el contrato lo permite. |

Los eventos de progreso tienen contexto de etapa y operación. El observador no sustituye el estado científico. Spinner y LoadingBar coordinan la presentación, pero no calculan avance ficticio ni deciden éxito.

## 8. Verificación

ARQ-086 corresponde a preboot, inicialización y responsabilidades de Runtime; ARQ-087 y ARQ-088 vinculan recursos y operación adaptable. Las pruebas de tests/functional/operations, tests/reliability/logging y tests/architecture comprueban arranque, dependencias, cierre, aislamiento y fronteras. Deben distinguir la reparación controlada de dependencias de un diagnóstico de solo lectura del laboratorio.
