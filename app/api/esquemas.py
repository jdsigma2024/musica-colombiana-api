"""Esquemas Pydantic (DTO) de la API.

Son el contrato HTTP: validan la entrada y dan forma a la salida. NO son el dominio:
si mañana la API cambia de formato, el dominio no se entera.
"""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field

from app.dominio.modelos import Artista, Cancion, Genero


# ---------------------------------------------------------------- artistas
class ArtistaEntrada(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": {
        "nombre_artistico": "Los Juglares de UNIMINUTO", "nombre_real": None,
        "genero": "vallenato", "ciudad_origen": "Valledupar", "anio_nacimiento": None,
        "biografia": "Agrupación de ejemplo creada para la clase."}})

    nombre_artistico: str = Field(min_length=1, max_length=100)
    genero: Genero
    nombre_real: str | None = Field(default=None, max_length=150)
    ciudad_origen: str | None = Field(default=None, max_length=100)
    anio_nacimiento: int | None = Field(default=None, ge=1900)
    biografia: str = Field(default="", max_length=2000)


class ArtistaSalida(BaseModel):
    id: int
    nombre_artistico: str
    genero: Genero
    nombre_real: str | None
    ciudad_origen: str | None
    anio_nacimiento: int | None
    biografia: str
    tiene_imagen: bool
    imagen_url: str
    credito_imagen: str | None

    @classmethod
    def desde(cls, a: Artista) -> "ArtistaSalida":
        return cls(id=a.id, nombre_artistico=a.nombre_artistico, genero=a.genero,
                   nombre_real=a.nombre_real, ciudad_origen=a.ciudad_origen,
                   anio_nacimiento=a.anio_nacimiento, biografia=a.biografia,
                   tiene_imagen=bool(a.imagen), imagen_url=f"/artistas/{a.id}/imagen",
                   credito_imagen=a.credito_imagen)


# ---------------------------------------------------------------- canciones
class CancionEntrada(BaseModel):
    model_config = ConfigDict(json_schema_extra={"example": {
        "titulo": "Canción de prueba", "artista_id": 1, "anio": 2024,
        "compositor": "Estudiante UNIMINUTO",
        "letra": "Esta es una letra de ejemplo escrita para la clase,\nno pertenece a ningún artista."}})

    titulo: str = Field(min_length=1, max_length=150)
    artista_id: int = Field(ge=1)
    anio: int | None = Field(default=None, ge=1900)
    compositor: str | None = Field(default=None, max_length=150)
    letra: str | None = Field(default=None, max_length=10_000)


class CancionResumen(BaseModel):
    id: int
    titulo: str
    artista_id: int
    artista: str | None
    anio: int | None
    compositor: str | None
    tiene_letra: bool

    @classmethod
    def desde(cls, c: Cancion) -> "CancionResumen":
        return cls(id=c.id, titulo=c.titulo, artista_id=c.artista_id, artista=c.nombre_artista,
                   anio=c.anio, compositor=c.compositor, tiene_letra=c.tiene_letra)


class CancionDetalle(CancionResumen):
    letra: str | None

    @classmethod
    def desde(cls, c: Cancion) -> "CancionDetalle":
        return cls(**CancionResumen.desde(c).model_dump(), letra=c.letra)


class Letra(BaseModel):
    cancion_id: int
    titulo: str
    artista: str | None
    letra: str


class Error(BaseModel):
    detail: str
