# RUNTIME

Ciclo de vida de la aplicación y preparación del entorno.

Código: [src/lithiumscope/runtime/](../../src/lithiumscope/runtime/). 12 módulos Python en la revisión de origen.

## Flujo y límites

lifecycle.py coordina inicio y cierre; preboot.py orquesta preboot_checks y preboot_report; dependencies.py comprueba dependencias; dataset_provisioning.py prepara fuentes solo cuando corresponde. cache_manager, maintenance, graceful_shutdown, progress_events y console_status gestionan entorno, caché, cierre y observación. No alterar fuentes ni modelos por arrancar.

[Arquitectura general](ARCHITECTURE.md).
