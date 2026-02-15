"""
loader_service.py

Responsabilidad del módulo:
- Cargar los ficheros de entrada (CSV y JSON) a DataFrames de pandas
- Validar que los datos tienen la estructura mínima esperada
- Registrar en el log lo que ocurre (INFO / WARNING / ERROR)

Qué NO hace este módulo:
- No hace lógica de negocio
- No valida precios, ids duplicados, cascade, etc.
- No configura el logger (eso se hace una sola vez en main.py)

Este módulo solo se encarga de:
"Pasar de ficheros -> DataFrames válidos"
"""

from __future__ import annotations

import json
import pandas as pd

from miapp.utils.paths import PRODUCTOS_CSV, VENTAS_JSON, DATA_DIR
from miapp.utils.logger import get_logger


# Columnas mínimas esperadas según el enunciado de la práctica
# Estas columnas definen el "contrato" del archivo
PRODUCTOS_COLS = ["id", "nombre", "precio"]
VENTAS_COLS = ["id_producto", "unidades"]


def cargar_productos_csv() -> pd.DataFrame:
    """
    Carga el archivo productos.csv y lo devuelve como DataFrame.

    Comportamiento:
    - Si el archivo no existe:
        * Se crea un CSV vacío con la cabecera correcta
        * Se devuelve un DataFrame vacío
    - Si existe:
        * Se lee con pandas
        * Se valida que tenga las columnas esperadas
    """
    logger = get_logger()

    # Aseguramos que la carpeta data exista
    # Esto hace el programa más robusto si el usuario borra carpetas
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Caso 1: el archivo no existe
    if not PRODUCTOS_CSV.exists():
        logger.warning(
            f"No existe {PRODUCTOS_CSV}. Se crea un CSV vacío con cabecera {PRODUCTOS_COLS}."
        )

        # Creamos un DataFrame vacío con las columnas correctas
        df_vacio = pd.DataFrame(columns=PRODUCTOS_COLS)

        # Lo persistimos para que el sistema ya tenga el archivo
        df_vacio.to_csv(PRODUCTOS_CSV, index=False, encoding="utf-8")
        return df_vacio

    # Caso 2: el archivo existe, intentamos leerlo
    try:
        df = pd.read_csv(PRODUCTOS_CSV, encoding="utf-8")
    except Exception as e:
        # Error real: permisos, archivo corrupto, encoding incorrecto, etc.
        logger.error(f"Error leyendo CSV de productos: {PRODUCTOS_CSV} -> {e}")
        raise RuntimeError(
            f"No se pudo leer el CSV de productos: {PRODUCTOS_CSV}"
        ) from e

    # --- VALIDACIÓN DE COLUMNAS (VERSIÓN PRO) ---
    # Aquí comprobamos si faltan columnas obligatorias
    faltan = [c for c in PRODUCTOS_COLS if c not in df.columns]

    # --- CÓMO SERÍA LA VERSIÓN NO PRO / CLÁSICA ---
    # faltan = []
    # for c in PRODUCTOS_COLS:
    #     if c not in df.columns:
    #         faltan.append(c)

    if faltan:
        logger.error(
            f"CSV de productos inválido. Faltan columnas {faltan}. "
            f"Columnas encontradas: {list(df.columns)}"
        )
        raise ValueError(
            f"El CSV de productos no tiene el formato esperado. "
            f"Faltan columnas: {faltan}. Columnas encontradas: {list(df.columns)}"
        )

    logger.info(
        f"Productos cargados correctamente: {len(df)} filas desde {PRODUCTOS_CSV}"
    )
    return df


def cargar_ventas_json() -> pd.DataFrame:
    """
    Carga el archivo ventas.json y lo devuelve como DataFrame.

    Formato esperado del JSON:
    - Una lista de objetos (records), por ejemplo:
      [
        {"id_producto": 1, "unidades": 2},
        {"id_producto": 2, "unidades": 1}
      ]

    Este formato encaja perfectamente con pandas (records -> filas).
    """
    logger = get_logger()

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Caso 1: el archivo no existe
    if not VENTAS_JSON.exists():
        logger.warning(
            f"No existe {VENTAS_JSON}. Se crea un JSON vacío (lista [])."
        )
        VENTAS_JSON.write_text("[]", encoding="utf-8")
        return pd.DataFrame(columns=VENTAS_COLS)

    # Caso 2: existe, lo leemos como texto y luego parseamos JSON
    try:
        contenido = VENTAS_JSON.read_text(encoding="utf-8").strip()

        # Si el archivo existe pero está vacío
        if contenido == "":
            logger.warning(
                f"{VENTAS_JSON} está vacío. Se tratará como lista vacía []."
            )
            datos = []
        else:
            datos = json.loads(contenido)

    except Exception as e:
        logger.error(
            f"Error leyendo/parsing JSON de ventas: {VENTAS_JSON} -> {e}"
        )
        raise RuntimeError(
            f"No se pudo leer el JSON de ventas: {VENTAS_JSON}"
        ) from e

    # Validación estructural: el JSON debe ser una lista
    if not isinstance(datos, list):
        logger.error(
            "JSON de ventas inválido: se esperaba una lista de records."
        )
        raise ValueError(
            "El JSON de ventas debe ser una lista de objetos (records)."
        )

    # --- VALIDACIÓN DE ELEMENTOS (VERSIÓN PRO) ---
    # Comprobamos si ALGÚN elemento no es un dict
    if any(not isinstance(x, dict) for x in datos):

        # --- VERSIÓN NO PRO / CLÁSICA ---
        # for x in datos:
        #     if not isinstance(x, dict):
        #         logger.error(
        #             "JSON de ventas inválido: elemento no es un dict."
        #         )
        #         raise ValueError(
        #             "El JSON de ventas debe contener solo objetos (dict)."
        #         )

        logger.error(
            "JSON de ventas inválido: todos los elementos deben ser dict."
        )
        raise ValueError(
            "El JSON de ventas debe contener solo objetos (dict)."
        )

    # Convertimos lista de dicts (records) a DataFrame
    df = pd.DataFrame(datos)

    # Caso especial: lista vacía -> DataFrame sin columnas
    if df.empty and len(df.columns) == 0:
        df = pd.DataFrame(columns=VENTAS_COLS)

    # --- VALIDACIÓN DE COLUMNAS (VERSIÓN PRO) ---
    faltan = [c for c in VENTAS_COLS if c not in df.columns]

    # --- VERSIÓN NO PRO / CLÁSICA ---
    # faltan = []
    # for c in VENTAS_COLS:
    #     if c not in df.columns:
    #         faltan.append(c)

    if faltan:
        logger.error(
            f"JSON de ventas inválido. Faltan columnas {faltan}. "
            f"Columnas encontradas: {list(df.columns)}"
        )
        raise ValueError(
            f"El JSON de ventas no tiene el formato esperado. "
            f"Faltan columnas: {faltan}. Columnas encontradas: {list(df.columns)}"
        )

    logger.info(
        f"Ventas cargadas correctamente: {len(df)} filas desde {VENTAS_JSON}"
    )
    return df


def cargar_todo() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Carga productos y ventas en una sola llamada.

    Esta función existe solo para simplificar el main.py:
    una llamada y ya tienes los dos DataFrames listos.
    """
    productos_df = cargar_productos_csv()
    ventas_df = cargar_ventas_json()
    return productos_df, ventas_df
