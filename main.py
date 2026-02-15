"""
main.py

Punto de entrada del programa.

Responsabilidad:
- Cargar los datos iniciales (CSV productos y JSON ventas) a DataFrames
- Configurar logger (si tu logger requiere init en main)
- Lanzar menú principal
- Mantener los DataFrames en memoria y pasarlos a los menús/services

IMPORTANTE:
- main.py NO contiene lógica de negocio.
- main.py no hace pandas "de análisis"; eso es analytics_service.
"""

from __future__ import annotations

import pandas as pd

from miapp.ui.menu_principal import ejecutar_menu_principal
from miapp.utils.logger import get_logger

# Ajusta estos imports al nombre real de tu loader
# (yo asumo que tienes funciones similares)
from miapp.services.loader_service import cargar_productos_csv, cargar_ventas_json


def main() -> None:
    logger = get_logger()
    logger.info("Arrancando aplicación...")

    try:
        productos_df: pd.DataFrame = cargar_productos_csv()
        ventas_df: pd.DataFrame = cargar_ventas_json()

        logger.info(f"Datos cargados. productos={len(productos_df)} ventas={len(ventas_df)}")

        # Lanzamos el menú, pasando los DF en memoria
        ejecutar_menu_principal(productos_df, ventas_df)

    except Exception as e:
        logger.error(f"Fallo fatal en main: {e}")
        print(f"❌ Error fatal: {e}")


if __name__ == "__main__":
    main()
