# Tests

## 1. Alcance arquitectónico

La suite de `tests/` verifica contratos técnicos y científicos mediante casos identificables. Su organización responde a la finalidad de cada prueba, no a una copia exacta del árbol de paquetes de producción.

Se distinguen tres niveles de evidencia:

| Nivel | Qué comprueba | Qué no demuestra por sí solo |
|---|---|---|
| Prueba individual | Un contrato o escenario concreto. | Correctitud completa de un módulo. |
| Suite seleccionada | Comportamiento de un conjunto de casos. | Ausencia de fallos fuera del alcance seleccionado. |
| Validación integral | Colección, ejecución, preflight, integridad y evidencia del checkout. | Superioridad científica o independencia de una cohorte real. |

Una prueba aprobada no autoriza promoción de modelos. Los criterios de aceptación científica conservan sus protocolos y fuentes independientes.

## 2. Organización

```text
tests/
├── architecture/
│   ├── boundaries/
│   ├── contracts/
│   └── structure/
├── functional/
├── integration/
├── performance/
├── regression/
├── reliability/
├── scientific/
├── unit/
├── catalogs/
│   ├── criterion-tests.json
│   ├── test-marker-scopes.json
│   └── test-relocation-purpose.json
└── conftest.py
```

Las ocho categorías son primarias y mutuamente diferenciadas por finalidad. Los marcadores son dimensiones transversales; una prueba puede pertenecer a varios alcances sin duplicarse físicamente.

## 3. Categorías primarias

| Categoría | Responsabilidad | Ejemplos de contratos |
|---|---|---|
| architecture | Estructura, dependencias y fronteras. | Propietarios de paquetes, imports retirados, configuración, rutas. |
| functional | Comportamiento visible y acciones. | Menús, resultados, preparación y presentación de consola. |
| integration | Cooperación entre componentes. | Adquisición, matrices, entrenamiento, predicción, PDF. |
| performance | Recursos y límites de ejecución. | Presupuestos, concurrencia, Optuna y rendimiento controlado. |
| regression | Preservación de contratos previos. | Paridad y comportamiento de casos corregidos. |
| reliability | Integridad, recuperación y tolerancia a fallos. | Checkpoints, logs, almacenamiento y errores. |
| scientific | Validez de cálculos y protocolos. | Particiones, métricas, EDA, calibración y guardas. |
| unit | Componentes acotados. | Transformaciones, estructuras de datos y operaciones pequeñas. |

La categoría no determina que todos los casos usen datos reales. Se selecciona la clasificación por objetivo de verificación; un escenario pequeño puede comprobar una guarda científica crítica.

### 3.1. Arquitectura

| Subdirectorio | Contrato |
|---|---|
| boundaries | Separación entre paquetes, imports permitidos y seguridad de entradas históricas. |
| contracts | Esquema, configuración, rutas, documentación, clasificación, menú y backend de visualización. |
| structure | Organización de paquetes y subpaquetes, ubicación de propietarios y scripts. |

La comprobación de arquitectura no se limita a que los módulos puedan importarse. Se revisa el lugar de implementación de cada responsabilidad, evitando restaurar fachadas y dependencias retiradas.

### 3.2. Comportamiento e integración

Functional verifica acciones observables desde las interfaces. Integration comprueba el paso de contratos entre propietarios: por ejemplo, el resultado preparado que consume entrenamiento, la evidencia predictiva que recibe Reporting o el estado de disponibilidad que consulta Runtime.

No se debe sustituir toda la cooperación entre componentes con mocks que únicamente confirman una llamada. Cuando el contrato depende de identidad, archivos, columnas o contenido, la prueba debe verificar el intercambio relevante.

### 3.3. Ciencia y rendimiento

Scientific protege cálculos, particiones y condiciones de elegibilidad. Performance examina límites de trabajo y planificación. Un tiempo de ejecución reducido no autoriza modificar la separación TRAIN/TEST ni disminuir arbitrariamente el presupuesto declarado de una búsqueda.

