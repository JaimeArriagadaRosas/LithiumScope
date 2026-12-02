# Arquitectura

## Alcance arquitectónico

Este documento describe la organización del código, las fronteras de responsabilidad, los contratos y los flujos que relacionan los componentes. Comprende los quince paquetes principales de `src/lithiumscope/`, los puntos de entrada, la configuración, el almacenamiento y la infraestructura de verificación.

## 1. Estilo arquitectónico

La arquitectura es un **monolito modular de ejecución local**. Los módulos comparten entorno Python y espacio de trabajo; no requieren un servidor propio ni despliegues independientes. Los servicios externos intervienen en adquisición o distribución, no en toda inferencia local.

| Decisión | Motivación | Consecuencia |
|---|---|---|
| Monolito modular | Evitar complejidad operativa innecesaria. | Fronteras explícitas en un único paquete instalable. |
| Separación por responsabilidad | Evitar funciones de interfaz, cálculo y almacenamiento mezcladas. | Orquestadores coordinan servicios especializados. |
| Independencia M1/M2 | Tareas, entradas y validaciones distintas. | Entrenamiento e inferencia separados; integración posterior. |
| Contratos explícitos | Evitar incompatibilidades silenciosas. | Esquemas, manifiestos, estados y hashes. |
| Persistencia versionada | Conservar identidad y trazabilidad. | Candidato, instalado, activo y publicado son estados distintos. |
| Laboratorio independiente | Evitar que las hipótesis alteren el entrenamiento habitual. | Campañas optativas y evidencias propias. |

![Vista modular de referencia](../assets/architecture.svg)

Los diagramas gráficos conservados son vistas conceptuales; las rutas y fronteras vigentes se describen en las tablas y flujos siguientes.

## 2. Organización física

```text
LithiumScope/
├── main.py                 # Entrada desde el checkout
├── pyproject.toml          # Metadatos, dependencias y entradas instaladas
├── setup.py                # Empaquetado de defaults y recursos
├── MANIFEST.in             # Inclusiones de distribución fuente
├── .github/                # Integración continua
├── src/lithiumscope/       # Implementación
├── config/                 # Configuración física canónica
├── scripts/                # Lanzadores y herramientas
├── tests/                  # Verificación por finalidad
├── data/                   # Fuentes y productos de datos
├── examples/               # Entradas de demostración
├── models/                 # Artefactos locales y registro activo
├── results/                # Resultados y evidencias
├── logs/                   # Sesiones y operaciones
├── .cache/                 # Material regenerable
└── docs/                   # Documentación explicativa y recursos gráficos
```

Las raíces locales pueden crearse durante la ejecución; no necesariamente contienen archivos versionados. Modelos entrenados, logs y caché no forman parte indiscriminadamente de Git. El layout de instalación y el de ejecución son diferentes: el código instalado incluye defaults de build, pero el workspace contiene las entradas y resultados del usuario.

## 3. Planos de responsabilidad

| Plano | Componentes | Frontera |
|---|---|---|
| Interfaz y ciclo de vida | CLI, Runtime | Invocar operaciones y presentar estados. |
| Datos | Datasets, Tools | Adquirir, leer, adaptar y validar fuentes. |
| Cálculo científico | Model 1, Model 2 | Preparación, entrenamiento, evaluación e inferencia por modelo. |
| Evaluación y laboratorio | Evaluation, Experiments | Comparación de candidatos y estudios explícitos. |
| Inferencia conjunta | Prediction, Core/scientific/integration | Emparejar resultados independientes y calcular relaciones. |
| Entregables | Reporting, Results | Representar y conservar evidencia. |
| Artefactos entrenados | Persistence, Distribution | Guardar, cargar, verificar e instalar. |
| Infraestructura | Core, Resources | Configuración, identidad, logging y cómputo. |

## 4. Ciclo de ejecución

![Flujo de ejecución de referencia](../assets/workflow.svg)

