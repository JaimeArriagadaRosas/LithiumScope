# Arquitectura de LithiumScope

LithiumScope es una aplicación Python local con dos modelos independientes y una capa de interpretación conjunta. La raíz contiene el arranque, configuración, paquetes, scripts, pruebas y espacios de trabajo. El código fuente sigue el layout src; los resultados no forman parte del código.

![Arquitectura general](../assets/architecture.svg)

## Flujo

- Runtime resuelve entorno y rutas; CLI delega cada operación.
- Datasets y Tools proporcionan fuentes verificadas. Model 1 y Model 2 preparan, entrenan y evalúan de forma independiente.
- Persistence conserva los artefactos y sus esquemas; Evaluation compara candidatos y evalúa holdouts sin promoción automática.
- Prediction ejecuta inferencia y empareja casos; Core calcula análisis conjunto; Reporting representa las evidencias; Results las conserva.
- Experiments aísla los estudios metodológicos. Resources administra los recursos. Distribution valida e instala bundles.

## Principios

Separación por responsabilidad, dependencias dirigidas, contratos explícitos, rutas canónicas, ausencia de módulos puente, límite de 300 líneas de código y revisión de directorios con más de 20 archivos. Evitar fragmentación por métricas de tamaño si las responsabilidades pueden mantenerse juntas. El modelo activo, un candidato experimental y un release son identidades distintas. La separación de TRAIN y TEST es una frontera científica, no solo técnica.

## Componentes

- [CLI](CLI.md): Interfaz de consola y delegación de operaciones.
- [CORE](CORE.md): Contratos y mecanismos compartidos, sin dependencia directa de los modelos.
- [DATASETS](DATASETS.md): Adaptar y verificar fuentes sin entrenar modelos.
- [DISTRIBUTION](DISTRIBUTION.md): Distribuir e instalar paquetes sin modificar los modelos por entrenamiento.
- [EVALUATION](EVALUATION.md): Evaluación de candidatos y holdout independiente.
- [EXPERIMENTS](EXPERIMENTS.md): Campañas reproducibles aisladas del entrenamiento operativo.
- [MODEL_1](MODEL_1.md): Regresión de concentración de litio a partir de variables geoquímicas.
- [MODEL_2](MODEL_2.md): Clasificación y prioridad espacial a partir de descriptores Sentinel-2.
- [PERSISTENCE](PERSISTENCE.md): Guardar, cargar y resolver identidad de artefactos entrenados.
- [PREDICTION](PREDICTION.md): Orquestación de inferencia y análisis posterior de modelos independientes.
- [REPORTING](REPORTING.md): Representación de evidencias ya producidas.
- [RESOURCES](RESOURCES.md): Detectar, asignar y observar recursos computacionales.
- [RESULTS](RESULTS.md): Custodia, integridad y organización de evidencias generadas.
- [RUNTIME](RUNTIME.md): Ciclo de vida de la aplicación y preparación del entorno.
- [TOOLS](TOOLS.md): Herramientas internas de adquisición, entorno e inspección.
- [Scripts](SCRIPTS.md), [tests](TESTS.md), [configuración](CONFIG.md) y [almacenamiento](STORAGE.md).

Los catálogos técnicos y evidencia se conservan fuera de la documentación; los documentos Markdown son explicativos y no contratos ejecutables. Para metodología, consultar [fundamentos](../theory/FOUNDATIONS.md).