Los casos sintéticos pueden demostrar que no se utilizan etiquetas de TEST durante un ajuste. No demuestran que una población real esté libre de exposición histórica ni que un estimador tenga utilidad exterior.

## 4. Marcadores transversales

| Marcador | Alcance |
|---|---|
| m1 | Contratos vinculados con M1. |
| m2 | Contratos vinculados con M2. |
| eda | Análisis exploratorio, evidencia y reutilización. |
| training | Preparación, entrenamiento y búsqueda. |
| slow | Casos de mayor coste relativo. |
| local_artifacts | Casos que dependen de evidencia local disponible. |

`test-marker-scopes.json` asocia módulos a alcances. El hook de clasificación utiliza los contratos del catálogo; la colección no debe inferir pertenencia únicamente por el nombre de una función.

Una selección por marcador es focalizada. Los totales por marcador pueden solaparse y no deben sumarse para reconstruir el total de pruebas ejecutadas. La categoría primaria conserva una contabilidad independiente.

## 5. Trazabilidad de criterios

Los catálogos operativos son datos estructurados consumidos por el sistema de verificación. No deben migrarse a Markdown. `criterion-tests.json` asocia los identificadores de criterio con pruebas que aportan evidencia.

| Familia | Identificadores | Cantidad | Alcance |
|---|---|---:|---|
| M1 | M1-01 a M1-27 | 27 | Contratos del modelo geoquímico. |
| M2 | M2-01 a M2-30 | 30 | Contratos del modelo espectral/espacial. |
| ARQ | ARQ-001 a ARQ-109 | 109 | Arquitectura e infraestructura. |
| Total | | 166 | Asociaciones criterio/prueba. |

Un criterio puede tener varias pruebas y una prueba contribuir a varios criterios. La existencia de una asociación no representa aprobación funcional. La evidencia debe examinar el resultado, cobertura del contrato y las condiciones no verificadas.

### 5.1. Familias arquitectónicas

| Identificadores | Responsabilidad protegida |
|---|---|
| ARQ-001–006 | Menús, navegación y operaciones. |
| ARQ-007–021 | Arquitectura y flujos M1. |
| ARQ-022–041 | Arquitectura y flujos M2. |
| ARQ-042–050 | Predicción, representación y exportación. |
| ARQ-051–052 | Tamaño de archivos y organización de directorios. |
| ARQ-053–058 | Datasets, adquisición y propietarios de datos. |
| ARQ-059–065 | Experimentos y reutilización de mecanismos. |
| ARQ-066–073 | Core, responsabilidades compartidas y separación. |
| ARQ-074–076 | Organización de algoritmos y sus contratos. |
| ARQ-077–088 | Recursos, rendimiento y runtime. |
| ARQ-089–098 | Arquitectura, clasificación y validación de pruebas. |
| ARQ-099–106 | Sesiones, operaciones, recursos, registros y evidencia. |
| ARQ-107 | Aislamiento. |
| ARQ-108 | Presentación de consola. |
| ARQ-109 | Verificación y observabilidad transversal. |

La tabla organiza el ámbito histórico de los criterios; el catálogo mantiene la asociación granular. No se declara que todos estén cerrados a partir del número de tests.

### 5.2. Relocación de pruebas

`test-relocation-purpose.json` conserva correspondencias históricas de módulos trasladados y su clasificación. Permite rastrear evidencia anterior sin mantener dos copias de la misma prueba ni introducir imports puente.

Al mover una prueba se deben mantener sus contratos y asociaciones aplicables. Un archivo eliminado de una ubicación anterior no implica que se haya perdido su responsabilidad si el caso equivalente está correctamente identificado en la nueva estructura.

## 6. Fixtures y aislamiento

`conftest.py` registra la clasificación y proporciona infraestructura común de ejecución. Los fixtures sintéticos no son evidencia de producción.

### 6.1. Temporales

