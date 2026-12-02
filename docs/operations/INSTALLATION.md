# Instalación

## 1. Requisitos y modalidades

La aplicación requiere Python 3.11 o superior y un entorno con permisos de lectura y escritura en su workspace. El checkout requiere Git para clonar y registrar procedencia. Las dependencias se declaran en `pyproject.toml`; no mantener una lista paralela de versiones instalables.

| Modalidad | Qué instalar |
|---|---|
| Checkout editable | Código fuente, dependencias esenciales y extras de la operación. |
| Wheel independiente | Paquete construido e instalado en un entorno virtual separado. |
| Inferencia con release | Software, dependencias requeridas por ambos artefactos y bundle compatible. |
| Desarrollo y pruebas | Checkout, extras científicos y de desarrollo. |

La capacidad de CPU, RAM y almacenamiento necesaria depende de la población, estimador, presupuesto de búsqueda, imágenes y evidencia. No existe una garantía de rendimiento basada únicamente en un mínimo universal de hardware. La GPU es opcional; el backend debe ser compatible con el estimador.

## 2. Dependencias

| Grupo | Bibliotecas principales | Uso |
|---|---|---|
| Esencial | numpy, pandas, scikit-learn, joblib, PyYAML | Datos, estimadores base, persistencia y configuración. |
| Esencial | requests, psutil, matplotlib, openpyxl, reportlab | Transporte, recursos, figuras y documentos. |
| ml | xgboost, catboost, optuna, torch, pytorch-tabnet | Competencia completa, búsqueda y artefactos de estas familias. |
| imagery | Pillow, rasterio, pystac-client, fsspec, aiohttp, tifffile, imagecodecs | Lectura, extracción y adquisición de imágenes. |
| dev | pytest, pytest-cov, ruff, pypdf, setuptools y dependencias científicas declaradas | Suite, cobertura, análisis estático e integridad PDF. |

El extra dev contiene algunas dependencias también presentes en ml e imagery. No representa por sí solo la instalación de todas las familias. Para trabajar con ambos modelos y ejecutar la suite completa se recomienda instalar los tres extras juntos.

## 3. Instalación desde el checkout

### 3.1. Windows (PowerShell)

Compruebe primero que el intérprete es compatible:

```powershell
python --version
git --version
```

Clonar y crear un entorno independiente:

```powershell
git clone https://github.com/JaimeArriagadaRosas/LithiumScope.git
Set-Location LithiumScope
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[ml,imagery,dev]"
```

Si existen varios intérpretes, puede elegirse explícitamente uno instalado, por ejemplo `py -3.12 -m venv .venv`. No es necesario activar el entorno cuando se invoca su ejecutable directamente.

Comprobar instalación:

```powershell
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -c "import lithiumscope; print(lithiumscope.__file__)"
```

Iniciar:

```powershell
.\.venv\Scripts\python.exe main.py
```

### 3.2. Linux y macOS

```bash
git clone https://github.com/JaimeArriagadaRosas/LithiumScope.git
cd LithiumScope
python3 --version
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[ml,imagery,dev]"
.venv/bin/python -m pip check
.venv/bin/python main.py
```

En distribuciones que separan el módulo venv en un paquete del sistema, instale el soporte correspondiente a su versión de Python antes de crear el entorno. No mezcle librerías de otro intérprete para resolver un error de importación.

### 3.3. Comandos instalados

El paquete declara dos entradas de consola:

| Comando | Función |
|---|---|
| lithiumscope | Arranque de la aplicación y menú interactivo. |
| lithiumscope-inspect | Inspección técnica del pipeline. |

Con el entorno activo se pueden invocar directamente. Sin activarlo, utilice los ejecutables de Scripts (Windows) o bin (Linux/macOS). Consulte los argumentos de la inspección con `lithiumscope-inspect --help`.

## 4. Instalación independiente mediante wheel

### 4.1. Construir la distribución

Desde un checkout con la configuración canónica completa:

```powershell
.\.venv\Scripts\python.exe -m pip install build
.\.venv\Scripts\python.exe -m build
```

En Linux/macOS sustituya la ruta del intérprete por `.venv/bin/python`. El directorio dist contiene el wheel y el sdist generados. Seleccione el nombre exacto correspondiente a la construcción; no instale automáticamente un archivo antiguo solo porque es el primero del directorio.

La construcción incorpora los YAML/JSON canónicos de configuración y el recurso de portada mediante el hook de build. No incorpora los pesos entrenados ni los datos brutos del workspace como dependencias del wheel.

### 4.2. Instalar fuera del checkout

Ejemplo para PowerShell, partiendo de la raíz del repositorio:

```powershell
Get-ChildItem .\dist\*.whl
# Reemplazar NOMBRE.whl por el archivo construido.
$wheel = (Resolve-Path '.\dist\NOMBRE.whl').Path
$testRoot = Join-Path $env:TEMP ("lithiumscope-install-" + [guid]::NewGuid())
New-Item -ItemType Directory $testRoot | Out-Null
Set-Location $testRoot
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install "${wheel}[ml,imagery]"
$env:LITHIUMSCOPE_HOME = Join-Path $testRoot 'workspace'
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\lithiumscope.exe
```

Equivalente para un shell POSIX, utilizando la ruta absoluta del wheel:

```bash
wheel=/ruta/absoluta/al/archivo.whl
test_root=$(mktemp -d)
cd "$test_root"
python3 -m venv .venv
.venv/bin/python -m pip install "${wheel}[ml,imagery]"
export LITHIUMSCOPE_HOME="$test_root/workspace"
.venv/bin/python -m pip check
.venv/bin/lithiumscope
```

