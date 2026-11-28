"""Errores del dominio.

El dominio no sabe nada de HTTP: lanza estos errores y es el adaptador de entrada
(la API) el que los traduce a códigos 400, 404 o 409.
"""


class ErrorDominio(Exception):
    """Error base de las reglas del negocio."""


class DatosInvalidos(ErrorDominio):
    """Los datos no cumplen una regla del dominio."""


class NoEncontrado(ErrorDominio):
    def __init__(self, recurso: str, identificador):
        super().__init__(f"{recurso} {identificador} no existe")
        self.recurso = recurso
        self.identificador = identificador


class Conflicto(ErrorDominio):
    """La operación choca con el estado actual (duplicados, dependencias)."""
