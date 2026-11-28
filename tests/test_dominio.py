"""Pruebas del dominio: Python puro, sin base de datos ni FastAPI."""
import pytest

from app.dominio.errores import DatosInvalidos
from app.dominio.modelos import Artista, Cancion, Genero


def test_artista_valido_normaliza_textos():
    a = Artista(nombre_artistico="  Karol G ", genero="regueton", ciudad_origen=" Medellín ")
    assert a.nombre_artistico == "Karol G"
    assert a.genero is Genero.REGUETON
    assert a.ciudad_origen == "Medellín"
    assert a.iniciales == "KG"


@pytest.mark.parametrize("datos, mensaje", [
    ({"nombre_artistico": "", "genero": "vallenato"}, "obligatorio"),
    ({"nombre_artistico": "X", "genero": "tango"}, "Género inválido"),
    ({"nombre_artistico": "X", "genero": "vallenato", "anio_nacimiento": 1800}, "entre"),
    ({"nombre_artistico": "X" * 101, "genero": "vallenato"}, "máximo"),
])
def test_artista_invalido(datos, mensaje):
    with pytest.raises(DatosInvalidos, match=mensaje):
        Artista(**datos)


def test_cancion_letra_vacia_se_guarda_como_none():
    c = Cancion(titulo="Prueba", artista_id=1, letra="   ")
    assert c.letra is None and not c.tiene_letra


def test_cancion_letra_demasiado_larga():
    with pytest.raises(DatosInvalidos, match="letra"):
        Cancion(titulo="Prueba", artista_id=1, letra="a" * 10_001)


def test_actualizar_vuelve_a_validar():
    a = Artista(nombre_artistico="Feid", genero="regueton")
    with pytest.raises(DatosInvalidos):
        a.actualizar(nombre_artistico="")


@pytest.mark.parametrize("nombre, slug", [
    ("Jorge Celedón", "jorge-celedon"), ("Beéle", "beele"), ("Binomio de Oro de América", "binomio-de-oro-de-america"),
    ("Pa' que volver", "pa-que-volver"),
])
def test_slug(nombre, slug):
    assert Artista(nombre_artistico=nombre, genero="popular").slug == slug
