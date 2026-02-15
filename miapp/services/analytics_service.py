"""
analytics_service.py

SERVICE DE ANÁLISIS (PANDAS PURO + GRÁFICOS)

Responsabilidad de este módulo:
- Trabajar con DataFrames ya cargados en memoria (productos_df y ventas_df)
- Generar DataFrames "resultado" para:
  * merges (INNER)
  * cálculos (totales, rankings, resúmenes)
  * filtros / ordenaciones / límites
- Generar gráficos (guardados en resultados/)

Regla de oro:
-------------
Este módulo NO hace CRUD (no añade/borrra/modifica productos o ventas "oficiales").
Este módulo NO pide input() al usuario.
Este módulo NO persiste productos.csv ni ventas.json (eso es de products/ventas_service).

Aquí solo:
- derivamos resultados
- devolvemos DataFrames resultado
- opcionalmente exportamos (mejor en export_service)
- guardamos gráficos (esto sí puede considerarse "resultado")
"""

from __future__ import annotations

from typing import Optional

import pandas as pd
import matplotlib.pyplot as plt

from miapp.utils.logger import get_logger
from miapp.utils.paths import RESULTADOS_DIR


# =========================================================
# 0) HELPERS DE CALIDAD / CONTRATO DE ESQUEMA
# =========================================================

def _asegurar_resultados_dir() -> None:
    """
    Asegura que existe la carpeta resultados/.

    ¿Por qué aquí?
    - Los gráficos se guardan en disco.
    - Si la carpeta no existe, matplotlib fallará al guardar.
    """
    RESULTADOS_DIR.mkdir(parents=True, exist_ok=True)


def _validar_columnas(df: pd.DataFrame, columnas_requeridas: list[str], nombre_df: str) -> None:
    """
    Validación sencilla del "esquema" del DataFrame.

    Esto NO es validación de negocio (eso es de models/services CRUD).
    Esto es "seguridad técnica" del análisis:
    - Si faltan columnas, el análisis no puede ejecutarse.

    Ejemplo:
    - Si ventas_df no tiene "unidades", no podemos calcular totales.
    """
    faltan = [c for c in columnas_requeridas if c not in df.columns]
    if faltan:
        raise ValueError(f"El DataFrame {nombre_df} no tiene columnas requeridas: {faltan}")


# =========================================================
# 1) MERGE: base para cualquier análisis de ventas + producto
# =========================================================

def merge_ventas_con_productos(productos_df: pd.DataFrame, ventas_df: pd.DataFrame) -> pd.DataFrame:
    """
    Devuelve un DataFrame "enriquecido" (INNER JOIN):

    - Toma ventas_df (id_producto, unidades)
    - Lo une con productos_df (id, nombre, precio)

    INNER significa:
    - Solo aparecen ventas cuyo id_producto existe en productos_df
    - Si hay ventas "huérfanas", se descartan en el análisis (consistencia)

    Importante:
    - Esta función NO muta los DF originales.
    - Devuelve un DF nuevo (resultado) para análisis.
    """
    _validar_columnas(productos_df, ["id", "nombre", "precio"], "productos_df")
    _validar_columnas(ventas_df, ["id_producto", "unidades"], "ventas_df")

    # Copias ligeras (defensivas) para evitar efectos raros si alguien muta fuera
    # Ojo: no siempre es necesario copiar, pero para estudiar está bien entenderlo:
    # - productos_df y ventas_df son los "datos base"
    # - df_merge es un "resultado"
    prod = productos_df.copy()
    vent = ventas_df.copy()

    # pd.merge es equivalente a JOIN en SQL.
    # - left_on: columna del df izquierdo
    # - right_on: columna del df derecho
    # - how="inner": intersección (solo coincidencias)
    df_merge = pd.merge(
        vent,
        prod,
        how="inner",
        left_on="id_producto",
        right_on="id"
    )

    # Normalmente, tras el merge queda redundante la columna "id" (del producto),
    # porque ya tenemos "id_producto". Para evitar confusión:
    # - o la borras
    # - o la renombras
    #
    # Aquí la borramos y dejamos como id principal "id_producto".
    df_merge.drop(columns=["id"], inplace=True)

    return df_merge


# =========================================================
# 2) CÁLCULOS: total por línea y resúmenes típicos
# =========================================================

def calcular_total_por_linea(df_merge: pd.DataFrame) -> pd.DataFrame:
    """
    Añade una columna calculada:
      total_linea = unidades * precio

    ¿Por qué es útil?
    - Cada fila de df_merge es una "venta" (evento).
    - El total de esa venta es unidades * precio.

    Esta función devuelve un DF nuevo (resultado),
    porque suele ser más cómodo encadenar funciones sin mutar el original.
    """
    _validar_columnas(df_merge, ["unidades", "precio"], "df_merge")

    df = df_merge.copy()
    df["total_linea"] = df["unidades"] * df["precio"]
    return df


