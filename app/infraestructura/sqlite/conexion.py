"""Conexión a SQLite (módulo estándar sqlite3, sin ORM)."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path

ESQUEMA = """
CREATE TABLE IF NOT EXISTS artistas (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_artistico TEXT NOT NULL UNIQUE COLLATE NOCASE,
    nombre_real      TEXT,
    genero           TEXT NOT NULL,
    ciudad_origen    TEXT,
    anio_nacimiento  INTEGER,
    biografia        TEXT NOT NULL DEFAULT '',
    imagen           TEXT,
    credito_imagen   TEXT
);
CREATE TABLE IF NOT EXISTS canciones (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    artista_id  INTEGER NOT NULL REFERENCES artistas(id) ON DELETE RESTRICT,
    titulo      TEXT NOT NULL,
    anio        INTEGER,
    compositor  TEXT,
    letra       TEXT
);
CREATE INDEX IF NOT EXISTS idx_canciones_artista ON canciones(artista_id);
"""


class BaseDatosSQLite:
    """Abre una conexión corta por operación: es seguro con los hilos de FastAPI."""

    def __init__(self, ruta: str | Path):
        self.ruta = str(ruta)
        with self.conexion() as con:
            con.executescript(ESQUEMA)
            # Migración: bases creadas con la versión anterior no tienen esta columna.
            columnas = {fila["name"] for fila in con.execute("PRAGMA table_info(artistas)")}
            if "credito_imagen" not in columnas:
                con.execute("ALTER TABLE artistas ADD COLUMN credito_imagen TEXT")

    @contextmanager
    def conexion(self):
        con = sqlite3.connect(self.ruta)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        try:
            yield con
            con.commit()
        except Exception:
            con.rollback()
            raise
        finally:
            con.close()
