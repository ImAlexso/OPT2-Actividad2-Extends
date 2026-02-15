"""
input_utils.py

Pequeñas funciones para pedir datos por consola con validación básica,
para no repetir 200 veces el mismo try/except en los menús.

Esto NO es un service, es UI (consola).
"""

from __future__ import annotations


def pedir_opcion(mensaje: str, opciones_validas: set[str]) -> str:
    """
    Pide una opción al usuario hasta que sea válida.
    """
    while True:
        op = input(mensaje).strip().lower()
        if op in opciones_validas:
            return op
        print(f"Opción inválida. Opciones válidas: {sorted(opciones_validas)}")


def pedir_int(mensaje: str, minimo: int | None = None) -> int:
    """
    Pide un entero por consola.
    Si minimo no es None, exige valor >= minimo.
    """
    while True:
        raw = input(mensaje).strip()
        try:
            val = int(raw)
            if minimo is not None and val < minimo:
                print(f"Debe ser >= {minimo}.")
                continue
            return val
        except ValueError:
            print("Introduce un número entero válido.")


def pedir_float(mensaje: str, minimo: float | None = None) -> float:
    """
    Pide un float por consola.
    Si minimo no es None, exige valor >= minimo.
    """
    while True:
        raw = input(mensaje).strip().replace(",", ".")
        try:
            val = float(raw)
            if minimo is not None and val < minimo:
                print(f"Debe ser >= {minimo}.")
                continue
            return val
        except ValueError:
            print("Introduce un número válido (ej: 12.5).")


def pedir_si_no(mensaje: str) -> bool:
    """
    Devuelve True si el usuario responde 's', False si responde 'n'.
    """
    op = pedir_opcion(mensaje, {"s", "n"})
    return op == "s"


def pedir_texto(mensaje: str) -> str:
    """
    Pide texto no vacío.
    """
    while True:
        t = input(mensaje).strip()
        if t != "":
            return t
        print("No puede estar vacío.")
