"""Pruebas de los adaptadores reales (SQLite y disco) con la semilla."""
import pytest

from app.contenedor import Contenedor
from app.dominio.errores import Conflicto
from app.dominio.modelos import Genero
from app.infraestructura.imagenes.almacen_local import AlmacenImagenesLocal
from app.infraestructura.semilla import ARTISTAS, sembrar
from tests.fakes import PNG_MINIMO


@pytest.fixture
def contenedor(tmp_path):
    c = Contenedor(tmp_path / "prueba.db", tmp_path / "imagenes")
    sembrar(c.artistas, c.canciones)
    return c


def test_semilla_se_carga_una_sola_vez(contenedor):
    assert len(contenedor.artistas.listar(limite=100)) == len(ARTISTAS)
    assert sembrar(contenedor.artistas, contenedor.canciones) == 0


def test_semilla_sin_letras_ni_imagenes(contenedor):
    assert all(not c.tiene_letra for c in contenedor.canciones.listar(limite=100))
    assert all(a.imagen is None for a in contenedor.artistas.listar(limite=100))


def test_filtros(contenedor):
    vallenato = contenedor.artistas.listar(genero=Genero.VALLENATO, limite=100)
    assert vallenato and all(a.genero is Genero.VALLENATO for a in vallenato)
    assert [a.nombre_artistico for a in contenedor.artistas.listar(texto="karol")] == ["Karol G"]
    karol = contenedor.artistas.listar(texto="karol")[0]
    assert {c.titulo for c in contenedor.canciones.listar(artista_id=karol.id)} == {"Tusa", "Bichota", "Provenza"}


def test_busqueda_con_comodines_y_comillas_no_rompe(contenedor):
    assert contenedor.artistas.listar(texto="%") == []
    assert contenedor.artistas.listar(texto="' OR 1=1 --") == []


def test_nombre_unico_sin_importar_mayusculas(contenedor):
    with pytest.raises(Conflicto):
        contenedor.artistas.crear(nombre_artistico="CARLOS VIVES", genero="vallenato")


def test_crud_cancion_y_join_con_artista(contenedor):
    feid = contenedor.artistas.listar(texto="Feid")[0]
    c = contenedor.canciones.crear(titulo="Prueba", artista_id=feid.id, letra="Letra de ejemplo")
    assert c.nombre_artista == "Feid" and c.tiene_letra
    c = contenedor.canciones.actualizar(c.id, titulo="Prueba 2", artista_id=feid.id, letra=None)
    assert c.titulo == "Prueba 2" and not c.tiene_letra
    contenedor.canciones.eliminar(c.id)


def test_imagen_en_disco(contenedor, tmp_path):
    maluma = contenedor.artistas.listar(texto="Maluma")[0]
    a = contenedor.artistas.cambiar_imagen(maluma.id, PNG_MINIMO)
    assert (tmp_path / "imagenes" / a.imagen).read_bytes() == PNG_MINIMO


@pytest.mark.parametrize("nombre", ["../secreto.png", "a/b.png", "x.php", ".png", "C:\\x.png"])
def test_almacen_rechaza_rutas_peligrosas(tmp_path, nombre):
    almacen = AlmacenImagenesLocal(tmp_path)
    with pytest.raises(ValueError):
        almacen.guardar(nombre, b"x")


def test_cincuenta_artistas_por_genero(contenedor):
    from collections import Counter
    conteo = Counter(a.genero for a in contenedor.artistas.listar(limite=100))
    assert sum(conteo.values()) == 50
    assert conteo[Genero.VALLENATO] == 18 and conteo[Genero.REGUETON] == 16 and conteo[Genero.POPULAR] == 16


def test_slugs_unicos(contenedor):
    slugs = [a.slug for a in contenedor.artistas.listar(limite=100)]
    assert len(slugs) == len(set(slugs))


def test_semilla_agrega_los_que_faltan(contenedor):
    ivan = contenedor.artistas.listar(texto="Villazón")[0]  # no tiene canciones
    contenedor.artistas.eliminar(ivan.id)
    assert sembrar(contenedor.artistas, contenedor.canciones) == 1


def test_migracion_agrega_columna_credito(tmp_path):
    import sqlite3
    ruta = tmp_path / "vieja.db"
    con = sqlite3.connect(ruta)
    con.execute("CREATE TABLE artistas (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre_artistico TEXT NOT NULL UNIQUE,"
                " nombre_real TEXT, genero TEXT NOT NULL, ciudad_origen TEXT, anio_nacimiento INTEGER,"
                " biografia TEXT NOT NULL DEFAULT '', imagen TEXT)")
    con.execute("INSERT INTO artistas (nombre_artistico, genero) VALUES ('Carlos Vives', 'vallenato')")
    con.commit(); con.close()
    c = Contenedor(ruta, tmp_path / "img")
    assert c.artistas.obtener(1).credito_imagen is None
    assert sembrar(c.artistas, c.canciones) == 49  # Carlos Vives ya estaba


def test_cargador_masivo_de_fotos(contenedor, tmp_path):
    from app.cargar_fotos import cargar, leer_creditos
    fotos = tmp_path / "fotos"
    fotos.mkdir()
    (fotos / "karol-g.png").write_bytes(PNG_MINIMO)
    (fotos / "jorge-celedon.png").write_bytes(PNG_MINIMO)
    (fotos / "artista-inexistente.png").write_bytes(PNG_MINIMO)
    (fotos / "feid.jpg").write_bytes(b"esto no es una imagen")
    (fotos / "notas.txt").write_text("se ignora")
    (fotos / "creditos.csv").write_text('archivo,credito\nkarol-g.png,"Foto: Autor, CC BY 4.0"\n', encoding="utf-8")
    r = cargar(contenedor, fotos, leer_creditos(fotos / "creditos.csv"))
    assert len(r["cargadas"]) == 2
    assert r["sin_artista"] == ["artista-inexistente.png"]
    assert r["rechazadas"][0].startswith("feid.jpg")
    karol = contenedor.artistas.listar(texto="Karol")[0]
    assert karol.imagen and karol.credito_imagen == "Foto: Autor, CC BY 4.0"
