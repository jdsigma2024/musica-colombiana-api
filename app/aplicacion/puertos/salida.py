"""Puertos de SALIDA: lo que la aplicación NECESITA del mundo exterior.

Son interfaces (clases abstractas). La aplicación solo conoce estos contratos;
las implementaciones concretas (SQLite, disco local) son adaptadores en
app/infraestructura. Cambiar SQLite por PostgreSQL = escribir otro adaptador,
sin tocar el dominio ni los casos de uso.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from app.dominio.modelos import Artista, Cancion, Genero


class RepositorioArtistas(ABC):
    @abstractmethod
    def guardar(self, artista: Artista) -> Artista:
        """Inserta (si no tiene id) o actualiza. Devuelve el artista con su id."""

    @abstractmethod
    def obtener(self, artista_id: int) -> Artista | None: ...

    @abstractmethod
    def listar(self, genero: Genero | None = None, texto: str | None = None,
               limite: int = 20, desplazamiento: int = 0) -> list[Artista]: ...

    @abstractmethod
    def eliminar(self, artista_id: int) -> None: ...

    @abstractmethod
    def existe_nombre(self, nombre_artistico: str, excluir_id: int | None = None) -> bool: ...


class RepositorioCanciones(ABC):
    @abstractmethod
    def guardar(self, cancion: Cancion) -> Cancion: ...

    @abstractmethod
    def obtener(self, cancion_id: int) -> Cancion | None: ...

    @abstractmethod
    def listar(self, artista_id: int | None = None, texto: str | None = None,
               limite: int = 20, desplazamiento: int = 0) -> list[Cancion]: ...

    @abstractmethod
    def eliminar(self, cancion_id: int) -> None: ...

    @abstractmethod
    def contar_por_artista(self, artista_id: int) -> int: ...


class AlmacenImagenes(ABC):
    @abstractmethod
    def guardar(self, nombre: str, contenido: bytes) -> None: ...

    @abstractmethod
    def leer(self, nombre: str) -> bytes | None: ...

    @abstractmethod
    def eliminar(self, nombre: str) -> None: ...
