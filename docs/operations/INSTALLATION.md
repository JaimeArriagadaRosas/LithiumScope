# Instalación

Requiere Python 3.11 o superior. Desde el checkout, crear un entorno virtual e instalar el proyecto con los extras necesarios:

```powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -e ".[ml,imagery,dev]"
.venv/Scripts/python.exe main.py
```

En Linux/macOS usar .venv/bin/python. El extra ml proporciona estimadores y optimización; imagery permite procesamiento y adquisición satelital; dev incluye herramientas de pruebas. No actualizar dependencias en mitad de una campaña. Revisar el preboot y las dependencias de cada modelo.

El paquete instalado ofrece los comandos lithiumscope y lithiumscope-inspect. Para una distribución independiente, construir wheel y sdist con python -m build (instalar build si falta) e instalar el wheel en un entorno limpio. El build incluye los defaults canónicos de configuración y la marca gráfica; no incluye modelos entrenados ni datasets brutos. Las configuraciones locales y artefactos se resuelven en LITHIUMSCOPE_HOME o, en instalación fuera del checkout, el espacio de usuario ~/.lithiumscope.

La instalación de software no instala automáticamente un release de modelos. Utilizar la opción 4 para cargar un bundle válido. La adquisición de datos es explícita cuando falta una fuente requerida.

[Configuración](CONFIGURATION.md) · [Uso](USAGE.md) · [Empaquetado](PACKAGING.md).