El workspace temporal de prueba evita confundir la instalación con modelos o configuraciones de otro entorno. No borrar un workspace que contenga evidencias que se deseen conservar. Al terminar, restaure la variable de entorno en la sesión de shell si corresponde.

### 4.3. Qué debe comprobarse

- La importación de lithiumscope procede del entorno virtual instalado y no del checkout.
- El menú inicia y las configuraciones requeridas se resuelven.
- Los defaults se materializan cuando faltan; los valores personalizados no se sobrescriben.
- Los espacios de datos y resultados se encuentran dentro del workspace esperado.
- La generación de documentos puede localizar la marca gráfica incluida en el paquete.
- No se requiere entrenar modelos para comprobar la instalación básica.

Las pruebas del repositorio y los scripts de mantenimiento no se deben presuponer presentes en el wheel. Para validar la suite oficial se utiliza un checkout completo con su entorno de desarrollo.

## 5. Workspace y configuración inicial

| Entorno | Raíz |
|---|---|
| Checkout reconocido | Raíz del repositorio. |
| Instalación independiente | Directorio .lithiumscope del usuario. |
| Override explícito | Ruta especificada en LITHIUMSCOPE_HOME. |

Para configurar una raíz explícita en PowerShell:

```powershell
$env:LITHIUMSCOPE_HOME = 'D:\LithiumScopeWorkspace'
```

En Linux/macOS:

```bash
export LITHIUMSCOPE_HOME="$HOME/LithiumScopeWorkspace"
```

Estas asignaciones afectan el shell actual y los procesos iniciados desde él. No mueva modelos o datos entre workspaces sin comprobar sus manifests y rutas. Una instalación nueva no hereda automáticamente el registro activo de otro directorio.

La primera carga desde una distribución instalada completa los defaults ausentes. Si existe una configuración monolítica antigua e incompatible, se requiere migración explícita; no mezcle ambas estructuras ni permita que una copia nueva sustituya los parámetros de una campaña anterior.

## 6. Primera ejecución y preboot

El arranque comprueba el entorno esencial, grupos de dependencias, rutas, configuración, recursos y estado de fuentes. Puede recuperar estados de ejecuciones abandonadas y tratar dependencias esenciales según su política. El preboot normal no construye automáticamente cohortes ni descarga todos los datasets.

| Estado observado | Interpretación |
|---|---|
| core_ready | Requisitos esenciales para entrar al menú. |
| ml_ready | Disponibilidad de dependencias de aprendizaje. |
| imagery_ready | Disponibilidad de dependencias de imágenes. |
| Estado de fuente/modelo | Disponibilidad específica; no prueba calidad científica. |

La disponibilidad de dependencias por importación no garantiza que cualquier backend sea compatible. La salud del entorno (menú 5 → 4) ofrece diagnóstico sin aplicar reparaciones científicas.

## 7. Instalar modelos y realizar la primera inferencia

1. Iniciar la aplicación.
2. Elegir 4, Cargar modelo versionado.
3. Seleccionar un release con asset compatible.
4. Comprobar la confirmación de instalación y los run IDs de M1 y M2.
5. Volver al menú principal y elegir 1 para predecir.
6. Proporcionar una entrada compatible con el artefacto activo.

El instalador verifica el ZIP, manifiesto, integridad y carga de los modelos antes de registrar el conjunto activo. Si la descarga falla, el flujo puede ofrecer recuperación local bajo sus comprobaciones. No se deben descargar los archivos Source code de GitHub como si fueran bundles de modelos.

La demostración utiliza sus casos versionados; en una instalación independiente pueden faltar esos archivos auxiliares o sus imágenes. Verifique la ruta configurada y disponibilidad de las fuentes antes de invocarla. No se garantiza que cualquier clon sin datos permita entrenar o demostrar sin aprovisionamiento.

## 8. Diagnóstico de instalación

| Síntoma | Comprobación | Tratamiento |
|---|---|---|
| Python no reconocido | python --version / python3 --version | Seleccionar un intérprete compatible instalado. |
| ModuleNotFoundError | Ruta de sys.executable, pip check | Instalar extras en el mismo entorno. |
| Error de configuración | Workspace y YAML requeridos | Recuperar archivo compatible sin sobrescribir snapshots. |
| GPU detectada pero no utilizable | Diagnóstico de backend | Utilizar CPU compatible; no forzar CUDA. |
| No hay modelo activo | Registro local y opción 4 | Instalar artefactos de confianza. |
| Datos faltantes | Estado de fuente y manifest | Recuperar fuente autorizada; no reconstruir una cohorte congelada arbitrariamente. |
| Error de visor gráfico | Backend o navegador disponible | Consultar el archivo generado; distinguir presentación de cálculo. |
| Fuente tipográfica ausente | Fuentes requeridas por PDF | Instalar la fuente legítima o resolver su ruta según el renderizador. |
| Permiso denegado | Workspace, archivo bloqueado, usuario | Corregir permisos o cerrar el consumidor; no desactivar guardas. |

No actualice dependencias ni cambie el intérprete durante una campaña en ejecución. Registre las versiones antes de intentar reanudar un entrenamiento existente.

## 9. Comprobación final

Una instalación se considera operativa para una modalidad cuando sus dependencias, configuración, entradas y artefactos están disponibles y se ha comprobado la operación pertinente. Abrir el menú no certifica entrenamiento, compatibilidad de todos los modelos históricos ni publicación de un release.
