# Configuración de usuario

La configuración efectiva se toma de config/ del checkout o del workspace instalado. Conservar los YAML originales y editar únicamente campos reconocidos por Core/configuration. No agregar parámetros sin consumidor ni duplicar valores entre documentos y archivos de configuración.

- app, resources y logging: arranque, ejecución, recursos y observabilidad.
- prediction y demonstration: inferencia, entradas y demostración.
- distribution: adquisición e instalación de bundles.
- models/model_1: data, training y fine_tuning.
- models/model_2: data, imagery, training y fine_tuning.

El JSON de folds históricos de M2 es evidencia de un protocolo congelado, no configuración para rediseñar un test. Mantener separados los directorios de configuración, datos y resultados. Rutas relativas se resuelven respecto al workspace, no respecto a la carpeta actual arbitraria. LITHIUMSCOPE_HOME permite seleccionar el workspace para una instalación. Evitar rutas absolutas privadas en configuraciones destinadas a distribución.

Modificar recursos puede alterar coste y paralelismo; modificar datos, features, objetivos, folds o hiperparámetros cambia la identidad científica. No reanudar un checkpoint incompatible. La configuración guardada en el bundle gobierna el contrato de inferencia.

[Arquitectura de configuración](../architecture/CONFIG.md).
