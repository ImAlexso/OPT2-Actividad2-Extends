from __future__ import annotations
import pandas as pd
from miapp.models.venta import Venta
from miapp.utils.logger import get_logger
from miapp.utils.paths import VENTAS_JSON
from miapp.services.productos_service import existe_producto

VENTAS_COLS = ["id_producto", "unidades"]

def alta_venta(ventas_df: pd.DataFrame, productos_df: pd.DataFrame, venta: Venta) -> None:
    logger = get_logger()
    if not existe_producto(productos_df, venta.id_producto):
        logger.error(f"No se puede dar de alta la venta: el producto con id {venta.id_producto} no existe.")
        raise ValueError(f"El producto con id {venta.id_producto} no existe.")
    fila = venta.convertir_a_dict()
    ventas_df.loc[len(ventas_df)] = fila
    logger.info(f"Venta dada de alta: {venta}")
    _guardar_ventas_json(ventas_df)

def _guardar_ventas_json(ventas_df: pd.DataFrame) -> None:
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