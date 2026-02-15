"""
export_service.py

Responsabilidad:
- Exportar DataFrames "resultado" a la carpeta resultados/
- Validar nombres de archivo (sin espacios raros, sin extensión, etc.)
- Añadir extensión automáticamente según formato

Reglas:
- Este servicio NO muta productos_df ni ventas_df.
- Este servicio NO decide qué exportar: eso lo decide el menú.
- Aquí solo: "me das un df y un nombre, yo lo guardo bien".

¿Por qué existe?
- Para no repetir to_csv / to_json en 10 sitios distintos.
- Centraliza formato y validación de nombres.
"""

from __future__ import annotations

import re
import pandas as pd

from miapp.utils.paths import RESULTADOS_DIR
from miapp.utils.logger import get_logger


# Extensiones soportadas
FORMATOS = {"csv", "json"}


def _asegurar_resultados_dir() -> None:
    """
    Asegura que exista la carpeta resultados/.
    """
    RESULTADOS_DIR.mkdir(parents=True, exist_ok=True)


def validar_nombre_archivo(nombre: str) -> str:
    """
    Valida y normaliza el nombre de archivo (sin extensión).

    Queremos permitir nombres simples tipo:
    - "top_ventas"
    - "resumen_productos_enero"
    - "ventas_filtradas"

    Queremos evitar:
    - espacios en medio
    - caracteres raros: / \\ : * ? " < > |
    - nombre vacío

    Regla que aplicamos:
    - Solo letras, números, guion y guion bajo.
    - Si el usuario mete extensión, se la quitamos (porque la pondremos nosotros).
    """
    if not isinstance(nombre, str):
        raise TypeError("El nombre del archivo debe ser un string.")

    nombre = nombre.strip()
    if nombre == "":
        raise ValueError("El nombre del archivo no puede estar vacío.")

    # Si el usuario mete "algo.csv" o "algo.json", quitamos la extensión
    nombre = re.sub(r"\.(csv|json)$", "", nombre, flags=re.IGNORECASE)

    # Validación estricta
    # ^[A-Za-z0-9_-]+$  => solo letras/números/guion/guion_bajo
    if not re.match(r"^[A-Za-z0-9_-]+$", nombre):
        raise ValueError("Nombre inválido. Usa solo letras, números, '-' o '_' (sin espacios).")

    return nombre


def exportar_df(df: pd.DataFrame, nombre_base: str, formato: str) -> str:
    """
    Exporta un DataFrame a resultados/<nombre_base>.<formato>.

    formato: "csv" o "json"

    Devuelve:
    - La ruta final (string), para poder imprimir: "Guardado en: ..."

    Importante:
    - CSV: se sobrescribe completo.
    - JSON: se sobrescribe completo.
    - Esta es la forma segura de persistir "resultados".
    """
    logger = get_logger()

    if formato not in FORMATOS:
        raise ValueError(f"Formato no soportado: {formato}. Usa: {sorted(FORMATOS)}")

    _asegurar_resultados_dir()

    nombre_base = validar_nombre_archivo(nombre_base)
    ruta = RESULTADOS_DIR / f"{nombre_base}.{formato}"

    try:
        if formato == "csv":
            df.to_csv(ruta, index=False, encoding="utf-8")
        elif formato == "json":
            # records: lista de dicts, perfecto para pandas y para leer luego
            df.to_json(ruta, orient="records", force_ascii=False, indent=4)

        logger.info(f"Export OK: {ruta}")
        return str(ruta)

    except Exception as e:
        logger.error(f"Error exportando resultado a {ruta}: {e}")
        raise RuntimeError(f"Error exportando archivo: {ruta}") from e
