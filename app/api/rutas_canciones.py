"""Rutas HTTP de canciones: adaptador de ENTRADA."""
from __future__ import annotations

from fastapi import APIRouter, Depends, Query, Response, status

from app.api.dependencias import casos_canciones
from app.api.esquemas import CancionDetalle, CancionEntrada, CancionResumen, Error, Letra
from app.aplicacion.casos_uso.canciones import CasosUsoCanciones

router = APIRouter(prefix="/canciones", tags=["Canciones"])
ERR404 = {404: {"model": Error, "description": "La canción no existe"}}


@router.get("", response_model=list[CancionResumen], summary="Listar canciones")
def listar(artista_id: int | None = Query(None, ge=1),
           q: str | None = Query(None, max_length=100, description="Busca por título o artista"),
           limite: int = Query(20, ge=1, le=100),
           desplazamiento: int = Query(0, ge=0),
           casos: CasosUsoCanciones = Depends(casos_canciones)):
    return [CancionResumen.desde(c) for c in casos.listar(artista_id, q, limite, desplazamiento)]


@router.post("", response_model=CancionDetalle, status_code=status.HTTP_201_CREATED,
             summary="Crear canción", responses={400: {"model": Error, "description": "El artista no existe"}})
def crear(datos: CancionEntrada, casos: CasosUsoCanciones = Depends(casos_canciones)):
    return CancionDetalle.desde(casos.crear(**datos.model_dump()))


@router.get("/{cancion_id}", response_model=CancionDetalle, summary="Ver canción con su letra",
            responses=ERR404)
def obtener(cancion_id: int, casos: CasosUsoCanciones = Depends(casos_canciones)):
    return CancionDetalle.desde(casos.obtener(cancion_id))


@router.put("/{cancion_id}", response_model=CancionDetalle, summary="Actualizar canción", responses=ERR404)
def actualizar(cancion_id: int, datos: CancionEntrada, casos: CasosUsoCanciones = Depends(casos_canciones)):
    return CancionDetalle.desde(casos.actualizar(cancion_id, **datos.model_dump()))


@router.delete("/{cancion_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar canción",
               responses=ERR404)
def eliminar(cancion_id: int, casos: CasosUsoCanciones = Depends(casos_canciones)):
    casos.eliminar(cancion_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{cancion_id}/letra", response_model=Letra, summary="Ver solo la letra",
            responses={404: {"model": Error, "description": "La canción no existe o no tiene letra"}})
def letra(cancion_id: int, casos: CasosUsoCanciones = Depends(casos_canciones)):
    c = casos.obtener_letra(cancion_id)
    return Letra(cancion_id=c.id, titulo=c.titulo, artista=c.nombre_artista, letra=c.letra)
