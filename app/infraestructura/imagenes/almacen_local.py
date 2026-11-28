"""Adaptador de salida: guarda las imágenes en una carpeta del disco.

Para producción se podría escribir otro adaptador (S3, Cloudinary, Azure Blob)
que implemente el mismo puerto AlmacenImagenes, sin cambiar los casos de uso.
"""
from __future__ import annotations

import re
from pathlib import Path

from app.aplicacion.puertos.salida import AlmacenImagenes

NOMBRE_VALIDO = re.compile(r"^[a-z0-9][a-z0-9\-]*\.(png|jpg|webp)$")


class AlmacenImagenesLocal(AlmacenImagenes):
    def __init__(self, carpeta: str | Path):
        self._carpeta = Path(carpeta).resolve()
        self._carpeta.mkdir(parents=True, exist_ok=True)

    def _ruta(self, nombre: str) -> Path:
        # Defensa contra "path traversal" (../../etc/passwd): solo nombres simples y dentro de la carpeta.
        if not NOMBRE_VALIDO.match(nombre):
            raise ValueError(f"Nombre de imagen inválido: {nombre!r}")
        ruta = (self._carpeta / nombre).resolve()
        if ruta.parent != self._carpeta:
            raise ValueError("Ruta fuera del almacén de imágenes")
        return ruta

    def guardar(self, nombre: str, contenido: bytes) -> None:
        self._ruta(nombre).write_bytes(contenido)

    def leer(self, nombre: str) -> bytes | None:
        ruta = self._ruta(nombre)
        return ruta.read_bytes() if ruta.exists() else None

    def eliminar(self, nombre: str) -> None:
        self._ruta(nombre).unlink(missing_ok=True)
