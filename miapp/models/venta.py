class Venta:
    def __init__(self, id_producto: int, unidades: int):
        # Importante: asignamos usando las propiedades para que pase por validación
        self.id_producto = id_producto
        self.unidades = unidades
    def __str__(self) -> str:
        return f"Venta(id_producto={self.id_producto}, unidades={self.unidades})"
    def convertir_a_dict(self) -> dict:
        """
        Convierte el objeto a dict con el esquema que usaremos en pandas/JSON.

        Ojo: aquí el nombre de la clave es "id_producto" porque en el JSON
        hemos decidido que la clave se llame así (consistencia en todo el proyecto).
        """
        return {
            "id_producto": self.id_producto,
            "unidades": self.unidades
        }
    @property
    def id_producto(self) -> int:
        return self._id_producto

    @id_producto.setter
    def id_producto(self, valor: int) -> None:
        if not isinstance(valor, int):
            raise TypeError("El id_producto debe ser un entero (int).")

        if valor <= 0:
            raise ValueError("El id_producto debe ser mayor que 0.")

        self._id_producto = valor
    @property
    def unidades(self) -> int:
        return self._unidades      
    @unidades.setter
    def unidades(self, valor: int) -> None:
        if not isinstance(valor, int):
            raise TypeError("Las unidades deben ser un entero (int).")

        if valor < 0:
            raise ValueError("Las unidades no pueden ser negativas.")

        self._unidades = valor