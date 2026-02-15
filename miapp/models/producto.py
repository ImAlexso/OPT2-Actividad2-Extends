"""
producto.py

Modelo (domain model) de Producto.

Responsabilidad del modelo:
- Garantizar que un Producto SIEMPRE tiene datos coherentes:
  * id_producto > 0
  * nombre no vacío y normalizado
  * precio > 0

Qué NO hace este modelo:
- No decide si el id está duplicado (eso es del service)
- No persiste en CSV/JSON (eso es del service)
- No usa pandas
- No hace logging (el service captura el error y decide si loguea)

Este modelo solo valida y normaliza sus propios datos.
"""

class Producto:
    def __init__(self, id_producto: int, nombre: str, precio: float):
        # Importante: asignamos usando las propiedades para que pase por validación
        self.id_producto = id_producto
        self.nombre = nombre
        self.precio = precio

    def __str__(self) -> str:
        return f"Producto(id_producto={self.id_producto}, nombre='{self.nombre}', precio={self.precio})"

    def convertir_a_dict(self) -> dict:
        """
        Convierte el objeto a dict con el esquema que usaremos en pandas/CSV.

        Ojo: aquí el nombre de la clave es "id" porque en el DataFrame/CSV
        hemos decidido que la columna se llame "id" (consistencia en todo el proyecto).
        """
        return {
            "id": self.id_producto,
            "nombre": self.nombre,
            "precio": self.precio
        }

    # -------------------------
    # id_producto (validación)
    # -------------------------
    @property
    def id_producto(self) -> int:
        return self._id_producto

    @id_producto.setter
    def id_producto(self, valor: int) -> None:
        # Validación de tipo (opcional pero recomendable)
        if not isinstance(valor, int):
            raise TypeError("El id_producto debe ser un entero (int).")

        # Regla del dominio: id_producto > 0
        if valor <= 0:
            raise ValueError("El id_producto debe ser mayor que 0.")

        self._id_producto = valor

    # -------------------------
    # nombre (validación + normalización)
    # -------------------------
    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        if not isinstance(valor, str):
            raise TypeError("El nombre debe ser un texto (str).")

        # 1) Quitamos espacios a los lados
        valor = valor.strip()

        # 2) Si tras strip queda vacío => inválido
        if valor == "":
            raise ValueError("El nombre no puede estar vacío.")

        # 3) Reducimos espacios múltiples a uno:
        #    En vez de split(" "), usamos split() sin parámetro.
        #    split() por defecto separa por CUALQUIER cantidad de espacios
        #    y además elimina elementos vacíos.
        #
        #    Ejemplo:
        #    "pan de    molde".split() -> ["pan", "de", "molde"]
        palabras = valor.split()

        # 4) Normalizamos cada palabra:
        #    capitalize() -> primera letra mayúscula, resto minúscula
        #    "pAn" -> "Pan"
        palabras = [p.capitalize() for p in palabras]

        # 5) Unimos con un solo espacio
        valor_normalizado = " ".join(palabras)

        # 6) Validación de caracteres inválidos (ejemplo simple)
        #    (Puedes ajustar esta lista según lo que decida tu práctica)
        caracteres_invalidos = {"@", "#", "$", "%", "^", "&", "*", "(", ")", "!", "~", "`"}
        if any(ch in valor_normalizado for ch in caracteres_invalidos):
            raise ValueError("El nombre no puede contener caracteres inválidos.")

        self._nombre = valor_normalizado

    # -------------------------
    # precio (validación)
    # -------------------------
    @property
    def precio(self) -> float:
        return self._precio

    @precio.setter
    def precio(self, valor: float) -> None:
        # Permitimos int o float (porque a veces viene como int desde input)
        if not isinstance(valor, (int, float)):
            raise TypeError("El precio debe ser un número (int o float).")

        # Regla del dominio: precio > 0
        if valor <= 0:
            raise ValueError("El precio debe ser mayor que 0.")

        self._precio = float(valor)