```mermaid
flowchart TD
    A[main.py o entrada instalada] --> B[Runtime y preboot]
    B --> C{Requisitos esenciales}
    C -->|No| D[Reporte y salida controlada]
    C -->|Sí| E[CLI]
    E --> F[Entrenamiento o refinamiento]
    E --> G[Predicción]
    E --> H[Consulta y empaquetado]
    E --> I[Instalación]
    E --> J[Laboratorio]
    F --> K[Candidatos y evidencia]
    G --> L[Resultados predictivos]
    H --> M[Evidencias existentes]
    I --> N[Registro local]
    J --> O[Resultados descriptivos o experimentales]
    K --> P[Retorno al menú]
    L --> P
    M --> P
    N --> P
    O --> P
    P --> E
```

El preboot comprueba Python, configuración, permisos y dependencias. Distingue requisitos esenciales de extras científicos. La preparación de fuentes no se dispara por consultar el menú. El cierre coordina recursos, logs y temporales propios; una operación bloqueada no se convierte en exitosa por el mero retorno al menú.

## 5. Flujos científicos

### 5.1. M1

```text
Fuentes geoquímicas -> adaptación y conciliación -> preparación canónica
    -> EDA / preflight -> matriz + target + grupos
    -> competencia y validación -> OOF y selección
    -> ajuste final / candidato -> persistencia
    -> inferencia según esquema del artefacto activo
```

EDA y entrenamiento comparten procedimientos deterministas de preparación; las transformaciones aprendidas se limitan a TRAIN. La competencia y el ajuste especializado conservan identidad de datos, particiones, algoritmo y configuración. Fine-tuning reutiliza las fábricas y los contratos de entrenamiento sin duplicar estimadores. La salida identifica concentración estimada, perfil de aplicabilidad e intervalos empíricos disponibles.

### 5.2. M2

```text
Muestras y coordenadas -> escenas y parches Sentinel-2
    -> calidad + extracción espectral -> matriz + etiquetas + grupos
    -> competencia espacial -> calibración y evaluación
    -> refinamiento / evaluación final -> candidato versionado
    -> inferencia compatible con bandas y features del artefacto
```

La identidad de representación, calidad y particiones se conserva en los artefactos. Los umbrales de etiqueta y decisión operativa son responsabilidades distintas. El flujo final puede comparar evidencia sellada y componentes espectrales y geográficos sin repetir todos los ajustes. Las representaciones históricas no se equiparan por dimensionalidad.

### 5.3. Integración posterior

```mermaid
flowchart LR
    A[Entrada tabular] --> B[Inferencia M1]
    C[Entrada multibanda] --> D[Inferencia M2]
    B --> E[Emparejamiento case_id]
    D --> E
    E --> F[Análisis e interpretación]
    F --> G[Decisión relativa]
    F --> H[Tablas y figuras]
    G --> I[Reporte]
    H --> I
```

La predicción de M1 no es una feature de M2. Los modelos se relacionan después de inferir. Las advertencias, abstenciones y ausencia de datos forman parte del contrato; Reporting no completa resultados científicos faltantes.

![Competencia y resultados de referencia](../assets/competition-results.svg)

## 6. Identidad y persistencia

| Identidad | Significado | No implica |
|---|---|---|
| Sesión | Ciclo de uso de la aplicación. | Entrenamiento único. |
| Operación | Invocación identificada dentro de una sesión. | Resultado completo. |
| Run | Ejecución con contrato de datos, código y configuración. | Aprobación científica. |
| Candidato | Artefacto evaluable y evidencia asociada. | Activación. |
| Modelo activo | Selección explícita del registro local. | Último directorio creado. |
| Release | Paquete publicado e identificado. | Todos los resultados locales. |
| Evidencia sellada | Inventario verificable de contenidos. | Permiso para alterar originales. |

