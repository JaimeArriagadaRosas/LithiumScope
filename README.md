<h1 align="center">
  <img src="docs/assets/lithiumscope.svg" width="64" alt="Símbolo de LithiumScope" valign="middle">
  LithiumScope
</h1>

<p align="center"><strong>Predicción de concentración de litio y prospectividad espacial mediante aprendizaje automático</strong></p>

<p align="center">Python 3.11+ · Geoquímica · Sentinel-2 · Investigación aplicada</p>

## Introducción

LithiumScope es una aplicación local, modular y reproducible para investigar la concentración de litio en muestras de roca y la prioridad exploratoria de áreas geográficas. Integra aprendizaje automático, geoquímica, teledetección y evaluación científica en un mismo entorno, sin requerir un servidor permanente.

LithiumScope es un proyecto académico independiente que toma como antecedentes temáticos y metodológicos el Proyecto Anillo OASIS ATE240015 y la memoria académica relacionada. La autoría del software y las atribuciones correspondientes se detallan en la sección de créditos.

## Documentación

| Sección | Contenido |
|---|---|
| [Arquitectura](docs/architecture/ARCHITECTURE.md) | Organización del software, componentes, responsabilidades, contratos y flujos. |
| [Datasets](docs/datasets/DATASETS.md) | Fuentes investigadas, procedencia, variables, EDA, calidad, admisión y descarte. |
| [Operaciones](docs/operations/OPERATIONS.md) | Instalación, utilización, configuración, reproducibilidad y empaquetado. |
| [Teoría](docs/theory/THEORY.md) | Fundamentos matemáticos, geológicos, estadísticos y predictivos; metodología y glosario. |

## Funcionalidades

| | Modelo 1 (M1) | Modelo 2 (M2) |
|---|---|---|
| Problema | Regresión geoquímica | Clasificación y priorización espacial |
| Entrada de inferencia | Composición y contexto de una muestra de roca | Parches Sentinel-2 L2A y, para candidatos híbridos, coordenadas verificadas |
| Objetivo de entrenamiento | Concentración de Li observada (ppm) | Etiqueta derivada de Li observado |
| Salida | Concentración estimada (ppm), aplicabilidad e intervalo empírico cuando está disponible | Score de prospectividad relativa, prioridad y aplicabilidad |
| Evaluación | RMSE, MAE, R² y diagnósticos de residuos | ROC-AUC, Average Precision, Balanced Accuracy y Brier |

Los dos modelos se entrenan y ejecutan independientemente. La predicción integrada utiliza una política posterior de preselección geoquímica y priorización espacial; el resultado de M1 no es una característica de M2.

La aplicación también permite:

- Analizar y preparar datasets, evaluar su calidad y comparar tratamientos.
- Entrenar familias de estimadores mediante competencia y optimización de hiperparámetros; ejecutar fine-tuning dirigido de M1 o M2.
- Realizar predicciones individuales, integradas y una demostración automática de diez casos conocidos.
- Generar informes científicos PDF, archivos Excel, tablas, figuras, diagnósticos y manifiestos de ejecución.
- Consultar métricas, recuperar modelos publicados y ejecutar estudios del laboratorio científico.

## Arquitectura

![Arquitectura modular de LithiumScope](docs/assets/architecture.svg)

El código se distribuye por responsabilidades dentro de `src/lithiumscope/`. Los componentes de datos, modelos, evaluación, predicción, persistencia, informes y ejecución mantienen contratos explícitos. La interfaz de consola coordina las operaciones y la configuración conserva las políticas de cada modelo.

| Ruta | Responsabilidad |
|---|---|
| `src/lithiumscope/` | Implementación de la aplicación y sus componentes científicos. |
| `config/` | Configuraciones de ejecución, datos, entrenamiento y refinamiento. |
| `scripts/` | Validación, mantenimiento y recuperación de evidencias. |
| `tests/` | Pruebas de arquitectura, funcionalidad, integración y comportamiento científico. |
| `data/`, `models/`, `results/`, `logs/` | Datos, artefactos, resultados y registros de ejecución según disponibilidad local. |
| `docs/` | Documentación especializada y recursos gráficos. |

## Instalación e inicio rápido

Requisitos: Git, Python 3.11 o superior y un entorno con acceso de lectura y escritura. La GPU es opcional; los recursos necesarios dependen del estimador y del tamaño de los datos.

**Windows (PowerShell)**

```powershell
git clone https://github.com/JaimeArriagadaRosas/LithiumScope.git
cd LithiumScope
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[ml,imagery]"
.\.venv\Scripts\python.exe main.py
```

**Linux y macOS**

```bash
git clone https://github.com/JaimeArriagadaRosas/LithiumScope.git
cd LithiumScope
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[ml,imagery]"
.venv/bin/python main.py
```

Para desarrollo y pruebas, instalar los extras `.[ml,imagery,dev]`. El paquete también declara los comandos `lithiumscope` y `lithiumscope-inspect`. Una instalación independiente puede utilizar `~/.lithiumscope/` como espacio de trabajo o la ruta definida mediante `LITHIUMSCOPE_HOME`. Los modelos y datos necesarios deben estar disponibles para la operación seleccionada.

