import pathlib as path
# Usamos pathlib en lugar de rutas con strings porque:
# - Es multiplataforma (Windows / Linux / Mac)
# - Evita errores con barras / y \
# - Hace el código más legible y profesional

# BASE_DIR representa la raíz del proyecto.
# Partimos del archivo actual (__file__), que es:
#   src/miapp/utils/paths.py
# y subimos carpetas hasta llegar a la raíz del proyecto,
# donde están: data/, resultados/, src/ y main.py.
#
# Esto permite que todas las rutas del proyecto
# se construyan siempre desde un único punto central.
BASE_DIR = path.Path(__file__).resolve().parent.parent.parent

# Carpeta donde están los ficheros de entrada (inputs del sistema).
# Aquí se encuentran los datos "fuente de verdad" del proyecto.
DATA_DIR = BASE_DIR / "data"

# Carpeta donde se guardan todos los ficheros generados por la aplicación:
# exportaciones, resultados de consultas, logs, etc.
RESULTADOS_DIR = BASE_DIR / "resultados"

# Ruta completa al archivo CSV de productos.
# Se define aquí para no usar rutas escritas a mano
# en el resto del proyecto.
PRODUCTOS_CSV = DATA_DIR / "productos.csv"

# Ruta completa al archivo JSON de ventas.
# El formato JSON se usa porque representa una lista de registros
# (ventas individuales), tal y como pide el enunciado.
VENTAS_JSON = DATA_DIR / "ventas.json"
