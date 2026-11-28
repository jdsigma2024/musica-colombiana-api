"""Casos de uso de canciones (puerto de entrada)."""
from __future__ import annotations

from app.aplicacion.puertos.salida import RepositorioArtistas, RepositorioCanciones
from app.dominio.errores import DatosInvalidos, NoEncontrado
from app.dominio.modelos import Cancion


class CasosUsoCanciones:
    def __init__(self, canciones: RepositorioCanciones, artistas: RepositorioArtistas):
        self._canciones = canciones
        self._artistas = artistas

    def _exigir_artista(self, artista_id: int) -> None:
        if self._artistas.obtener(artista_id) is None:
            raise DatosInvalidos(f"El artista {artista_id} no existe")

    def crear(self, **datos) -> Cancion:
        cancion = Cancion(**datos)
        self._exigir_artista(cancion.artista_id)
        return self._canciones.guardar(cancion)

    def obtener(self, cancion_id: int) -> Cancion:
        cancion = self._canciones.obtener(cancion_id)
        if cancion is None:
            raise NoEncontrado("Canción", cancion_id)
        return cancion

    def listar(self, artista_id: int | None = None, texto: str | None = None,
               limite: int = 20, desplazamiento: int = 0) -> list[Cancion]:
        if artista_id is not None and self._artistas.obtener(artista_id) is None:
            raise NoEncontrado("Artista", artista_id)
        return self._canciones.listar(artista_id, texto, limite, desplazamiento)

    def actualizar(self, cancion_id: int, **datos) -> Cancion:
        cancion = self.obtener(cancion_id)
        cancion.actualizar(**datos)
        self._exigir_artista(cancion.artista_id)
        return self._canciones.guardar(cancion)

    def eliminar(self, cancion_id: int) -> None:
        self.obtener(cancion_id)
        self._canciones.eliminar(cancion_id)

    def obtener_letra(self, cancion_id: int) -> Cancion:
        cancion = self.obtener(cancion_id)
        if not cancion.tiene_letra:
            raise NoEncontrado("Letra de la canción", cancion_id)
        return cancion