## Utilización

```text
1. Realizar predicción
2. Entrenar modelos
3. Métricas y resultados
4. Cargar modelo versionado
5. Laboratorio de simulaciones
0. Salir
```

| Opción | Alcance |
|---|---|
| 1 | Predicción integrada, demostración automática o inferencia individual. |
| 2 | Competencia de M1, M2 o ambos; fine-tuning individual de M1 y M2. |
| 3 | Visualización de PDF/Excel, métricas, EDA, pruebas, empaquetado y limpieza. |
| 4 | Instalación de modelos publicados mediante assets compatibles de GitHub Releases. |
| 5 | EDA, preparación, comparaciones científicas, evaluación de tratamientos y validación del software. |
| 0 | Volver al nivel anterior o salir. |

Para probar modelos publicados sin volver a entrenarlos, utilizar la opción 4 y seleccionar después la inferencia o demostración compatible. Los pesos no se incluyen necesariamente en el clon. El instalador utiliza los bundles `-artifacts.zip`, no los archivos automáticos Source code de GitHub.

El entrenamiento y la evaluación de candidatos no reemplazan automáticamente el modelo activo ni crean un release. El refinamiento simultáneo de ambos modelos permanece reservado.

## Resultados científicos

Los resultados de cierre de desarrollo del 1 de diciembre de 2026 corresponden a poblaciones y protocolos distintos:

| Indicador | M1 — XGBoost academic_domain | M2 — Extra Trees híbrido |
|---|---:|---:|
| Observaciones de evaluación | 3.028 | 759 |
| Representación | 33 predictores | 170 descriptores espectrales y componente geográfico |
| RMSE medio (ppm) | 4,700720 | — |
| MAE medio (ppm) | 3,126058 | — |
| R² medio | 0,656599 | — |
| ROC-AUC media | — | 0,659163 |
| Average Precision media | — | 0,477898 |
| Balanced Accuracy operativa media | — | 0,638506 |
| Brier medio | — | 0,182272 |

M1 se ajustó en el dominio académico de 6–43 ppm, con evaluación aleatoria de desarrollo y un contraste espacial retrospectivo. M2 utiliza validación agrupada espacial y 755 observaciones elegibles para ajuste final. Las cifras no representan porcentajes de error ni son comparables entre tareas.

**Estado de publicación.** Ambos resultados corresponden a candidatos de desarrollo, con `release_gate_pass=false`; no constituyen validación externa independiente ni autorización de promoción. Los artefactos disponibles en [GitHub Releases](https://github.com/JaimeArriagadaRosas/LithiumScope/releases) pueden corresponder a modelos anteriores. La selección activa local depende del bundle instalado.

## Reproducibilidad y datos

M1 se apoya en el mirror histórico Mamani09 y registros armonizados de GEOROC. M2 vincula observaciones geoquímicas con imágenes Sentinel-2; las fuentes nuevas admitidas provisionalmente y los descartes se documentan en el catálogo de datasets.

Cada ejecución conserva, según su contrato, identificador `run_id`, configuración, versión de código, población, particiones, hashes, métricas y evidencias. Los checkpoints compatibles permiten reanudar operaciones sin confundir campañas diferentes. Los pesos, imágenes y datasets grandes pueden permanecer fuera de Git; no se presume su disponibilidad desde un clon limpio.

## Calidad y limitaciones

La validación del software incluye pruebas automatizadas, controles de arquitectura, análisis estático y cobertura. Con los extras de desarrollo instalados, puede ejecutarse:

```bash
python scripts/validation/run_tests.py --preflight --coverage -- -q --continue-on-collection-errors tests
```

La validación técnica no certifica generalización científica. Las predicciones dependen de la representatividad, calidad, procedencia y compatibilidad de las entradas. M1 no acredita rendimiento fuera del dominio evaluado; M2 no mide litio directamente ni expresa una probabilidad de encontrar un yacimiento económicamente viable. Ningún resultado sustituye el análisis de laboratorio, la interpretación geológica, el trabajo de terreno ni una evaluación económica.

Cargar modelos serializados como `.joblib` puede ejecutar código. Utilizar únicamente artefactos de procedencia confiable; un hash SHA-256 verifica integridad, no confianza en el origen.

## Autoría, citación y licencia

**Autor del software:** Jaime Arriagada Rosas.

- [Créditos y contexto académico](CREDITS.md)
- [Citación del software](CITATION.cff)
- [Licencia académica y no comercial](LICENSE)

LithiumScope es un proyecto académico de código fuente de acceso público, orientado a la investigación, la enseñanza y la experimentación científica. Su licencia permite gratuitamente el uso, la modificación y la redistribución con fines no comerciales, incluida la evaluación universitaria. La explotación comercial requiere un acuerdo previo y escrito con el titular de los derechos correspondientes, sujeto a las condiciones económicas acordadas.

Los materiales y datasets de terceros conservan sus propias condiciones de utilización, atribución y redistribución.
