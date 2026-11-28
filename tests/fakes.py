"""Adaptadores FALSOS en memoria.

Implementan los mismos puertos que SQLite y el disco. Con ellos los casos de uso se
prueban en milisegundos, sin base de datos ni servidor: es la gran ventaja de la
arquitectura hexagonal.
"""
from copy import deepcopy

from app.aplicacion.puertos.salida import AlmacenImagenes, RepositorioArtistas, RepositorioCanciones


class ArtistasEnMemoria(RepositorioArtistas):
    def __init__(self):
        self.datos, self._sig = {}, 1

    def guardar(self, artista):
        if artista.id is None:
            artista.id, self._sig = self._sig, self._sig + 1
        self.datos[artista.id] = deepcopy(artista)
        return artista

    def obtener(self, artista_id):
        return deepcopy(self.datos.get(artista_id))

    def listar(self, genero=None, texto=None, limite=20, desplazamiento=0):
        r = [a for a in self.datos.values()
             if (genero is None or a.genero == genero)
             and (not texto or texto.lower() in a.nombre_artistico.lower())]
        return deepcopy(sorted(r, key=lambda a: a.nombre_artistico)[desplazamiento:desplazamiento + limite])

    def eliminar(self, artista_id):
        self.datos.pop(artista_id, None)

    def existe_nombre(self, nombre_artistico, excluir_id=None):
        return any(a.nombre_artistico.lower() == nombre_artistico.lower() and a.id != excluir_id
                   for a in self.datos.values())


class CancionesEnMemoria(RepositorioCanciones):
    def __init__(self):
        self.datos, self._sig = {}, 1

    def guardar(self, cancion):
        if cancion.id is None:
            cancion.id, self._sig = self._sig, self._sig + 1
        self.datos[cancion.id] = deepcopy(cancion)
        return cancion

    def obtener(self, cancion_id):
        return deepcopy(self.datos.get(cancion_id))

    def listar(self, artista_id=None, texto=None, limite=20, desplazamiento=0):
        r = [c for c in self.datos.values()
             if (artista_id is None or c.artista_id == artista_id)
             and (not texto or texto.lower() in c.titulo.lower())]
        return deepcopy(r[desplazamiento:desplazamiento + limite])

    def eliminar(self, cancion_id):
        self.datos.pop(cancion_id, None)

    def contar_por_artista(self, artista_id):
        return sum(1 for c in self.datos.values() if c.artista_id == artista_id)


class ImagenesEnMemoria(AlmacenImagenes):
    def __init__(self):
        self.archivos = {}

    def guardar(self, nombre, contenido):
        self.archivos[nombre] = contenido

    def leer(self, nombre):
        return self.archivos.get(nombre)

    def eliminar(self, nombre):
        self.archivos.pop(nombre, None)


PNG_MINIMO = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00"
              b"\x1f\x15\xc4\x89\x00\x00\x00\rIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x05\x18\xd8N\x00"
              b"\x00\x00\x00IEND\xaeB`\x82")
