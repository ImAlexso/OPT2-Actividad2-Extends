"""
menu_practica.py

Submenú "Modo práctica / análisis".

Responsabilidad:
- Preguntar al usuario qué quiere analizar: productos / ventas / merge (ventas+productos)
- Pedir filtros, orden, límite
- Llamar a analytics_service para obtener un DataFrame resultado
- Imprimir una previsualización en consola
- Preguntar si quiere exportar, y usar export_service

IMPORTANTE:
- Este menú NO modifica datos oficiales.
- Este menú NO hace CRUD.
- Solo analiza (pandas).
"""

from __future__ import annotations

import pandas as pd

from miapp.ui.input_utils import (
    pedir_opcion, pedir_int, pedir_float, pedir_si_no, pedir_texto
)

from miapp.services import analytics_service as an
from miapp.services.export_service import exportar_df


def _imprimir_df(df: pd.DataFrame, titulo: str, max_filas: int = 10) -> None:
    """
    Imprime un DataFrame de forma amigable para consola.
    """
    print("\n" + "=" * 60)
    print(titulo)
    print("=" * 60)

    if df.empty:
        print("Resultado vacío.")
        return

    # head(max_filas) para no spamear consola
    print(df.head(max_filas).to_string(index=False))
    if len(df) > max_filas:
        print(f"... ({len(df)} filas en total; mostrando {max_filas})")


def _aplicar_orden_y_limite(df: pd.DataFrame) -> pd.DataFrame:
    """
    Pide al usuario orden y límite y devuelve df transformado (resultado).
    """
    if df.empty:
        return df

    # Ordenación opcional
    if pedir_si_no("¿Quieres ordenar el resultado? (s/n): "):
        print(f"Columnas disponibles: {list(df.columns)}")
        col = pedir_texto("Columna para ordenar: ")
        asc = pedir_si_no("¿Orden ascendente? (s/n): ")
        df = an.ordenar_df(df, col, asc=asc)

    # Límite opcional
    if pedir_si_no("¿Quieres limitar número de filas? (s/n): "):
        n = pedir_int("¿Cuántas filas (n)? ", minimo=1)
        df = an.limitar_df(df, n)

    return df


def _exportar_si_quiere(df: pd.DataFrame) -> None:
    """
    Pregunta si exportar y delega en export_service.
    """
    if df.empty:
        print("No se exporta porque el resultado está vacío.")
        return

    if not pedir_si_no("¿Quieres exportar este resultado? (s/n): "):
        return

    nombre = pedir_texto("Nombre de archivo (sin extensión): ")
    formato = pedir_opcion("Formato (csv/json): ", {"csv", "json"})

    ruta = exportar_df(df, nombre, formato)
    print(f"✅ Exportado en: {ruta}")


def ejecutar_menu_practica(productos_df: pd.DataFrame, ventas_df: pd.DataFrame) -> None:
    """
    Punto de entrada del submenú.
    """
    while True:
        print("\n--- MODO PRÁCTICA / ANÁLISIS ---")
        print("1) Analizar Productos")
        print("2) Analizar Ventas")
        print("3) Analizar Merge (Ventas + Productos)")
        print("4) Gráficos (Top vendidos / distribuciones)")
        print("0) Volver")

        op = pedir_opcion("Elige opción: ", {"1", "2", "3", "4", "0"})

        if op == "0":
            return

        # ---------------------------------------------------
        # 1) Productos
        # ---------------------------------------------------
        if op == "1":
            # Filtros simples típicos
            print("\nFiltros (deja en blanco si no aplica):")
            usar_id = pedir_si_no("¿Filtrar por ID exacto? (s/n): ")
            id_prod = pedir_int("ID producto: ", minimo=1) if usar_id else None

            usar_rango = pedir_si_no("¿Filtrar por rango de precio? (s/n): ")
            pmin = pedir_float("Precio mínimo: ", minimo=0.0) if usar_rango else None
            pmax = pedir_float("Precio máximo: ", minimo=0.0) if usar_rango else None

            usar_nombre = pedir_si_no("¿Filtrar por nombre contiene? (s/n): ")
            nom = pedir_texto("Texto a buscar en nombre: ") if usar_nombre else None

            df = an.filtrar_productos(productos_df, id_producto=id_prod, precio_min=pmin, precio_max=pmax, nombre_contiene=nom)
            df = _aplicar_orden_y_limite(df)

            _imprimir_df(df, "Resultado Productos")
            _exportar_si_quiere(df)

        # ---------------------------------------------------
        # 2) Ventas
        # ---------------------------------------------------
        elif op == "2":
            print("\nFiltros (deja en blanco si no aplica):")
            usar_id = pedir_si_no("¿Filtrar por id_producto exacto? (s/n): ")
            id_prod = pedir_int("ID producto: ", minimo=1) if usar_id else None

            usar_unid = pedir_si_no("¿Filtrar por rango de unidades? (s/n): ")
            umin = pedir_int("Unidades mínimo: ", minimo=0) if usar_unid else None
            umax = pedir_int("Unidades máximo: ", minimo=0) if usar_unid else None

            df = an.filtrar_ventas(ventas_df, id_producto=id_prod, unidades_min=umin, unidades_max=umax)
            df = _aplicar_orden_y_limite(df)

            _imprimir_df(df, "Resultado Ventas")
            _exportar_si_quiere(df)

        # ---------------------------------------------------
        # 3) Merge + cálculos (lo más importante de la práctica)
        # ---------------------------------------------------
        elif op == "3":
            # DF análisis completo = merge INNER + total_linea
            df = an.generar_df_analisis_completo(productos_df, ventas_df)
            _imprimir_df(df, "DF Análisis (Merge INNER + total_linea)", max_filas=12)

            # Resumen por producto
            resumen = an.resumen_ingresos_por_producto(df)
            resumen = _aplicar_orden_y_limite(resumen)
            _imprimir_df(resumen, "Resumen por producto (unidades_totales / ingresos_totales)", max_filas=12)
            _exportar_si_quiere(resumen)

            # Top N por unidades e ingresos
            if not resumen.empty:
                n = pedir_int("Top N para ranking (ej 5): ", minimo=1)
                top_u = an.top_n_productos_mas_vendidos(resumen, n=n)
                top_i = an.top_n_productos_por_ingresos(resumen, n=n)

                _imprimir_df(top_u, f"Top {n} productos más vendidos (unidades)")
                _imprimir_df(top_i, f"Top {n} productos por ingresos")

        # ---------------------------------------------------
        # 4) Gráficos
        # ---------------------------------------------------
        elif op == "4":
            # Para gráficos necesitamos resumen y/o dfs
            df = an.generar_df_analisis_completo(productos_df, ventas_df)
            resumen = an.resumen_ingresos_por_producto(df)

            n = pedir_int("Top N para gráfico de vendidos (ej 10): ", minimo=1)
            ruta1 = an.grafico_productos_mas_vendidos(resumen, n=n)
            ruta2 = an.grafico_distribucion_precios(productos_df, bins=10)
            ruta3 = an.grafico_distribucion_unidades_ventas(ventas_df, bins=10)

            print("\n✅ Gráficos generados:")
            print(f"- Top vendidos: {ruta1}")
            print(f"- Distribución precios: {ruta2}")
            print(f"- Distribución unidades ventas: {ruta3}")
