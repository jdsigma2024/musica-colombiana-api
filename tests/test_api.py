"""Pruebas de la API HTTP (adaptador de entrada) con el cliente de pruebas de FastAPI."""
import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import crear_app  # noqa: E402
from tests.fakes import PNG_MINIMO  # noqa: E402


@pytest.fixture
def cliente(tmp_path):
    return TestClient(crear_app(str(tmp_path / "api.db"), str(tmp_path / "imagenes")))


def test_documentacion(cliente):
    assert cliente.get("/openapi.json").status_code == 200
    assert cliente.get("/", follow_redirects=False).status_code in (302, 307)


def test_listar_y_filtrar(cliente):
    r = cliente.get("/artistas", params={"genero": "regueton", "limite": 100})
    assert r.status_code == 200
    assert {"J Balvin", "Karol G", "Maluma", "Feid"} <= {a["nombre_artistico"] for a in r.json()}
    populares = cliente.get("/artistas", params={"genero": "popular", "limite": 100}).json()
    assert "Jhonny Rivera" in {a["nombre_artistico"] for a in populares}
    assert cliente.get("/artistas", params={"genero": "tango"}).status_code == 422


def test_crud_artista(cliente):
    datos = {"nombre_artistico": "Los Juglares de UNIMINUTO", "genero": "vallenato", "ciudad_origen": "Valledupar"}
    r = cliente.post("/artistas", json=datos)
    assert r.status_code == 201
    artista = r.json()
    assert artista["imagen_url"] == f"/artistas/{artista['id']}/imagen" and not artista["tiene_imagen"]
    assert cliente.post("/artistas", json=datos).status_code == 409
    r = cliente.put(f"/artistas/{artista['id']}", json={**datos, "anio_nacimiento": 1990})
    assert r.json()["anio_nacimiento"] == 1990
    assert cliente.delete(f"/artistas/{artista['id']}").status_code == 204
    assert cliente.get(f"/artistas/{artista['id']}").status_code == 404


def test_no_eliminar_artista_con_canciones(cliente):
    karol = cliente.get("/artistas", params={"q": "Karol"}).json()[0]
    r = cliente.delete(f"/artistas/{karol['id']}")
    assert r.status_code == 409 and "canciones" in r.json()["detail"]


def test_crud_cancion_y_letra(cliente):
    feid = cliente.get("/artistas", params={"q": "Feid"}).json()[0]
    r = cliente.post("/canciones", json={"titulo": "Canción de prueba", "artista_id": feid["id"],
                                         "letra": "Letra original escrita para la clase"})
    assert r.status_code == 201
    cancion = r.json()
    assert cancion["artista"] == "Feid" and cancion["tiene_letra"]
    assert cliente.get(f"/canciones/{cancion['id']}/letra").json()["letra"].startswith("Letra original")
    assert cliente.post("/canciones", json={"titulo": "X", "artista_id": 999}).status_code == 400
    assert cliente.delete(f"/canciones/{cancion['id']}").status_code == 204


def test_cancion_sin_letra_da_404(cliente):
    tusa = cliente.get("/canciones", params={"q": "Tusa"}).json()[0]
    assert cliente.get(f"/canciones/{tusa['id']}/letra").status_code == 404


def test_imagen_avatar_y_subida(cliente):
    maluma = cliente.get("/artistas", params={"q": "Maluma"}).json()[0]
    r = cliente.get(maluma["imagen_url"])
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/svg+xml")
    r = cliente.put(maluma["imagen_url"], files={"archivo": ("foto.png", PNG_MINIMO, "image/png")},
                    data={"credito": "Foto: Estudiante UNIMINUTO, CC BY 4.0"})
    assert r.status_code == 200 and r.json()["tiene_imagen"]
    assert r.json()["credito_imagen"] == "Foto: Estudiante UNIMINUTO, CC BY 4.0"
    r = cliente.get(maluma["imagen_url"])
    assert r.headers["content-type"] == "image/png" and r.content == PNG_MINIMO


def test_imagen_falsa_se_rechaza(cliente):
    feid = cliente.get("/artistas", params={"q": "Feid"}).json()[0]
    r = cliente.put(feid["imagen_url"], files={"archivo": ("foto.png", b"<?php ?>", "image/png")})
    assert r.status_code == 400


def test_cors_configurado(tmp_path, monkeypatch):
    monkeypatch.setenv("MUSICA_CORS", "http://localhost:3000, https://ejemplo.edu.co")
    app = crear_app(str(tmp_path / "c.db"), str(tmp_path / "img"))
    opciones = [m.kwargs if hasattr(m, "kwargs") else m[1] for m in app.user_middleware] \
        if hasattr(app, "user_middleware") else [k for _, k in app.middleware]
    assert opciones[0]["allow_origins"] == ["http://localhost:3000", "https://ejemplo.edu.co"]


def test_cors_por_defecto_acepta_cualquier_puerto_local(tmp_path, monkeypatch):
    import re
    from app.main import ORIGENES_LOCALES
    monkeypatch.delenv("MUSICA_CORS", raising=False)
    app = crear_app(str(tmp_path / "d.db"), str(tmp_path / "img"))
    opciones = [m.kwargs if hasattr(m, "kwargs") else m[1] for m in app.user_middleware] \
        if hasattr(app, "user_middleware") else [k for _, k in app.middleware]
    assert opciones[0]["allow_origin_regex"] == ORIGENES_LOCALES
    for origen in ("http://127.0.0.1:5500", "http://127.0.0.1:5501", "http://localhost:3000"):
        assert re.fullmatch(ORIGENES_LOCALES, origen)
    for origen in ("https://sitio-malicioso.com", "http://127.0.0.1.evil.com", "null"):
        assert not re.fullmatch(ORIGENES_LOCALES, origen)
