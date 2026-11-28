"""Avatar SVG con las iniciales del artista, para cuando no tiene imagen."""
from __future__ import annotations

from html import escape

from app.dominio.modelos import Artista, Genero

COLORES = {
    Genero.VALLENATO: ("#FFC72C", "#041C75"),   # amarillo y azul
    Genero.REGUETON: ("#7C3AED", "#FFFFFF"),    # morado y blanco
    Genero.POPULAR: ("#9F1239", "#FFFFFF"),     # vinotinto y blanco
    Genero.CUMBIA: ("#C2410C", "#FFFFFF"),
    Genero.CHAMPETA: ("#0F766E", "#FFFFFF"),
    Genero.SALSA: ("#B42318", "#FFFFFF"),
}


def avatar_svg(artista: Artista) -> str:
    fondo, texto = COLORES.get(artista.genero, ("#374151", "#FFFFFF"))
    iniciales = escape(artista.iniciales)  # se escapa: el nombre lo escribió un usuario
    etiqueta = escape(artista.nombre_artistico)
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="400" viewBox="0 0 400 400" '
        f'role="img" aria-label="{etiqueta}">'
        f'<rect width="400" height="400" fill="{fondo}"/>'
        f'<text x="200" y="200" dy=".35em" text-anchor="middle" font-family="Arial, sans-serif" '
        f'font-size="150" font-weight="bold" fill="{texto}">{iniciales}</text></svg>'
    )
