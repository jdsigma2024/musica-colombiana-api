"""Pruebas de los casos de uso con adaptadores falsos en memoria."""
import pytest

from app.aplicacion.casos_uso.artistas import CasosUsoArtistas
from app.aplicacion.casos_uso.canciones import CasosUsoCanciones
from app.dominio.errores import Conflicto, DatosInvalidos, NoEncontrado
from tests.fakes import PNG_MINIMO, ArtistasEnMemoria, CancionesEnMemoria, ImagenesEnMemoria


@pytest.fixture
def sistema():
    artistas, canciones, imagenes = ArtistasEnMemoria(), CancionesEnMemoria(), ImagenesEnMemoria()
    return (CasosUsoArtistas(artistas, canciones, imagenes),
            CasosUsoCanciones(canciones, artistas), imagenes)


def test_crud_artista(sistema):
    artistas, _, _ = sistema
    a = artistas.crear(nombre_artistico="Silvestre Dangond", genero="vallenato")
    assert artistas.obtener(a.id).nombre_artistico == "Silvestre Dangond"
    artistas.actualizar(a.id, nombre_artistico="Silvestre", genero="vallenato")
    assert artistas.obtener(a.id).nombre_artistico == "Silvestre"
    artistas.eliminar(a.id)
    with pytest.raises(NoEncontrado):
        artistas.obtener(a.id)


def test_nombre_artistico_unico(sistema):
    artistas, _, _ = sistema
    artistas.crear(nombre_artistico="Maluma", genero="regueton")
    with pytest.raises(Conflicto):
        artistas.crear(nombre_artistico="maluma", genero="regueton")


def test_no_se_elimina_artista_con_canciones(sistema):
    artistas, canciones, _ = sistema
    a = artistas.crear(nombre_artistico="J Balvin", genero="regueton")
    canciones.crear(titulo="Ginza", artista_id=a.id)
    with pytest.raises(Conflicto, match="canciones"):
        artistas.eliminar(a.id)


def test_cancion_requiere_artista_existente(sistema):
    _, canciones, _ = sistema
    with pytest.raises(DatosInvalidos, match="no existe"):
        canciones.crear(titulo="Huérfana", artista_id=99)


def test_letra(sistema):
    artistas, canciones, _ = sistema
    a = artistas.crear(nombre_artistico="Artista de prueba", genero="vallenato")
    sin = canciones.crear(titulo="Sin letra", artista_id=a.id)
    con = canciones.crear(titulo="Con letra", artista_id=a.id, letra="Letra original de ejemplo")
    assert canciones.obtener_letra(con.id).letra == "Letra original de ejemplo"
    with pytest.raises(NoEncontrado):
        canciones.obtener_letra(sin.id)


def test_imagen_valida_reemplaza_la_anterior(sistema):
    artistas, _, imagenes = sistema
    a = artistas.crear(nombre_artistico="Feid", genero="regueton")
    a = artistas.cambiar_imagen(a.id, PNG_MINIMO)
    primera = a.imagen
    assert primera.endswith(".png") and primera in imagenes.archivos
    a = artistas.cambiar_imagen(a.id, PNG_MINIMO)
    assert primera not in imagenes.archivos  # la anterior se borró
    contenido, tipo = artistas.obtener_imagen(a.id)
    assert contenido == PNG_MINIMO and tipo == "image/png"


@pytest.mark.parametrize("contenido, mensaje", [
    (b"", "vacío"),
    (b"<?php echo 'hola'; ?>", "Formato"),
    (b"GIF89a....", "Formato"),
    (b"\x89PNG\r\n\x1a\n" + b"0" * (2 * 1024 * 1024), "2 MB"),
])
def test_imagen_invalida(sistema, contenido, mensaje):
    artistas, _, _ = sistema
    a = artistas.crear(nombre_artistico="Karol G", genero="regueton")
    with pytest.raises(DatosInvalidos, match=mensaje):
        artistas.cambiar_imagen(a.id, contenido)


def test_eliminar_artista_borra_su_imagen(sistema):
    artistas, _, imagenes = sistema
    a = artistas.crear(nombre_artistico="Jorge Celedón", genero="vallenato")
    a = artistas.cambiar_imagen(a.id, PNG_MINIMO)
    artistas.eliminar(a.id)
    assert imagenes.archivos == {}
