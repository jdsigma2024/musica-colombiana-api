"""Casos de uso de artistas: el PUERTO DE ENTRADA de la aplicación.

Cualquier adaptador de entrada (la API REST, una CLI, una prueba) usa estas clases.
Reciben los puertos de salida por el constructor (inyección de dependencias), así que
no saben si detrás hay SQLite, PostgreSQL o una lista en memoria.
"""
from __future__ import annotations

import uuid

from app.aplicacion.puertos.salida import AlmacenImagenes, RepositorioArtistas, RepositorioCanciones
from app.dominio.errores import Conflicto, DatosInvalidos, NoEncontrado
from app.dominio.modelos import Artista, Genero

MAX_BYTES_IMAGEN = 2 * 1024 * 1024  # 2 MB

# Firmas ("números mágicos") de los formatos permitidos. Se revisa el CONTENIDO del
# archivo, no el nombre ni el Content-Type que envía el cliente, que se pueden falsificar.
FIRMAS = {
    "png": (b"\x89PNG\r\n\x1a\n",),
    "jpg": (b"\xff\xd8\xff",),
    "webp": (b"RIFF",),
}
TIPOS_MIME = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp"}


def detectar_formato(contenido: bytes) -> str | None:
    for formato, firmas in FIRMAS.items():
        if any(contenido.startswith(f) for f in firmas):
            if formato == "webp" and contenido[8:12] != b"WEBP":
                continue
            return formato
    return None


class CasosUsoArtistas:
    def __init__(self, artistas: RepositorioArtistas, canciones: RepositorioCanciones,
                 imagenes: AlmacenImagenes):
        self._artistas = artistas
        self._canciones = canciones
        self._imagenes = imagenes

    # ---------------------------------------------------------------- CRUD
    def crear(self, **datos) -> Artista:
        artista = Artista(**datos)
        if self._artistas.existe_nombre(artista.nombre_artistico):
            raise Conflicto(f"Ya existe un artista llamado '{artista.nombre_artistico}'")
        return self._artistas.guardar(artista)

    def obtener(self, artista_id: int) -> Artista:
        artista = self._artistas.obtener(artista_id)
        if artista is None:
            raise NoEncontrado("Artista", artista_id)
        return artista

    def listar(self, genero: Genero | None = None, texto: str | None = None,
               limite: int = 20, desplazamiento: int = 0) -> list[Artista]:
        return self._artistas.listar(genero, texto, limite, desplazamiento)

    def actualizar(self, artista_id: int, **datos) -> Artista:
        artista = self.obtener(artista_id)
        artista.actualizar(**datos)
        if self._artistas.existe_nombre(artista.nombre_artistico, excluir_id=artista_id):
            raise Conflicto(f"Ya existe un artista llamado '{artista.nombre_artistico}'")
        return self._artistas.guardar(artista)

    def eliminar(self, artista_id: int) -> None:
        artista = self.obtener(artista_id)
        total = self._canciones.contar_por_artista(artista_id)
        if total:
            # Regla de negocio: no se borran canciones de forma implícita.
            raise Conflicto(f"'{artista.nombre_artistico}' tiene {total} canciones; elimínelas primero")
        if artista.imagen:
            self._imagenes.eliminar(artista.imagen)
        self._artistas.eliminar(artista_id)

    # ---------------------------------------------------------------- imagen
    def cambiar_imagen(self, artista_id: int, contenido: bytes, credito: str | None = None) -> Artista:
        artista = self.obtener(artista_id)
        if not contenido:
            raise DatosInvalidos("El archivo está vacío")
        if len(contenido) > MAX_BYTES_IMAGEN:
            raise DatosInvalidos("La imagen supera el tamaño máximo de 2 MB")
        formato = detectar_formato(contenido)
        if formato is None:
            raise DatosInvalidos("Formato no permitido: use PNG, JPG o WEBP")
        # El nombre lo decide el servidor: nunca se usa el nombre que envía el cliente.
        nombre = f"artista-{artista_id}-{uuid.uuid4().hex[:12]}.{formato}"
        self._imagenes.guardar(nombre, contenido)
        anterior = artista.imagen
        artista.imagen = nombre
        artista.credito_imagen = credito
        artista.validar()
        artista = self._artistas.guardar(artista)
        if anterior:
            self._imagenes.eliminar(anterior)
        return artista

    def obtener_imagen(self, artista_id: int) -> tuple[bytes, str] | None:
        """Devuelve (contenido, tipo MIME) o None si el artista no tiene imagen."""
        artista = self.obtener(artista_id)
        if not artista.imagen:
            return None
        contenido = self._imagenes.leer(artista.imagen)
        if contenido is None:
            return None
        formato = artista.imagen.rsplit(".", 1)[-1]
        return contenido, TIPOS_MIME.get(formato, "application/octet-stream")

    def quitar_imagen(self, artista_id: int) -> Artista:
        artista = self.obtener(artista_id)
        if artista.imagen:
            self._imagenes.eliminar(artista.imagen)
            artista.imagen = None
            artista.credito_imagen = None
            artista = self._artistas.guardar(artista)
        return artista
