# PERSISTENCE

Guardar, cargar y resolver identidad de artefactos entrenados.

Código: [src/lithiumscope/persistence/](../../src/lithiumscope/persistence/). 8 módulos Python en la revisión de origen.

## Flujo y límites

save_model.py y model_deserialization.py preservan el contrato de modelo; load_model.py resuelve carga; model_registry.py y active_models.py mantienen registros; candidates.py separa candidatos de activación; final_fit_contract.py verifica el contrato del ajuste definitivo. No ejecutar adquisición o fits durante la carga.

[Arquitectura general](ARCHITECTURE.md).
