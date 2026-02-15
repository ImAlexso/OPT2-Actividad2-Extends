"""
productos_service.py

SERVICE DE PRODUCTOS

Este módulo se encarga de gestionar el catálogo de productos:
- Altas (Create)
- Modificaciones (Update)
- Borrados (Delete)
- Comprobaciones auxiliares (existencia, ventas asociadas)
- Persistencia en CSV (y JSON si hay cascade)

IDEA CLAVE:
-----------
Aquí trabajamos SIEMPRE con DataFrames de pandas en memoria.
El DataFrame es la FUENTE DE VERDAD.

El archivo CSV/JSON:
- NO se edita parcialmente
- Se SOBREESCRIBE con el estado final del DataFrame

MENÚ vs SERVICE:
----------------
- El menú pregunta cosas al usuario (input)
- El service aplica reglas y muta datos
"""

from __future__ import annotations

import pandas as pd

from miapp.models.producto import Producto
from miapp.utils.logger import get_logger
from miapp.utils.paths import PRODUCTOS_CSV, VENTAS_JSON


# Contrato del DataFrame de productos y ventas
PRODUCTOS_COLS = ["id", "nombre", "precio"]
VENTAS_COLS = ["id_producto", "unidades"]


# =========================================================
# FUNCIONES AUXILIARES (solo consultan, no modifican)
# =========================================================

def existe_producto(productos_df: pd.DataFrame, id_producto: int) -> bool:
    """
    Comprueba si existe un producto con ese id en el DataFrame.

    Importante:
    productos_df["id"].values devuelve todos los IDs como una lista/array.
    """
    return id_producto in productos_df["id"].values


def tiene_ventas_asociadas(ventas_df: pd.DataFrame, id_producto: int) -> bool:
    """
    Comprueba si hay al menos una venta asociada a ese producto.

    Concepto CLAVE:
    ---------------
    (ventas_df["id_producto"] == id_producto) genera una MÁSCARA BOOLEANA,
    es decir, una lista de True / False, una por fila.

    Ejemplo mental:
    ---------------
    id_producto = 2

    ventas_df["id_producto"] == 2  ->  [False, True, False]

    .any() devuelve True si hay AL MENOS un True.
    """
    if ventas_df.empty:
        return False

    return (ventas_df["id_producto"] == id_producto).any()


# =========================================================
# CRUD DE PRODUCTOS
# =========================================================

def alta_producto(productos_df: pd.DataFrame, producto: Producto) -> None:
    """
    Da de alta un producto.

    FLUJO:
    ------
    1. Comprobamos que el ID no exista
    2. Convertimos el objeto Producto a dict
    3. Añadimos una nueva fila al DataFrame (MUTACIÓN REAL)
    4. Guardamos el CSV

    IMPORTANTE:
    -----------
    El Producto YA viene validado por sus setters.
    Aquí NO se valida nombre, precio, etc.
    """
    logger = get_logger()

    if existe_producto(productos_df, producto.id_producto):
        logger.error(f"Alta rechazada. El id {producto.id_producto} ya existe.")
        raise ValueError(f"El id_producto {producto.id_producto} ya existe.")

    fila = producto.convertir_a_dict()

    # =======================
    # MUTACIÓN REAL DEL DF
    # =======================
    # productos_df.loc[...] permite acceder/escribir en el DataFrame.
    #
    # len(productos_df) es el número de filas actuales.
    # Escribir en esa posición equivale a "añadir una fila nueva al final".
    #
    # Esto NO crea un DataFrame nuevo.
    # Modifica el MISMO objeto en memoria.
    productos_df.loc[len(productos_df)] = fila

    logger.info(f"Producto dado de alta correctamente: {producto}")

    _guardar_productos(productos_df)


def modificar_producto(
    productos_df: pd.DataFrame,
    id_producto: int,
    nombre: str | None = None,
    precio: float | None = None
) -> None:
    """
    Modifica un producto existente.

    IDEA CLAVE:
    -----------
    Para modificar filas concretas en pandas se usan MÁSCARAS BOOLEANAS.

    Una máscara es una lista de True/False que indica qué filas cumplen
    una condición.
    """
    logger = get_logger()

    if not existe_producto(productos_df, id_producto):
        logger.error(f"Modificación rechazada. El id {id_producto} no existe.")
        raise ValueError(f"El id_producto {id_producto} no existe.")

    # =======================
    # MÁSCARA BOOLEANA
    # =======================
    # Esto genera algo como:
    # [False, True, False, False]
    mask = (productos_df["id"] == id_producto)

    # =======================
    # MUTACIÓN REAL
    # =======================
    # loc[mask, columna] modifica SOLO las filas donde mask es True
    if nombre is not None:
        productos_df.loc[mask, "nombre"] = nombre

    if precio is not None:
        productos_df.loc[mask, "precio"] = precio

    logger.info(
        f"Producto modificado: id={id_producto}, nombre={nombre}, precio={precio}"
    )

    _guardar_productos(productos_df)


