"""Adaptadores de salida: implementan los puertos de repositorio con SQLite.

Todas las consultas son parametrizadas (?): los datos del usuario nunca se
concatenan al SQL, lo que evita la inyección SQL.
"""
from __future__ import annotations

import sqlite3

from app.aplicacion.puertos.salida import RepositorioArtistas, RepositorioCanciones
from app.dominio.modelos import Artista, Cancion, Genero
from app.infraestructura.sqlite.conexion import BaseDatosSQLite


def _patron(texto: str) -> str:
    """Convierte un texto de búsqueda en un patrón LIKE, escapando los comodines."""
    limpio = texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{limpio}%"


class RepositorioArtistasSQLite(RepositorioArtistas):
    def __init__(self, bd: BaseDatosSQLite):
        self._bd = bd

    @staticmethod
    def _a_entidad(fila: sqlite3.Row) -> Artista:
        return Artista(id=fila["id"], nombre_artistico=fila["nombre_artistico"],
                       nombre_real=fila["nombre_real"], genero=Genero(fila["genero"]),
                       ciudad_origen=fila["ciudad_origen"], anio_nacimiento=fila["anio_nacimiento"],
                       biografia=fila["biografia"], imagen=fila["imagen"],
                       credito_imagen=fila["credito_imagen"])

    def guardar(self, artista: Artista) -> Artista:
        valores = (artista.nombre_artistico, artista.nombre_real, artista.genero.value,
                   artista.ciudad_origen, artista.anio_nacimiento, artista.biografia, artista.imagen,
                   artista.credito_imagen)
        with self._bd.conexion() as con:
            if artista.id is None:
                cur = con.execute(
                    "INSERT INTO artistas (nombre_artistico, nombre_real, genero, ciudad_origen, "
                    "anio_nacimiento, biografia, imagen, credito_imagen) VALUES (?,?,?,?,?,?,?,?)", valores)
                artista.id = cur.lastrowid
            else:
                con.execute(
                    "UPDATE artistas SET nombre_artistico=?, nombre_real=?, genero=?, ciudad_origen=?, "
                    "anio_nacimiento=?, biografia=?, imagen=?, credito_imagen=? WHERE id=?", (*valores, artista.id))
        return artista

    def obtener(self, artista_id: int) -> Artista | None:
        with self._bd.conexion() as con:
            fila = con.execute("SELECT * FROM artistas WHERE id = ?", (artista_id,)).fetchone()
        return self._a_entidad(fila) if fila else None

    def listar(self, genero=None, texto=None, limite=20, desplazamiento=0) -> list[Artista]:
        condiciones, parametros = [], []
        if genero is not None:
            condiciones.append("genero = ?")
            parametros.append(Genero(genero).value)
        if texto:
            condiciones.append("(nombre_artistico LIKE ? ESCAPE '\\' OR nombre_real LIKE ? ESCAPE '\\')")
            parametros += [_patron(texto)] * 2
        donde = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""
        with self._bd.conexion() as con:
            filas = con.execute(
                f"SELECT * FROM artistas {donde} ORDER BY nombre_artistico LIMIT ? OFFSET ?",  # nosec B608
                (*parametros, limite, desplazamiento)).fetchall()
        return [self._a_entidad(f) for f in filas]

    def eliminar(self, artista_id: int) -> None:
        with self._bd.conexion() as con:
            con.execute("DELETE FROM artistas WHERE id = ?", (artista_id,))

    def existe_nombre(self, nombre_artistico: str, excluir_id: int | None = None) -> bool:
        with self._bd.conexion() as con:
            fila = con.execute(
                "SELECT 1 FROM artistas WHERE nombre_artistico = ? COLLATE NOCASE AND id IS NOT ?",
                (nombre_artistico, excluir_id)).fetchone()
        return fila is not None


class RepositorioCancionesSQLite(RepositorioCanciones):
    def __init__(self, bd: BaseDatosSQLite):
        self._bd = bd

    @staticmethod
    def _a_entidad(fila: sqlite3.Row) -> Cancion:
        return Cancion(id=fila["id"], titulo=fila["titulo"], artista_id=fila["artista_id"],
                       anio=fila["anio"], compositor=fila["compositor"], letra=fila["letra"],
                       nombre_artista=fila["nombre_artista"])

    _SELECT = ("SELECT c.*, a.nombre_artistico AS nombre_artista "
               "FROM canciones c JOIN artistas a ON a.id = c.artista_id")

    def guardar(self, cancion: Cancion) -> Cancion:
        valores = (cancion.artista_id, cancion.titulo, cancion.anio, cancion.compositor, cancion.letra)
        with self._bd.conexion() as con:
            if cancion.id is None:
                cur = con.execute(
                    "INSERT INTO canciones (artista_id, titulo, anio, compositor, letra) VALUES (?,?,?,?,?)",
                    valores)
                cancion.id = cur.lastrowid
            else:
                con.execute(
                    "UPDATE canciones SET artista_id=?, titulo=?, anio=?, compositor=?, letra=? WHERE id=?",
                    (*valores, cancion.id))
        return self.obtener(cancion.id)

    def obtener(self, cancion_id: int) -> Cancion | None:
        with self._bd.conexion() as con:
            fila = con.execute(f"{self._SELECT} WHERE c.id = ?", (cancion_id,)).fetchone()  # nosec B608
        return self._a_entidad(fila) if fila else None

    def listar(self, artista_id=None, texto=None, limite=20, desplazamiento=0) -> list[Cancion]:
        condiciones, parametros = [], []
        if artista_id is not None:
            condiciones.append("c.artista_id = ?")
            parametros.append(artista_id)
        if texto:
            condiciones.append("(c.titulo LIKE ? ESCAPE '\\' OR a.nombre_artistico LIKE ? ESCAPE '\\')")
            parametros += [_patron(texto)] * 2
        donde = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""
        with self._bd.conexion() as con:
            filas = con.execute(
                f"{self._SELECT} {donde} ORDER BY a.nombre_artistico, c.titulo LIMIT ? OFFSET ?",  # nosec B608
                (*parametros, limite, desplazamiento)).fetchall()
        return [self._a_entidad(f) for f in filas]

    def eliminar(self, cancion_id: int) -> None:
        with self._bd.conexion() as con:
            con.execute("DELETE FROM canciones WHERE id = ?", (cancion_id,))

    def contar_por_artista(self, artista_id: int) -> int:
        with self._bd.conexion() as con:
            return con.execute("SELECT COUNT(*) FROM canciones WHERE artista_id = ?",
                               (artista_id,)).fetchone()[0]