El runner utiliza temporales exclusivos de ejecución. Cuando se invoca pytest directamente, conftest configura un basetemp aislado bajo `.cache/pytest/temporary/`, salvo que se haya indicado uno explícitamente.

Las rutas de caché se comprueban para rechazar directorios inseguros, enlaces o reparse points. El propietario del temporal registra su limpieza; no se utiliza esta operación para retirar resultados oficiales.

### 6.2. Datos y modelos de prueba

Las entradas sintéticas se construyen con dimensiones, identidades y estados controlados. Los tests de carga y serialización deben evitar activar artefactos del workspace. Las pruebas que necesitan evidencia local conservan ese alcance explícito y no inventan un reemplazo para declarar aprobación.

Los efectos externos, descargas y ajustes pesados requieren límites apropiados. Se utilizan dobles controlados cuando el objetivo es comprobar una interfaz o un fallo de transporte; no se confunde esa prueba con una validación contra un proveedor real.

### 6.3. PDF y fuentes

El fixture de reporte registra una familia sintética compatible cuando la fuente de producción no está disponible para la suite. Permite verificar composición y contratos de PDF en entornos de pruebas. No significa que el entregable de producción pueda sustituir silenciosamente su tipografía exigida ni constituye evidencia visual de un PDF real.

## 7. Runner oficial

La entrada de ejecución integral es `scripts/validation/run_tests.py`. El menú de validación de software utiliza la infraestructura de este runner.

```text
python scripts/validation/run_tests.py --preflight --coverage -- -q
```

El runner distingue sus argumentos de los argumentos de pytest:

| Opción | Función |
|---|---|
| --preflight | Activar verificaciones técnicas y de integridad. |
| --coverage | Solicitar cobertura del paquete. |
| --json | Seleccionar salida estructurada. |
| -- | Delimitar argumentos destinados a pytest. |

La ausencia de pytest-cov se registra como limitación cuando se solicita cobertura. Ejecutar regresión sin ese plugin no produce un certificado integral con cobertura.

### 7.1. Ciclo de ejecución

```mermaid
flowchart TD
    A[Seleccionar alcance] --> B[Crear identidad de run y sesión]
    B --> C[Aislar entorno y capturar identidad inicial]
    C --> D[Inventario protegido y preflight si se solicita]
    D --> E[Ejecutar pytest]
    E --> F[Capturar JUnit, colección y cobertura]
    F --> G[Comprobar artefactos e identidad final]
    G --> H[Clasificar resultado]
    H --> I[Publicar resumen, evidencia y reportes]
    I --> J[Actualizar índices y revisar retención]
```

El proceso de pytest utiliza el intérprete actual. El runner evita heredar PYTEST_ADDOPTS, PYTHONPATH y overrides de workspace que puedan alterar el alcance o importar una instalación anterior. Deshabilita instalación automática de dependencias en el entorno de pruebas. La caché Python, Matplotlib y Ruff queda separada de las fuentes.

### 7.2. Verificaciones de preflight

| Identificador | Verificación |
|---|---|
| retired_imports | Referencias internas a rutas retiradas. |
| syntax | Sintaxis de archivos Python versionados. |
| dependency_graph | Fronteras y dependencias del código. |
| code_size | Límite físico de archivos. |
| portability | Referencias de rutas y portabilidad. |
| startup_imports | Importación de lifecycle y menú sin lanzar aplicación. |
| lint | Análisis estático mediante Ruff. |
| test_architecture | Organización y clasificación de la suite. |

Las siete verificaciones iniciales se implementan en software_checks.py; la auditoría de test_architecture se incorpora por separado. Los códigos de salida, duración y rutas de logs quedan identificados.

### 7.3. Integridad

El inventario de artefactos protegidos se captura antes y después del trabajo cuando se solicita preflight. Compara disponibilidad e identidad de entradas y artefactos seleccionados. Una diferencia o una verificación no disponible puede impedir la certificación.

La comprobación se delimita a entradas científicas y modelos seleccionados; no escanea exhaustivamente todos los parches crudos. No debe describirse como auditoría de absolutamente todos los bytes del workspace.

