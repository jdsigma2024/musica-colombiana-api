"""Entidades del dominio: Artista y Canción.

Esta capa es el CENTRO del hexágono: no importa FastAPI, ni SQLite, ni Pydantic.
Solo Python. Por eso se puede probar sin base de datos ni servidor.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date
from enum import Enum

from app.dominio.errores import DatosInvalidos

ANIO_MINIMO = 1900
MAX_LETRA = 10_000


class Genero(str, Enum):
    VALLENATO = "vallenato"
    REGUETON = "regueton"
    POPULAR = "popular"  # música popular / despecho (estilo Jhonny Rivera, Darío Gómez)
    CUMBIA = "cumbia"
    CHAMPETA = "champeta"
    SALSA = "salsa"


def _texto_obligatorio(valor: str | None, campo: str, maximo: int) -> str:
    texto = (valor or "").strip()
    if not texto:
        raise DatosInvalidos(f"El campo '{campo}' es obligatorio")
    if len(texto) > maximo:
        raise DatosInvalidos(f"El campo '{campo}' admite máximo {maximo} caracteres")
    return texto


def _texto_opcional(valor: str | None, campo: str, maximo: int) -> str | None:
    if valor is None:
        return None
    texto = valor.strip()
    if len(texto) > maximo:
        raise DatosInvalidos(f"El campo '{campo}' admite máximo {maximo} caracteres")
    return texto or None


def _anio(valor: int | None, campo: str) -> int | None:
    if valor is None:
        return None
    actual = date.today().year
    if not ANIO_MINIMO <= valor <= actual:
        raise DatosInvalidos(f"El campo '{campo}' debe estar entre {ANIO_MINIMO} y {actual}")
    return valor


@dataclass
class Artista:
    nombre_artistico: str
    genero: Genero
    nombre_real: str | None = None
    ciudad_origen: str | None = None
    anio_nacimiento: int | None = None
    biografia: str = ""
    imagen: str | None = None  # nombre del archivo en el almacén de imágenes
    credito_imagen: str | None = None  # autor y licencia de la foto, p. ej. "Foto: Ana Pérez, CC BY-SA 4.0"
    id: int | None = None

    def __post_init__(self):
        self.validar()

    def validar(self) -> None:
        self.nombre_artistico = _texto_obligatorio(self.nombre_artistico, "nombre_artistico", 100)
        self.credito_imagen = _texto_opcional(self.credito_imagen, "credito_imagen", 300)
        self.nombre_real = _texto_opcional(self.nombre_real, "nombre_real", 150)
        self.ciudad_origen = _texto_opcional(self.ciudad_origen, "ciudad_origen", 100)
        self.anio_nacimiento = _anio(self.anio_nacimiento, "anio_nacimiento")
        self.biografia = (self.biografia or "").strip()
        if len(self.biografia) > 2000:
            raise DatosInvalidos("El campo 'biografia' admite máximo 2000 caracteres")
        try:
            self.genero = Genero(self.genero)
        except ValueError:
            validos = ", ".join(g.value for g in Genero)
            raise DatosInvalidos(f"Género inválido. Valores permitidos: {validos}") from None

    def actualizar(self, **datos) -> None:
        """Reemplaza los datos descriptivos y vuelve a validar. La imagen no se toca aquí."""
        for campo in ("nombre_artistico", "genero", "nombre_real", "ciudad_origen",
                      "anio_nacimiento", "biografia"):
            if campo in datos:
                setattr(self, campo, datos[campo])
        self.validar()

    @property
    def slug(self) -> str:
        """Nombre en minúsculas, sin tildes ni espacios: 'Jorge Celedón' -> 'jorge-celedon'."""
        texto = unicodedata.normalize("NFKD", self.nombre_artistico).encode("ascii", "ignore").decode()
        return re.sub(r"[^a-z0-9]+", "-", texto.lower()).strip("-")

    @property
    def iniciales(self) -> str:
        palabras = [p for p in self.nombre_artistico.split() if p[:1].isalnum()]
        return "".join(p[0] for p in palabras[:2]).upper() or "?"


@dataclass
class Cancion:
    titulo: str
    artista_id: int
    anio: int | None = None
    compositor: str | None = None
    letra: str | None = None
    id: int | None = None
    nombre_artista: str | None = field(default=None, compare=False)  # dato de lectura

    def __post_init__(self):
        self.validar()

    def validar(self) -> None:
        self.titulo = _texto_obligatorio(self.titulo, "titulo", 150)
        self.compositor = _texto_opcional(self.compositor, "compositor", 150)
        self.anio = _anio(self.anio, "anio")
        if self.letra is not None:
            self.letra = self.letra.strip() or None
            if self.letra and len(self.letra) > MAX_LETRA:
                raise DatosInvalidos(f"La letra admite máximo {MAX_LETRA} caracteres")
        if not isinstance(self.artista_id, int) or self.artista_id < 1:
            raise DatosInvalidos("El campo 'artista_id' es inválido")

    def actualizar(self, **datos) -> None:
        for campo in ("titulo", "artista_id", "anio", "compositor", "letra"):
            if campo in datos:
                setattr(self, campo, datos[campo])
        self.validar()

    @property
    def tiene_letra(self) -> bool:
        return bool(self.letra)
