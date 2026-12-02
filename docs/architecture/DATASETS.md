# DATASETS

Adaptar y verificar fuentes sin entrenar modelos.

Código: [src/lithiumscope/datasets/](../../src/lithiumscope/datasets/). 80 módulos Python en la revisión de origen.

## Organización

| Subpaquete | Responsabilidad |
|---|---|
| `adapters/` | Normalización y adaptación por proveedor, incluidos GEOROC y Dataverse. |
| `harmonization/` | Conciliación de nombres, coordenadas e identidades. |
| `management/` | Registro, estado y resolución de fuentes de cada modelo. |
| `provenance/` | Manifiestos, identidad y trazabilidad de archivos. |
| `readers/` | Lectura de fuentes originales y tabulares. |
| `validation/` | Contratos de archivos, química, coordenadas, calidad y esquemas. |

## Flujo y límites

Los productores de adquisición están en Tools; Runtime coordina aprovisionamiento. La preparación específica y sus políticas pertenecen a cada modelo. Conservar originales, registrar hash y procedencia; distinguir una fuente candidata de una admitida.

[Arquitectura general](ARCHITECTURE.md).