def resumen_ingresos_por_producto(df_merge_con_total: pd.DataFrame) -> pd.DataFrame:
    """
    Genera un resumen por producto:

    Devuelve un DataFrame con:
    - id_producto
    - nombre
    - unidades_totales (sum de unidades)
    - ingresos_totales (sum de total_linea)

    Conceptos pandas clave:
    - groupby: agrupar por una o varias columnas (como "GROUP BY" SQL)
    - agg: agregaciones (sum, mean, count, etc.)
    """
    _validar_columnas(df_merge_con_total, ["id_producto", "nombre", "unidades", "total_linea"], "df_merge_con_total")

    # Agrupamos por id_producto y nombre (nombre para que el resultado sea más legible)
    resumen = (
        df_merge_con_total
        .groupby(["id_producto", "nombre"], as_index=False)
        .agg(
            unidades_totales=("unidades", "sum"),
            ingresos_totales=("total_linea", "sum"),
            numero_ventas=("unidades", "count")  # cuántas filas/eventos hay
        )
    )

    return resumen


def top_n_productos_mas_vendidos(resumen_df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """
    Devuelve los top N productos más vendidos por unidades_totales.

    Nota:
    - Esto NO muta resumen_df.
    - Devuelve un DF nuevo ya ordenado y recortado.
    """
    _validar_columnas(resumen_df, ["unidades_totales"], "resumen_df")
    if n <= 0:
        raise ValueError("n debe ser > 0")

    return resumen_df.sort_values(by="unidades_totales", ascending=False).head(n)


def top_n_productos_por_ingresos(resumen_df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """
    Devuelve los top N productos por ingresos_totales.
    """
    _validar_columnas(resumen_df, ["ingresos_totales"], "resumen_df")
    if n <= 0:
        raise ValueError("n debe ser > 0")

    return resumen_df.sort_values(by="ingresos_totales", ascending=False).head(n)


def total_ingresos(df_merge_con_total: pd.DataFrame) -> float:
    """
    Devuelve el ingreso total sumando total_linea.
    """
    _validar_columnas(df_merge_con_total, ["total_linea"], "df_merge_con_total")
    return float(df_merge_con_total["total_linea"].sum())


# =========================================================
# 3) FILTROS: pensados para tu "modo práctica"
# =========================================================

def filtrar_productos(
    productos_df: pd.DataFrame,
    id_producto: Optional[int] = None,
    precio_min: Optional[float] = None,
    precio_max: Optional[float] = None,
    nombre_contiene: Optional[str] = None
) -> pd.DataFrame:
    """
    Filtra productos por criterios típicos.

    - id_producto: exacto
    - precio_min / precio_max: rango
    - nombre_contiene: substring (case-insensitive)

    Devuelve un DataFrame resultado.
    No muta productos_df.
    """
    _validar_columnas(productos_df, ["id", "nombre", "precio"], "productos_df")

    df = productos_df.copy()

    if id_producto is not None:
        df = df[df["id"] == id_producto]

    if precio_min is not None:
        df = df[df["precio"] >= precio_min]

    if precio_max is not None:
        df = df[df["precio"] <= precio_max]

    if nombre_contiene is not None:
        texto = nombre_contiene.strip()
        if texto != "":
            # case=False => no distingue mayúsc/minúsc
            df = df[df["nombre"].str.contains(texto, case=False, na=False)]

    return df


def filtrar_ventas(
    ventas_df: pd.DataFrame,
    id_producto: Optional[int] = None,
    unidades_min: Optional[int] = None,
    unidades_max: Optional[int] = None
) -> pd.DataFrame:
    """
    Filtra ventas por criterios típicos.

    Nota:
    - Si quieres filtros más complejos (por ingresos, por nombre producto),
      eso se hace sobre df_merge.
    """
    _validar_columnas(ventas_df, ["id_producto", "unidades"], "ventas_df")

    df = ventas_df.copy()

    if id_producto is not None:
        df = df[df["id_producto"] == id_producto]

    if unidades_min is not None:
        df = df[df["unidades"] >= unidades_min]

    if unidades_max is not None:
        df = df[df["unidades"] <= unidades_max]

    return df


def ordenar_df(df: pd.DataFrame, columna: str, asc: bool = True) -> pd.DataFrame:
    """
    Devuelve df ordenado por una columna.

    ¿Por qué no muta?
    - Porque el orden es un "resultado" para mostrar/exportar.
    - No queremos alterar el DataFrame base.
    """
    if columna not in df.columns:
        raise ValueError(f"No se puede ordenar: columna '{columna}' no existe.")
    return df.sort_values(by=columna, ascending=asc)


def limitar_df(df: pd.DataFrame, n: int) -> pd.DataFrame:
    """
    Devuelve las primeras n filas (head).
    """
    if n <= 0:
        raise ValueError("n debe ser > 0")
    return df.head(n)


# =========================================================
# 4) FUNCIÓN "PIPELINE" para facilitar el menú (opcional)
# =========================================================

def generar_df_analisis_completo(productos_df: pd.DataFrame, ventas_df: pd.DataFrame) -> pd.DataFrame:
    """
    - merge INNER
    - calcular total por línea

    Devuelve el df listo para análisis:
    columnas esperadas:
      - id_producto
      - unidades
      - nombre
      - precio
      - total_linea
    """
    df_merge = merge_ventas_con_productos(productos_df, ventas_df)
    df_con_total = calcular_total_por_linea(df_merge)
    return df_con_total


# =========================================================
# 5) GRÁFICOS: guardados en resultados/
# =========================================================

def grafico_productos_mas_vendidos(resumen_df: pd.DataFrame, n: int = 10, nombre_archivo: str = "top_productos_mas_vendidos.png") -> str:
    """
    Genera un gráfico de barras con los N productos más vendidos (por unidades_totales).

    Guardado:
    - Se guarda en resultados/<nombre_archivo>
    - Devuelve la ruta final (string) por comodidad (para imprimirla en el menú)

    Importante:
    - No abrimos ventana (plt.show()), solo guardamos.
    - No especificamos colores (por tu regla de estilo / y por robustez).
    """
    _asegurar_resultados_dir()
    _validar_columnas(resumen_df, ["nombre", "unidades_totales"], "resumen_df")
    if n <= 0:
        raise ValueError("n debe ser > 0")

    top = resumen_df.sort_values(by="unidades_totales", ascending=False).head(n)

    # Creamos figura nueva
    plt.figure()
    plt.bar(top["nombre"], top["unidades_totales"])
    plt.title(f"Top {n} productos más vendidos (unidades)")
    plt.xlabel("Producto")
    plt.ylabel("Unidades totales")
    plt.xticks(rotation=45, ha="right")

    ruta = RESULTADOS_DIR / nombre_archivo
    plt.tight_layout()  # ajusta para que no se corten etiquetas
    plt.savefig(ruta)
    plt.close()  # importante: libera memoria y evita que se acumulen figuras

    return str(ruta)


def grafico_distribucion_precios(productos_df: pd.DataFrame, bins: int = 10, nombre_archivo: str = "distribucion_precios.png") -> str:
    """
    Histograma de distribución de precios de productos.

    ¿Qué muestra?
    - Cómo se reparten los precios: muchos baratos, pocos caros, etc.

    bins:
    - número de "cajones" del histograma.
    - más bins = más detalle.
    """
    _asegurar_resultados_dir()
    _validar_columnas(productos_df, ["precio"], "productos_df")
    if bins <= 0:
        raise ValueError("bins debe ser > 0")

    plt.figure()
    plt.hist(productos_df["precio"], bins=bins)
    plt.title("Distribución de precios (productos)")
    plt.xlabel("Precio")
    plt.ylabel("Frecuencia")

    ruta = RESULTADOS_DIR / nombre_archivo
    plt.tight_layout()
    plt.savefig(ruta)
    plt.close()

    return str(ruta)


def grafico_distribucion_unidades_ventas(ventas_df: pd.DataFrame, bins: int = 10, nombre_archivo: str = "distribucion_unidades_ventas.png") -> str:
    """
    Histograma de unidades por venta (eventos).

    ¿Qué muestra?
    - Si normalmente se venden 1-2 unidades por evento,
      o si hay muchas ventas grandes.
    """
    _asegurar_resultados_dir()
    _validar_columnas(ventas_df, ["unidades"], "ventas_df")
    if bins <= 0:
        raise ValueError("bins debe ser > 0")

    plt.figure()
    plt.hist(ventas_df["unidades"], bins=bins)
    plt.title("Distribución de unidades por venta (eventos)")
    plt.xlabel("Unidades")
    plt.ylabel("Frecuencia")

    ruta = RESULTADOS_DIR / nombre_archivo
    plt.tight_layout()
    plt.savefig(ruta)
    plt.close()

    return str(ruta)


# =========================================================
# 6) FUNCIÓN DE RESUMEN (para imprimir con f-strings)
# =========================================================

def generar_resumen_texto(productos_df: pd.DataFrame, ventas_df: pd.DataFrame) -> dict:
    """
    Genera un pequeño resumen en formato dict listo para imprimir en consola.

    ¿Por qué dict?
    - El menú puede formatearlo con f-strings y decidir qué mostrar.
    - Evitas que el service imprima directamente (separación de responsabilidades).

    Incluye:
    - número de productos
    - número de ventas (eventos)
    - ingresos totales (si se puede calcular)
    """
    logger = get_logger()

    resumen = {
        "num_productos": int(len(productos_df)),
        "num_ventas": int(len(ventas_df)),
        "ingresos_totales": 0.0
    }

    try:
        df_analisis = generar_df_analisis_completo(productos_df, ventas_df)
        resumen["ingresos_totales"] = total_ingresos(df_analisis)
    except Exception as e:
        # Si por cualquier motivo el análisis falla (columnas faltantes, etc.),
        # no queremos tirar todo el programa abajo desde aquí.
        # Esto es un resumen auxiliar: lo registramos y devolvemos lo básico.
        logger.error(f"No se pudo calcular ingresos_totales en resumen: {e}")

    return resumen