La identidad Git incluye commit, rama, huella del workspace y estado del checkout. Cambiar código o el commit durante la ejecución impide atribuir el certificado a una revisión estable.

## 8. Evidencia y clasificación de resultados

| Estado | Condición conceptual |
|---|---|
| passed | Ejecución aprobada y guardas de certificación satisfechas para su contrato. |
| failed | Fallo de pytest, errores de colección o verificaciones fallidas. |
| incomplete | Evidencia insuficiente, cobertura solicitada ausente, colección no acreditada, omisiones o identidad no estable. |
| cancelled | Interrupción registrada. |

El resultado de pytest y el resultado de la validación son entidades distintas. Un exit code de pytest igual a cero no anula una guarda de integridad. Tampoco debe informarse una ejecución con cero casos como validación exitosa.

La clasificación utiliza JUnit y evidencia de colección; no se reconstruye el total a partir de una línea de consola. El número de módulos de tests no coincide necesariamente con el número de casos parametrizados.

## 9. Almacenamiento

```text
results/tests/
├── validation/
│   ├── index.json
│   └── runs/<run_id>/
├── focused/
│   ├── index.json
│   └── runs/<run_id>/
└── retention/

logs/sessions/<session_id>/operations/<operation_id>/
```

| Producto | Responsabilidad |
|---|---|
| summary.json | Identidad, estado, contabilidad, alcance y comprobaciones. |
| junit.xml | Evidencia estructurada de ejecución de pytest. |
| coverage.xml | Cobertura cuando fue solicitada y obtenida. |
| architecture.json | Resultado de auditoría de organización cuando procede. |
| Evidencia de criterios | Correspondencia con contratos y resultados observados. |
| Reportes y vistas tabulares | Consulta de resultados por categoría y alcance. |
| Logs y eventos | Diagnóstico de preflight y evolución de ejecución. |

Los resultados focalizados no reemplazan la última validación integral. Los índices separan ámbito y perfil. La retención debe conservar evidencia vigente y relevante, fallos con identidad y referencias activas. Los scripts de validación no eliminan módulos de tests por el hecho de que una ejecución anterior haya sido aprobada.

## 10. Verificación científica y técnica

Los contratos fundamentales incluyen ausencia de fuga entre particiones, procedencia de datos, semántica de representación, ajuste exclusivo en TRAIN, recuperación compatible de checkpoints, selección con guardas y publicación sin activación automática.

Las pruebas estructurales verifican además que los cálculos científicos no se trasladen a la CLI o el renderizador, que los modelos permanezcan independientes y que las rutas canónicas no dependan de archivos Markdown.

La suite puede utilizar un conjunto controlado de entradas para verificar estos procedimientos. La certificación de un release científico exige evidencia adicional de población, protocolo, comparación y evaluación exterior. La cobertura mide líneas ejecutadas, no la proporción de criterios científicos aceptados.

## 11. Contrato de mantenimiento

- Clasificar cada prueba por su finalidad principal.
- Mantener los marcadores transversales y asociaciones de criterio.
- Utilizar fixtures acotados y no alterar artefactos productivos.
- Verificar el comportamiento relevante, no solamente la existencia de símbolos.
- Registrar casos omitidos y limitaciones sin convertirlos en aprobaciones.
- Preservar la identidad de evidencia al reorganizar tests.
- Separar los resultados generados del código de la suite.
- Revisar los límites estructurales de la implementación sin fragmentar responsabilidades artificialmente.

ARQ-089 a ARQ-098 describen la arquitectura de pruebas; ARQ-051/052 los controles de tamaño y organización; ARQ-099 a ARQ-107 y ARQ-109 la observabilidad, persistencia y verificación transversal. Los contratos de M1 y M2 permanecen identificados en sus familias de criterios.

Este documento explica la infraestructura de verificación, no certifica una ejecución específica ni sustituye sus resúmenes y evidencias.
