"""Dependencias de FastAPI y traducción de errores del dominio a HTTP."""
from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.aplicacion.casos_uso.artistas import CasosUsoArtistas
from app.aplicacion.casos_uso.canciones import CasosUsoCanciones
from app.dominio.errores import Conflicto, DatosInvalidos, NoEncontrado


def casos_artistas(request: Request) -> CasosUsoArtistas:
    return request.app.state.contenedor.artistas


def casos_canciones(request: Request) -> CasosUsoCanciones:
    return request.app.state.contenedor.canciones


def registrar_manejadores(app: FastAPI) -> None:
    """El dominio lanza errores propios; aquí se convierten en respuestas HTTP."""

    @app.exception_handler(NoEncontrado)
    def no_encontrado(_: Request, exc: NoEncontrado):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(Conflicto)
    def conflicto(_: Request, exc: Conflicto):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    @app.exception_handler(DatosInvalidos)
    def datos_invalidos(_: Request, exc: DatosInvalidos):
        return JSONResponse(status_code=400, content={"detail": str(exc)})