def borrar_producto_sin_cascade(productos_df: pd.DataFrame, id_producto: int) -> None:
    """
    Borra un producto SIN borrar ventas.

    Concepto CLAVE:
    ---------------
    Para borrar filas:
    1. Obtenemos los ÍNDICES de las filas a borrar
    2. Usamos drop(..., inplace=True)

    inplace=True significa:
    - MODIFICAR el DataFrame existente
    - NO crear una copia
    """
    logger = get_logger()

    if not existe_producto(productos_df, id_producto):
        logger.error(f"Borrado rechazado. El id {id_producto} no existe.")
        raise ValueError(f"El id_producto {id_producto} no existe.")

    # Obtenemos los índices de las filas donde el id coincide
    idx = productos_df.index[productos_df["id"] == id_producto]

    # =======================
    # MUTACIÓN REAL
    # =======================
    productos_df.drop(index=idx, inplace=True)

    logger.info(f"Producto borrado SIN cascade: id={id_producto}")

    _guardar_productos(productos_df)


def borrar_producto_con_cascade(
    productos_df: pd.DataFrame,
    ventas_df: pd.DataFrame,
    id_producto: int
) -> None:
    """
    Borra un producto y TODAS sus ventas asociadas (CASCADE).

    FLUJO:
    ------
    1. Borrar producto del DataFrame de productos
    2. Borrar filas asociadas del DataFrame de ventas
    3. Guardar CSV y JSON

    IMPORTANTE:
    -----------
    El menú es quien decide si se llama a esta función.
    Aquí NO se pregunta al usuario.
    """
    logger = get_logger()

    if not existe_producto(productos_df, id_producto):
        logger.error(f"Cascade rechazado. El id {id_producto} no existe.")
        raise ValueError(f"El id_producto {id_producto} no existe.")

    # Borrado del producto
    idx_prod = productos_df.index[productos_df["id"] == id_producto]
    productos_df.drop(index=idx_prod, inplace=True)

    # Borrado de ventas asociadas
    if not ventas_df.empty:
        idx_ventas = ventas_df.index[ventas_df["id_producto"] == id_producto]
        ventas_df.drop(index=idx_ventas, inplace=True)

    logger.info(
        f"Borrado con cascade OK: producto {id_producto} y ventas asociadas eliminadas."
    )

    _guardar_productos(productos_df)
    _guardar_ventas(ventas_df)


# =========================================================
# PERSISTENCIA
# =========================================================

def _guardar_productos(productos_df: pd.DataFrame) -> None:
    """
    Guarda el DataFrame de productos en CSV.

    Concepto CLAVE:
    ---------------
    El CSV se SOBREESCRIBE completamente con el estado actual del DataFrame.
    """
    logger = get_logger()

    try:
        productos_df.to_csv(PRODUCTOS_CSV, index=False, encoding="utf-8")
    except Exception as e:
        logger.error(f"Error guardando productos.csv: {e}")
        raise RuntimeError("Error guardando productos.csv") from e


def _guardar_ventas(ventas_df: pd.DataFrame) -> None:
    """
    Guarda el DataFrame de ventas en JSON.

    orient="records":
    -----------------
    Cada fila se convierte en un diccionario.
    El DataFrame completo se convierte en una lista de diccionarios.

    Ejemplo:
    [
      {"id_producto": 1, "unidades": 2},
      {"id_producto": 2, "unidades": 1}
    ]

    IMPORTANTE:
    -----------
    No se edita el JSON antiguo.
    Se escribe uno nuevo con el estado FINAL del DataFrame.
    """
    logger = get_logger()

    try:
        ventas_df.to_json(
            VENTAS_JSON,
            orient="records",
            force_ascii=False,
            indent=4
        )
    except Exception as e:
        logger.error(f"Error guardando ventas.json: {e}")
        raise RuntimeError("Error guardando ventas.json") from e
