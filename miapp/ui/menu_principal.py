"""
menu_principal.py

Menú principal del programa (consola).

Responsabilidad:
- Ofrecer opciones de:
  * Gestión de productos (CRUD)
  * Gestión de ventas (altas)
  * Modo práctica / análisis (pandas: filtros, merge, cálculos, export)
- Delegar SIEMPRE en services (no meter lógica de negocio aquí)

Notas:
- El menú sí usa input(), print(), etc.
- El menú decide cuándo pedir confirmaciones (cascade).
"""

from __future__ import annotations

import pandas as pd

from miapp.ui.input_utils import (
    pedir_opcion, pedir_int, pedir_float, pedir_si_no, pedir_texto
)

from miapp.models.producto import Producto
from miapp.models.venta import Venta

from miapp.services import productos_service as ps
from miapp.services import ventas_service as vs
from miapp.services.analytics_service import generar_resumen_texto

from miapp.ui.menu_consultas import ejecutar_menu_practica


def _imprimir_resumen(productos_df: pd.DataFrame, ventas_df: pd.DataFrame) -> None:
    """
    Pequeño resumen para el usuario usando f-strings.
    """
    resumen = generar_resumen_texto(productos_df, ventas_df)
    print("\n--- RESUMEN ---")
    print(f"Productos: {resumen['num_productos']}")
    print(f"Ventas (eventos): {resumen['num_ventas']}")
    print(f"Ingresos totales: {resumen['ingresos_totales']:.2f} €")


def ejecutar_menu_principal(productos_df: pd.DataFrame, ventas_df: pd.DataFrame) -> None:
    """
    Bucle principal del programa.
    """
    while True:
        print("\n==============================")
        print("      MENÚ PRINCIPAL")
        print("==============================")
        print("1) Gestión de Productos (CRUD)")
        print("2) Gestión de Ventas (Solo altas)")
        print("3) Modo práctica / análisis (merge, filtros, export, gráficos)")
        print("4) Ver resumen rápido")
        print("0) Salir")

        op = pedir_opcion("Elige opción: ", {"1", "2", "3", "4", "0"})

        if op == "0":
            print("Saliendo...")
            return

        # ---------------------------------------
        # 1) Productos
        # ---------------------------------------
        if op == "1":
            while True:
                print("\n--- GESTIÓN PRODUCTOS ---")
                print("1) Alta producto")
                print("2) Modificar producto")
                print("3) Eliminar producto")
                print("0) Volver")

                op2 = pedir_opcion("Elige opción: ", {"1", "2", "3", "0"})
                if op2 == "0":
                    break

                # Alta
                if op2 == "1":
                    try:
                        pid = pedir_int("ID producto (>0): ", minimo=1)
                        nombre = pedir_texto("Nombre: ")
                        precio = pedir_float("Precio (>0): ", minimo=0.01)

                        # El modelo valida en setters
                        p = Producto(pid, nombre, precio)

                        # El service valida duplicados, añade y persiste
                        ps.alta_producto(productos_df, p)

                        print(f"✅ Producto dado de alta: {p}")

                    except Exception as e:
                        print(f"❌ Error: {e}")

                # Modificar
                elif op2 == "2":
                    try:
                        pid = pedir_int("ID producto a modificar: ", minimo=1)
                        cambiar_nombre = pedir_si_no("¿Cambiar nombre? (s/n): ")
                        cambiar_precio = pedir_si_no("¿Cambiar precio? (s/n): ")

                        nuevo_nombre = pedir_texto("Nuevo nombre: ") if cambiar_nombre else None
                        nuevo_precio = pedir_float("Nuevo precio (>0): ", minimo=0.01) if cambiar_precio else None

                        ps.modificar_producto(productos_df, pid, nombre=nuevo_nombre, precio=nuevo_precio)
                        print(f"✅ Producto {pid} modificado.")

                    except Exception as e:
                        print(f"❌ Error: {e}")

                # Eliminar (con security control cascade)
                elif op2 == "3":
                    try:
                        pid = pedir_int("ID producto a eliminar: ", minimo=1)

                        if not ps.existe_producto(productos_df, pid):
                            print("❌ No existe ese producto.")
                            continue

                        hay_ventas = ps.tiene_ventas_asociadas(ventas_df, pid)

                        if hay_ventas:
                            print("⚠️ Hay ventas asociadas a este producto.")
                            print("Si continúas, se eliminarán también las ventas asociadas (CASCADE).")
                            if pedir_si_no("¿Continuar? (s/n): "):
                                ps.borrar_producto_con_cascade(productos_df, ventas_df, pid)
                                print(f"✅ Producto {pid} y sus ventas asociadas eliminados.")
                            else:
                                print("Operación cancelada.")
                        else:
                            ps.borrar_producto_sin_cascade(productos_df, pid)
                            print(f"✅ Producto {pid} eliminado (sin cascade).")

                    except Exception as e:
                        print(f"❌ Error: {e}")

        # ---------------------------------------
        # 2) Ventas (solo altas)
        # ---------------------------------------
        elif op == "2":
            while True:
                print("\n--- GESTIÓN VENTAS ---")
                print("1) Alta venta")
                print("0) Volver")

                op2 = pedir_opcion("Elige opción: ", {"1", "0"})
                if op2 == "0":
                    break

                if op2 == "1":
                    try:
                        pid = pedir_int("ID producto (debe existir): ", minimo=1)
                        unidades = pedir_int("Unidades (>=0 o >0 según tu regla): ", minimo=0)

                        v = Venta(pid, unidades)

                        # ventas_service valida que el producto exista y persiste JSON
                        vs.alta_venta(ventas_df, productos_df, v)

                        print(f"✅ Venta dada de alta: {v}")

                    except Exception as e:
                        print(f"❌ Error: {e}")

        # ---------------------------------------
        # 3) Modo práctica / análisis
        # ---------------------------------------
        elif op == "3":
            try:
                ejecutar_menu_practica(productos_df, ventas_df)
            except Exception as e:
                print(f"❌ Error en modo práctica: {e}")

        # ---------------------------------------
        # 4) Resumen
        # ---------------------------------------
        elif op == "4":
            _imprimir_resumen(productos_df, ventas_df)
