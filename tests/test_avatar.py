"""El avatar escapa el nombre: un texto malicioso no se convierte en código."""
from app.api.avatar import avatar_svg
from app.dominio.modelos import Artista


def test_avatar_escapa_html():
    svg = avatar_svg(Artista(nombre_artistico='<script>alert(1)</script> "X"', genero="salsa"))
    assert "<script>" not in svg and "&lt;script&gt;" in svg


def test_avatar_iniciales_y_color_por_genero():
    svg = avatar_svg(Artista(nombre_artistico="Karol G", genero="regueton"))
    assert ">KG<" in svg and "#7C3AED" in svg
