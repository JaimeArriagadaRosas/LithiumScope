# Persistence

## 1. Responsabilidad

Persistence conserva y recupera modelos entrenados, su identidad, metadata y selección activa. No realiza adquisición ni entrena durante la carga. Un directorio con un peso serializado no es suficiente para certificar el contrato científico ni habilitar una inferencia.

La selección explícita evita el comportamiento de elegir por fecha el último candidato creado. Se distingue entre guardar una variante, evaluar su evidencia, instalar un paquete y activar el artefacto elegido.

## 2. Componentes

| Archivo | Función |
|---|---|
| save_model.py | Guardar bundle candidato de forma atómica y sin sobrescribir una identidad publicada. |
| load_model.py | Resolver y cargar el modelo activo explícito. |
| model_deserialization.py | Deserializar artefactos confiables con compatibilidad histórica acotada. |
| model_registry.py | Inventariar metadata. |
| active_models.py | Leer y actualizar registro activo. |
| candidates.py | Estado y resolución de candidatos pendientes. |
| final_fit_contract.py | Congelar el contrato de ajuste definitivo y verificar artefacto nuevo. |

## 3. Identidades y ciclo

```mermaid
flowchart TD
    A[Fit definitivo de un candidato] --> B[Congelar contrato]
    B --> C[Serialización y verificación]
    C --> D[Candidato registrado]
    D --> E[Evaluación explícita]
    E --> F{Autorización de activación}
    F -->|No| G[Conservar candidato]
    F -->|Sí| H[Registro activo]
    H --> I[Carga para inferencia]
    J[Bundle instalado y verificado] --> H
```

La representación es conceptual: la promoción científica posee guardas independientes y puede permanecer bloqueada. No existe una transición automática de todo candidato evaluado al registro activo.

| Concepto | Identidad |
|---|---|
| Run | Ejecución y evidencia de entrenamiento. |
| Bundle | Estimador, esquema y metadata compatibles. |
| Candidato | Artefacto persistido cuyo estado de evaluación es independiente. |
| Instalado | Artefacto incorporado por el instalador. |
| Activo | Referencia explícita en el registro local. |
| Publicado | Identidad de distribución externa. |

## 4. Escritura y verificación

`save_model_bundle` conserva el artefacto bajo su identidad de run. La publicación utiliza staging y guardas para impedir reemplazar silenciosamente un modelo ya existente. Los metadatos registran el contrato de esquema, algoritmo y contexto de ajuste; los archivos asociados dependen del tipo y versión de artefacto.

El contrato de fit final vincula datos, parámetros, esquema y evidencia de desarrollo. `freeze_final_fit` congela la identidad; `verify_frozen_fit` comprueba su compatibilidad; `verify_serialized_candidate` verifica el artefacto recién guardado. El resultado de la verificación de serialización no certifica automáticamente desempeño externo.

## 5. Carga y compatibilidad

`active_model_path` resuelve la referencia del modelo activo. `load_latest_model`, pese a su nombre histórico, exige activación explícita. Un candidato reciente no se usa como fallback silencioso.

El deserializador posee el tratamiento de rutas/clases de artefactos históricos. Esta responsabilidad no obliga a conservar módulos puente en el árbol fuente. La compatibilidad de carga debe acompañarse de paridad de inferencia cuando se evalúa un modelo histórico. Joblib/pickle solo se carga desde artefactos de origen confiable y verificados; no es un formato seguro para entradas arbitrarias.

## 6. Contratos de inferencia

El bundle M1 incluye estimador y esquema tabular, transformación y perfil de aplicabilidad cuando corresponda. El bundle M2 incluye nombres de features, bandas, representación y umbral operativo, además de componentes híbridos si aplican. La metadata no debe diferir del comportamiento del estimador cargado.

La identidad y hash del artefacto se registran junto con cada predicción. Un modelo incompatible, ausente o con contrato dañado debe generar un bloqueo explícito. No volver a entrenar para resolver un error de carga.

## 7. Registro y transacciones

`set_active_models` y `set_active_model` son los puntos explícitos de actualización. Distribution coordina la instalación y verificación previa; Evaluation produce evidencia y decisiones de candidatos. Persistence no decide superioridad a partir de métricas ni publica releases. Los estados de candidato pueden conservar bloqueos, pendientes y resultados de evaluación sin cambiar el registro activo.

## 8. Verificación

Las pruebas de lifecycle, serialización, releases y predicción deben cubrir ausencia de modelo activo, activación explícita, hashes, paridad y rechazo de artefactos incompatibles. ARQ-048 asigna evaluación/promoción a los componentes apropiados; ARQ-020 y ARQ-040 exigen reutilizar persistencia. La compatibilidad histórica se demuestra mediante el contrato del artefacto, no manteniendo duplicados de código retirado.
