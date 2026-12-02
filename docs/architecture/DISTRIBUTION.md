# DISTRIBUTION

Distribuir e instalar paquetes sin modificar los modelos por entrenamiento.

Código: [src/lithiumscope/distribution/](../../src/lithiumscope/distribution/). 9 módulos Python en la revisión de origen.

## Flujo y límites

github_releases.py y transport.py descubren y transfieren assets. bundle_validation.py valida manifiestos, identidad, deserialización y extracción segura; installer.py dirige instalación transaccional y registro de modelos mediante Persistence. model_bundle.py y release_entries.py construyen paquetes de modelos; demonstration_bundle.py gestiona demostraciones y local_archive.py lectura de archivos. La evidencia científica ZIP se empaqueta en Results, no aquí.

[Arquitectura general](ARCHITECTURE.md).
