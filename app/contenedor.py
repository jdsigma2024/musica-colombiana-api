"""Raíz de composición: el ÚNICO lugar donde se conectan puertos y adaptadores.

Si mañana cambia SQLite por PostgreSQL o el disco por un servicio en la nube,
solo cambia este archivo (y el adaptador nuevo).
"""
from __future__ import annotations

from pathlib import Path

from app.aplicacion.casos_uso.artistas import CasosUsoArtistas
from app.aplicacion.casos_uso.canciones import CasosUsoCanciones
from app.infraestructura.imagenes.almacen_local import AlmacenImagenesLocal
from app.infraestructura.sqlite.conexion import BaseDatosSQLite
from app.infraestructura.sqlite.repositorios import RepositorioArtistasSQLite, RepositorioCancionesSQLite


class Contenedor:
    def __init__(self, ruta_bd: str | Path, carpeta_imagenes: str | Path):
        bd = BaseDatosSQLite(ruta_bd)
        repo_artistas = RepositorioArtistasSQLite(bd)
        repo_canciones = RepositorioCancionesSQLite(bd)
        imagenes = AlmacenImagenesLocal(carpeta_imagenes)
        self.artistas = CasosUsoArtistas(repo_artistas, repo_canciones, imagenes)
        self.canciones = CasosUsoCanciones(repo_canciones, repo_artistas)
