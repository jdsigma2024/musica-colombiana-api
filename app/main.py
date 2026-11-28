"""Punto de entrada de la API.

Ejecutar:  uvicorn app.main:app --reload     ->  http://127.0.0.1:8000/docs
"""
from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.api import rutas_artistas, rutas_canciones
from app.api.dependencias import registrar_manejadores
from app.contenedor import Contenedor
from app.infraestructura.semilla import sembrar

DESCRIPCION = """
API de **artistas colombianos** (vallenato, reguetón y más), sus **canciones**, **letras**
e **imágenes**, construida con **arquitectura hexagonal** (puertos y adaptadores).

- La base inicial trae artistas y canciones reales **sin letras ni fotografías**, por derechos
  de autor. Agregue letras e imágenes solo si tiene derecho a usarlas.
- Si un artista no tiene imagen, `GET /artistas/{id}/imagen` devuelve un avatar con sus iniciales.

Proyecto académico · UNIMINUTO.
Profesor: José Danilo Sánchez T.
"""

# Orígenes (sitios web) que pueden consultar la API desde el navegador.
# Por defecto: cualquier página servida en ESTE computador (localhost o 127.0.0.1, en cualquier
# puerto: Live Server 5500/5501, Vite 5173, http.server 8080, Live Preview 3000...).
# En producción se fija la lista exacta: MUSICA_CORS="https://mi-sitio.com,https://otro.com"
ORIGENES_LOCALES = r"http://(localhost|127\.0\.0\.1)(:\d+)?"


def crear_app(ruta_bd: str | None = None, carpeta_imagenes: str | None = None,
              cargar_semilla: bool = True) -> FastAPI:
    contenedor = Contenedor(
        ruta_bd or os.environ.get("MUSICA_BD", "musica.db"),
        carpeta_imagenes or os.environ.get("MUSICA_IMAGENES", "imagenes"),
    )
    if cargar_semilla:
        sembrar(contenedor.artistas, contenedor.canciones)

    app = FastAPI(title="Música Colombiana API", version="1.0.0", description=DESCRIPCION)
    app.state.contenedor = contenedor
    origenes = [o.strip() for o in os.environ.get("MUSICA_CORS", "").split(",") if o.strip()]
    app.add_middleware(CORSMiddleware, allow_origins=origenes,
                       allow_origin_regex=None if origenes else ORIGENES_LOCALES,
                       allow_methods=["GET", "POST", "PUT", "DELETE"], allow_headers=["Content-Type"])
    registrar_manejadores(app)
    app.include_router(rutas_artistas.router)
    app.include_router(rutas_canciones.router)

    @app.get("/", include_in_schema=False)
    def inicio():
        return RedirectResponse("/docs")

    return app


app = crear_app()
