"""Cargador masivo de fotos: un SEGUNDO adaptador de entrada (línea de comandos).

Usa los mismos casos de uso que la API REST: es la prueba de que en la arquitectura
hexagonal el núcleo no depende de HTTP.

Uso:
    python -m app.cargar_fotos fotos/
    python -m app.cargar_fotos fotos/ --creditos fotos/creditos.csv

Cada archivo se nombra con el "slug" del artista (minúsculas, sin tildes, guiones):
    carlos-vives.jpg   karol-g.png   jorge-celedon.webp   beele.jpg

creditos.csv (opcional) tiene dos columnas, archivo y credito:
    archivo,credito
    carlos-vives.jpg,"Foto: Nombre del autor, CC BY-SA 4.0, Wikimedia Commons"

Use solo fotos que tenga derecho a usar: propias, con permiso o con licencia libre
(por ejemplo Creative Commons), y registre siempre el autor y la licencia.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from pathlib import Path

from app.contenedor import Contenedor
from app.dominio.errores import ErrorDominio
from app.infraestructura.semilla import sembrar

EXTENSIONES = {".jpg", ".jpeg", ".png", ".webp"}


def leer_creditos(ruta: Path | None) -> dict[str, str]:
    if ruta is None:
        return {}
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        return {fila["archivo"].strip(): fila["credito"].strip()
                for fila in csv.DictReader(archivo) if fila.get("archivo")}


def cargar(contenedor: Contenedor, carpeta: Path, creditos: dict[str, str]) -> dict[str, list[str]]:
    por_slug = {a.slug: a for a in contenedor.artistas.listar(limite=10_000)}
    resultado = {"cargadas": [], "sin_artista": [], "rechazadas": []}
    for archivo in sorted(carpeta.iterdir()):
        if archivo.suffix.lower() not in EXTENSIONES:
            continue
        artista = por_slug.get(archivo.stem.lower())
        if artista is None:
            resultado["sin_artista"].append(archivo.name)
            continue
        try:
            contenedor.artistas.cambiar_imagen(artista.id, archivo.read_bytes(), creditos.get(archivo.name))
            resultado["cargadas"].append(f"{archivo.name} -> {artista.nombre_artistico}")
        except ErrorDominio as error:
            resultado["rechazadas"].append(f"{archivo.name}: {error}")
    return resultado


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Carga fotos de artistas desde una carpeta.")
    parser.add_argument("carpeta", type=Path, nargs="?")
    parser.add_argument("--creditos", type=Path, help="CSV con columnas archivo,credito")
    parser.add_argument("--listar-nombres", action="store_true",
                        help="Muestra el nombre de archivo esperado para cada artista y termina")
    args = parser.parse_args(argv)

    contenedor = Contenedor(os.environ.get("MUSICA_BD", "musica.db"),
                            os.environ.get("MUSICA_IMAGENES", "imagenes"))
    sembrar(contenedor.artistas, contenedor.canciones)

    if args.listar_nombres:
        for a in contenedor.artistas.listar(limite=10_000):
            print(f"{a.slug}.jpg\t{a.nombre_artistico}")
        return 0

    if args.carpeta is None or not args.carpeta.is_dir():
        print(f"No existe la carpeta {args.carpeta}", file=sys.stderr)
        return 1
    r = cargar(contenedor, args.carpeta, leer_creditos(args.creditos))
    for titulo, clave in (("Cargadas", "cargadas"), ("Sin artista con ese nombre", "sin_artista"),
                          ("Rechazadas", "rechazadas")):
        print(f"\n{titulo}: {len(r[clave])}")
        for linea in r[clave]:
            print(f"  {linea}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
