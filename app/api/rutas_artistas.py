"""Rutas HTTP de artistas: adaptador de ENTRADA.

Cada función solo traduce HTTP <-> caso de uso. No hay reglas de negocio aquí.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, Query, Response, UploadFile, status

from app.api.avatar import avatar_svg
from app.api.dependencias import casos_artistas, casos_canciones
from app.api.esquemas import ArtistaEntrada, ArtistaSalida, CancionResumen, Error
from app.aplicacion.casos_uso.artistas import MAX_BYTES_IMAGEN, CasosUsoArtistas
from app.aplicacion.casos_uso.canciones import CasosUsoCanciones
from app.dominio.modelos import Genero

router = APIRouter(prefix="/artistas", tags=["Artistas"])
ERR404 = {404: {"model": Error, "description": "El artista no existe"}}


@router.get("", response_model=list[ArtistaSalida], summary="Listar artistas")
def listar(genero: Genero | None = None,
           q: str | None = Query(None, max_length=100, description="Busca por nombre"),
           limite: int = Query(20, ge=1, le=100),
           desplazamiento: int = Query(0, ge=0),
           casos: CasosUsoArtistas = Depends(casos_artistas)):
    return [ArtistaSalida.desde(a) for a in casos.listar(genero, q, limite, desplazamiento)]


@router.post("", response_model=ArtistaSalida, status_code=status.HTTP_201_CREATED,
             summary="Crear artista", responses={409: {"model": Error, "description": "Nombre repetido"}})
def crear(datos: ArtistaEntrada, casos: CasosUsoArtistas = Depends(casos_artistas)):
    return ArtistaSalida.desde(casos.crear(**datos.model_dump()))


@router.get("/{artista_id}", response_model=ArtistaSalida, summary="Ver artista", responses=ERR404)
def obtener(artista_id: int, casos: CasosUsoArtistas = Depends(casos_artistas)):
    return ArtistaSalida.desde(casos.obtener(artista_id))


@router.put("/{artista_id}", response_model=ArtistaSalida, summary="Actualizar artista", responses=ERR404)
def actualizar(artista_id: int, datos: ArtistaEntrada, casos: CasosUsoArtistas = Depends(casos_artistas)):
    return ArtistaSalida.desde(casos.actualizar(artista_id, **datos.model_dump()))


@router.delete("/{artista_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Eliminar artista",
               responses={**ERR404, 409: {"model": Error, "description": "Tiene canciones"}})
def eliminar(artista_id: int, casos: CasosUsoArtistas = Depends(casos_artistas)):
    casos.eliminar(artista_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/{artista_id}/canciones", response_model=list[CancionResumen],
            summary="Canciones de un artista", responses=ERR404)
def canciones_del_artista(artista_id: int, limite: int = Query(50, ge=1, le=100),
                          desplazamiento: int = Query(0, ge=0),
                          casos: CasosUsoCanciones = Depends(casos_canciones)):
    return [CancionResumen.desde(c) for c in casos.listar(artista_id, None, limite, desplazamiento)]


# ---------------------------------------------------------------- imagen
@router.get("/{artista_id}/imagen", summary="Imagen del artista (o avatar con iniciales)",
            responses={200: {"content": {"image/png": {}, "image/jpeg": {}, "image/webp": {},
                                         "image/svg+xml": {}}}, **ERR404})
def ver_imagen(artista_id: int, casos: CasosUsoArtistas = Depends(casos_artistas)):
    imagen = casos.obtener_imagen(artista_id)
    if imagen is None:
        return Response(avatar_svg(casos.obtener(artista_id)), media_type="image/svg+xml")
    contenido, tipo = imagen
    return Response(contenido, media_type=tipo, headers={"X-Content-Type-Options": "nosniff"})


@router.put("/{artista_id}/imagen", response_model=ArtistaSalida, summary="Subir o cambiar la imagen",
            description="PNG, JPG o WEBP de máximo 2 MB. Se valida el contenido real del archivo. "
                        "En `credito` escriba el autor y la licencia de la foto.",
            responses={**ERR404, 400: {"model": Error, "description": "Archivo inválido"}})
def subir_imagen(artista_id: int, archivo: UploadFile = File(...),
                 credito: str | None = Form(None, max_length=300,
                                            description="Ej.: Foto: Ana Pérez, CC BY-SA 4.0"),
                 casos: CasosUsoArtistas = Depends(casos_artistas)):
    contenido = archivo.file.read(MAX_BYTES_IMAGEN + 1)  # se lee 1 byte de más para detectar exceso
    return ArtistaSalida.desde(casos.cambiar_imagen(artista_id, contenido, credito))


@router.delete("/{artista_id}/imagen", response_model=ArtistaSalida, summary="Quitar la imagen",
               responses=ERR404)
def quitar_imagen(artista_id: int, casos: CasosUsoArtistas = Depends(casos_artistas)):
    return ArtistaSalida.desde(casos.quitar_imagen(artista_id))
