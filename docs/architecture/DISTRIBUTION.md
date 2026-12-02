# Distribution

## 1. Responsabilidad

Distribution construye paquetes distribuibles de modelos, consulta catálogos de releases, descarga archivos verificables y dirige su instalación transaccional. Gestiona también paquetes de demostración. No entrena modelos ni empaqueta por sí mismo toda la evidencia científica local; esa responsabilidad pertenece a Results.

## 2. Organización

| Archivo | Función |
|---|---|
| github_releases.py | Modelo de release, parseo, consulta, caché y descarga de assets. |
| transport.py | HTTP/HTTPS acotado, reintentos y recuperación sin deshabilitar certificados. |
| local_archive.py | Resolver ZIP local explícito y digest confiable. |
| bundle_validation.py | Extracción segura, verificación de manifest, artefactos y deserialización. |
| installer.py | Transacción de preparación e instalación; contratos InstalledModel/InstallationResult. |
| model_bundle.py | Manifest de candidato y construcción de bundle de modelos. |
| release_entries.py | Resolver entradas desde catálogo o modelo instalado sin importar de vuelta al orquestador. |
| demonstration_bundle.py | Construir paquete de demostración verificable. |

## 3. Clases de distribución

| Producto | Contenido | Propietario |
|---|---|---|
| Wheel/sdist | Código, configuración canónica de build y marca gráfica. | Herramientas de build. |
| Bundle de modelos | Artefactos y metadata identificados para instalar. | Distribution. |
| Paquete de demostración | Entregables y procedencia de una ejecución. | Distribution. |
| Paquete de evidencia científica | Tablas, manifiestos, evidencia deduplicada y restauración. | Results/packaging. |

Un ZIP de evidencia no se instala como modelo y un bundle de modelos no demuestra todos los experimentos que originaron sus pesos. Los datos originales y material privado no se agregan automáticamente a ninguno de los productos.

## 4. Consulta y transporte

El catálogo utiliza configuración de repositorio, prefijo de tag, sufijo de asset, timeout y límites. Los objetos ModelRelease contienen identidad del recurso publicado. La caché permite consultar catálogo previo bajo condiciones compatibles; debe distinguirse catálogo cached de consulta remota actual.

Los reintentos son acotados; no se desactiva TLS para resolver un error de red. La descarga se comprueba contra los límites y digest declarado antes de abrir el archivo. Un ZIP local necesita su referencia confiable; no se ejecuta una deserialización por seleccionar cualquier archivo.

## 5. Instalación

```mermaid
flowchart TD
    A[Release seleccionado] --> B[Obtener archivo]
    B --> C[Verificar identidad y tamaño]
    C --> D[Extraer en staging seguro]
    D --> E[Validar manifest y artefactos]
    E --> F[Verificar carga compatible]
    F --> G{Todo válido}
    G -->|Sí| H[Instalar y registrar]
    G -->|No| I[Abortar y preservar estado]
```

`bundle_validation.py` inspecciona rutas de miembros y manifiestos, descubre artefactos y verifica hashes y consistencia. No permite que un miembro del ZIP escriba fuera del destino. La deserialización se restringe a artefactos confiables, y la compatibilidad se verifica antes de registrar modelos.

`installer.py` conserva la transacción y su estado; los colaboradores de validación no importan el instalador. Se preparan los destinos antes de actualizar el registro. Si falla la verificación o instalación se conserva el estado previo según las guardas del flujo, sin seleccionar una versión diferente por conveniencia.

## 6. Construcción de bundles

`model_bundle.py` resuelve entradas seleccionadas y construye manifest y ZIP. `release_entries.py` distingue evidencia de catálogo local y modelos instalados, utilizando dependencias proporcionadas por el orquestador. No exige cargar todos los modelos históricos ni crea una referencia inexistente.

La selección de entradas conserva algoritmo, run y hashes efectivos. Un candidato nominado de desarrollo no es por sí mismo publicable. Los requisitos de evaluación y promoción siguen siendo condiciones externas a la construcción física del ZIP.

## 7. Build e instalación del software

El checkout contiene los defaults de configuración y el recurso de portada. setup.py crea las copias internas de build; MANIFEST.in declara inclusiones. No se modifica la configuración del usuario durante el build. Una instalación desde wheel resuelve sus propios defaults y workspace; no requiere la estructura del checkout ni una conexión con GitHub para importar el paquete.

## 8. Verificación

Las pruebas de bundles comprueban manifiestos, hashes, extracción, rutas inseguras, ausencia de artefactos y rollback. Las de wheel verifican defaults y recursos. La paridad de carga debe comprobarse con artefactos históricos de origen confiable cuando estén disponibles. ARQ-048 exige separar empaquetado de demostración y evaluación de candidatos; ARQ-049 protege funcionalidad y compatibilidad. La autorización de publicación no se infiere de una construcción correcta.
