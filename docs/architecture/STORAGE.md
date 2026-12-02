# Arquitectura del almacenamiento

| Raíz | Responsabilidad |
|---|---|
| data/ | Datos originales, intermedios, procesados y fuentes externas. |
| models/ | Artefactos entrenados, metadatos y registro de activación. |
| results/ | Evidencia científica y técnica por ejecución, modelo y responsabilidad. |
| logs/ | Sesiones y operaciones. |
| .cache/ | Material regenerable y temporales aislados. |
| config/ | Configuración activa del checkout. |
| docs/ | Markdown explicativo y assets gráficos conservados. |

Core/paths resuelve las raíces; Results/organization define rutas e identidades y protege referencias históricas. Los runs de M1/M2 se almacenan por modelo y operación; predicciones integradas, validación de software y paquetes tienen ámbitos propios. Una sesión de logs contiene operaciones con identidad, no copias de todos los resultados. La compacción conserva la capacidad de reconstruir las tablas y verifica sus hashes.

La limpieza excluye dependencias selladas, archivos versionados, referencias activas y material no identificado. Nunca se trata como caché el dato original, un modelo, un checkpoint necesario ni una evidencia única. Los paquetes históricos privados y los pesos no se incluyen por defecto en Git.

[Resultados](RESULTS.md) · [Empaquetado](../operations/PACKAGING.md).