La firma distingue trabajo compatible de una nueva identidad. Los checkpoints impiden repetir indiscriminadamente ajustes completos; las escrituras atómicas y los manifiestos separan resultados parciales de resultados publicados. Las migraciones conservan identidad lógica y verificación de integridad.

## 7. Principios y restricciones

| Principio | Aplicación |
|---|---|
| Responsabilidad única (S) | CLI despacha, pipeline coordina, preparación transforma y Reporting representa. |
| Abierto/cerrado (O) | Fábricas de estimadores y contratos de ejecución permiten incorporar familias. |
| Sustitución (L) | Estimadores respetan las interfaces de su tarea. |
| Segregación (I) | Contratos diferenciados para regresión, clasificación y representación espectral. |
| Inversión (D) | Orquestadores reutilizan servicios y contratos en vez de concentrar implementaciones. |
| Cohesión | Agrupaciones por responsabilidad real. |
| Acoplamiento | Evitar imports inversos y puentes de módulos retirados. |
| Reproducibilidad | Registrar origen, parámetros, particiones, versiones y evidencia. |

SOLID es una pauta de diseño, no una certificación formal. El límite de 300 líneas físicas y la revisión al alcanzar 20 archivos directos permiten detectar problemas, no justifican fragmentar artificialmente una responsabilidad.

Los modelos no dependen directamente el uno del otro. Core no conoce sus detalles internos; Reporting no realiza el cálculo científico. La separación TRAIN/TEST y la identidad de artefactos son fronteras obligatorias. La documentación Markdown no es fuente de configuración ni evidencia ejecutable. Los recursos gráficos conservados son una excepción explícita.

## 8. Documentación de componentes

| Documento | Ámbito | Responsabilidad |
|---|---|---|
| [CLI](CLI.md) | src/lithiumscope/cli | Interfaz y despacho. |
| [Core](CORE.md) | src/lithiumscope/core | Infraestructura y contratos compartidos. |
| [Datasets](DATASETS.md) | src/lithiumscope/datasets | Gestión, lectura y procedencia. |
| [Distribution](DISTRIBUTION.md) | src/lithiumscope/distribution | Construcción e instalación de bundles. |
| [Evaluation](EVALUATION.md) | src/lithiumscope/evaluation | Candidatos y holdout. |
| [Experiments](EXPERIMENTS.md) | src/lithiumscope/experiments | Laboratorio científico. |
| [Model 1](MODEL_1.md) | src/lithiumscope/model_1 | Regresión y refinamiento. |
| [Model 2](MODEL_2.md) | src/lithiumscope/model_2 | Clasificación espacial y evaluación final. |
| [Persistence](PERSISTENCE.md) | src/lithiumscope/persistence | Registro y almacenamiento de modelos. |
| [Prediction](PREDICTION.md) | src/lithiumscope/prediction | Inferencia y análisis integrado. |
| [Reporting](REPORTING.md) | src/lithiumscope/reporting | Composición y renderizado. |
| [Resources](RESOURCES.md) | src/lithiumscope/resources | Planificación y monitorización. |
| [Results](RESULTS.md) | src/lithiumscope/results | Custodia y organización de evidencias. |
| [Runtime](RUNTIME.md) | src/lithiumscope/runtime | Inicialización y cierre. |
| [Tools](TOOLS.md) | src/lithiumscope/tools | Adquisición e inspección. |
| [Scripts](SCRIPTS.md) | scripts | Entradas ejecutables del checkout. |
| [Tests](TESTS.md) | tests | Arquitectura de verificación. |
| [Config](CONFIG.md) | config | Parámetros y consumidores. |
| [Storage](STORAGE.md) | workspace | Organización física de artefactos. |

Los criterios ARQ-051/052 identifican límites estructurales; ARQ-020/040, reutilización de componentes; ARQ-049/073, fronteras y compatibilidad. La asociación de criterios con pruebas se conserva en los catálogos técnicos. No se certifica cumplimiento por la existencia de esta documentación.
