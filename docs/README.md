# Documentación de LithiumScope

Este índice distingue documentación vigente, requisitos originales y antecedentes de desarrollo. Los estados históricos, instrucciones de menús y ramas contenidos en bitácoras no son instrucciones vigentes. Consultar la continuidad actual antes de ejecutar operaciones.

| Área | Responsabilidad |
|---|---|
| [Arquitectura](architecture/ARCHITECTURE.md) | Diseño y responsabilidades del software |
| [Historial arquitectónico](architecture/history/) | Decisiones y reubicaciones de módulos, sin afirmar vigencia de todas las rutas anteriores |
| [Inventarios arquitectónicos](architecture/inventories/) | Instantáneas de componentes y responsabilidades |
| [Datos](data/) | Fuentes, variables y características |
| [Modelos](models/README.md) | Metodologías, estudios, diagnósticos y versiones |
| [Operaciones](operations/) | Configuración, mantenimiento, reproducibilidad y distribución |
| [Calidad](quality/) | Política de regresión, historial de pruebas y [auditoría de portabilidad](quality/PATH_PORTABILITY.md) |
| [Requisitos](requirements/) | Diagnósticos originales, consola, fuentes y trazabilidad |
| [Protocolos científicos](scientific/protocols/) | Diseño experimental y evaluación prospectiva |
| [Continuidad científica](scientific/continuity/2026-11-26/README.md) | [Plan integral](scientific/continuity/2026-11-26/PLAN_CIERRE_INTEGRAL.md), [pendientes vigentes](scientific/continuity/2026-11-26/PENDIENTES_VIGENTES.md) y estado |
| [Laboratorio científico](scientific/lab/) | Procedimientos y diagnósticos de investigación |
| [GEOROC](scientific/georoc/) | Investigación y evidencia de fuentes |
| [Historial de desarrollo](history/development/) | Planes, avances, líneas base y estados históricos |
| [Recursos gráficos](assets/) | Diagramas y gráficos de documentación |

## Catálogos operativos (fuera de documentación)

Los archivos siguientes son recursos de desarrollo versionados, no resultados ni logs. Se consumen desde el checkout del repositorio.

- [Catálogos de pruebas](../tests/catalogs/): criterios, marcadores y correspondencias de módulos.
- [Catálogos de inspección](../src/lithiumscope/tools/inspection/catalogs/): correspondencias de módulos y scripts para auditoría de imports y arquitectura.

Los inventarios JSON históricos se conservan como documentación estructurada; no se les atribuye la función de los catálogos activos. Resultados y registros generados pertenecen a results/ y logs/.

## Correspondencias de la reorganización documental

Se preservan los 34 archivos originales. Los catálogos mantienen sus bytes; se ajustan únicamente enlaces y referencias necesarios. Las rutas de origen de esta tabla son históricas, no rutas operativas ni instrucciones de recuperación.

| Origen bajo la anterior carpeta integral-refactor | Destino |
|---|---|
| HANDOFF.md | [docs/history/development/HANDOFF.md](history/development/HANDOFF.md) |
| github-development-handoff.md | [docs/history/development/github-development-handoff.md](history/development/github-development-handoff.md) |
| implementation-status.md | [docs/history/development/implementation-status.md](history/development/implementation-status.md) |
| phase-status.md | [docs/history/development/phase-status.md](history/development/phase-status.md) |
| plan.md | [docs/history/development/plan.md](history/development/plan.md) |
| progress.md | [docs/history/development/progress.md](history/development/progress.md) |
| baseline-architecture.md | [docs/history/development/baseline-architecture.md](history/development/baseline-architecture.md) |
| acquisition-canonical-relocation.md | [docs/architecture/history/acquisition-canonical-relocation.md](architecture/history/acquisition-canonical-relocation.md) |
| core-canonical-relocation.md | [docs/architecture/history/core-canonical-relocation.md](architecture/history/core-canonical-relocation.md) |
| dataset-management-relocation.md | [docs/architecture/history/dataset-management-relocation.md](architecture/history/dataset-management-relocation.md) |
| experiments-relocation.md | [docs/architecture/history/experiments-relocation.md](architecture/history/experiments-relocation.md) |
| m2-canonical-relocation.md | [docs/architecture/history/m2-canonical-relocation.md](architecture/history/m2-canonical-relocation.md) |
| prediction-relocation.md | [docs/architecture/history/prediction-relocation.md](architecture/history/prediction-relocation.md) |
| experiment-component-inventory.json | [docs/architecture/inventories/experiment-component-inventory.json](architecture/inventories/experiment-component-inventory.json) |
| prediction-component-inventory.json | [docs/architecture/inventories/prediction-component-inventory.json](architecture/inventories/prediction-component-inventory.json) |
| module-relocation.json | [src/lithiumscope/tools/inspection/catalogs/module-relocation.json](../src/lithiumscope/tools/inspection/catalogs/module-relocation.json) |
| scientific-script-relocation.json | [src/lithiumscope/tools/inspection/catalogs/scientific-script-relocation.json](../src/lithiumscope/tools/inspection/catalogs/scientific-script-relocation.json) |
| regression-policy.md | [docs/quality/regression-policy.md](quality/regression-policy.md) |
| test-architecture-closure.md | [docs/quality/history/test-architecture-closure.md](quality/history/test-architecture-closure.md) |
| prediction-functional-coverage.md | [docs/quality/history/prediction-functional-coverage.md](quality/history/prediction-functional-coverage.md) |
| test-relocation-20261124.json | [docs/quality/history/test-relocation-20261124.json](quality/history/test-relocation-20261124.json) |
| test-relocation-component-layout.json | [docs/quality/history/test-relocation-component-layout.json](quality/history/test-relocation-component-layout.json) |
| test-relocation-m1-diagnostics.json | [docs/quality/history/test-relocation-m1-diagnostics.json](quality/history/test-relocation-m1-diagnostics.json) |
| criterion-tests.json | [tests/catalogs/criterion-tests.json](../tests/catalogs/criterion-tests.json) |
| test-marker-scopes.json | [tests/catalogs/test-marker-scopes.json](../tests/catalogs/test-marker-scopes.json) |
| test-relocation-purpose.json | [tests/catalogs/test-relocation-purpose.json](../tests/catalogs/test-relocation-purpose.json) |
| requirements/m1-diagnostic.md | [docs/requirements/m1-diagnostic.md](requirements/m1-diagnostic.md) |
| requirements/m2-diagnostic.md | [docs/requirements/m2-diagnostic.md](requirements/m2-diagnostic.md) |
| requirements/repository-requirements.md | [docs/requirements/repository-requirements.md](requirements/repository-requirements.md) |
| requirements/console-contract.md | [docs/requirements/console-contract.md](requirements/console-contract.md) |
| sources.md | [docs/requirements/sources.md](requirements/sources.md) |
| traceability.md | [docs/requirements/traceability.md](requirements/traceability.md) |
| controlled-experiment-design.md | [docs/scientific/protocols/controlled-experiment-design.md](scientific/protocols/controlled-experiment-design.md) |
| prospective-holdout.md | [docs/scientific/protocols/prospective-holdout.md](scientific/protocols/prospective-holdout.md) |

La revisión de redundancias y vigencia, así como la revisión de pruebas, quedan separadas de esta migración. No se eliminan contenidos ni se alteran contratos científicos congelados.

## Organización adicional (A13)

- [Calidad y versionamiento de datos](data/datasets-quality-and-versioning.md).
- [Migración histórica del análisis experimental](architecture/history/experiments-analysis-migration.md).
- [Índice de scripts](../scripts/README.md): responsabilidades, rutas y uso.
