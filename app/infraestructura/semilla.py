"""Datos iniciales: 50 artistas colombianos de vallenato, reguetón y música popular.

Criterio de los datos:
- Solo se incluye lo que se pudo verificar en fuentes públicas (prensa colombiana, Wikipedia).
  Cuando un dato no estaba claro (año de nacimiento, ciudad, nombre real) se dejó vacío (None)
  en lugar de inventarlo: los estudiantes pueden completarlo por la API.
- Las canciones se cargan SIN letra y los artistas SIN fotografía, por derechos de autor.
  Las fotos se suben con PUT /artistas/{id}/imagen o con el cargador masivo:
  python -m app.cargar_fotos <carpeta>
"""
from __future__ import annotations

from app.aplicacion.casos_uso.artistas import CasosUsoArtistas
from app.aplicacion.casos_uso.canciones import CasosUsoCanciones


def _a(nombre, genero, real=None, ciudad=None, anio=None, bio="", canciones=()):
    return {"nombre_artistico": nombre, "genero": genero, "nombre_real": real, "ciudad_origen": ciudad,
            "anio_nacimiento": anio, "biografia": bio, "canciones": list(canciones)}


def _c(titulo, anio=None, compositor=None):
    return {"titulo": titulo, "anio": anio, "compositor": compositor}


V, R, P = "vallenato", "regueton", "popular"

ARTISTAS = [
    # ------------------------------------------------------------------ VALLENATO (18)
    _a("Carlos Vives", V, "Carlos Alberto Vives Restrepo", "Santa Marta", 1961,
       "Cantante y compositor samario que llevó el vallenato a la escena internacional fusionándolo con pop y rock.",
       [_c("La gota fría", 1993, "Emiliano Zuleta Baquero"), _c("Fruta fresca", 1999), _c("La bicicleta", 2016),
        _c("La tierra del olvido")]),
    _a("Diomedes Díaz", V, None, "La Junta, La Guajira", 1957,
       "Conocido como «El Cacique de La Junta», uno de los cantantes más populares de la historia del vallenato. "
       "Falleció en 2013.",
       [_c("Sin medir distancias"), _c("Mi primera cana")]),
    _a("Silvestre Dangond", V, "Silvestre Francisco Dangond Corrales", "Urumita, La Guajira", 1980,
       "Una de las voces más populares del vallenato del siglo XXI.",
       [_c("La gringa"), _c("Materialista"), _c("Pierde conmigo la razón", 2018)]),
    _a("Jorge Celedón", V, None, "Villanueva, La Guajira", 1968,
       "Reconocido intérprete guajiro de vallenato.",
       [_c("Ay hombe")]),
    _a("Jorge Oñate", V, "Jorge Antonio Oñate González", "La Paz, Cesar", None,
       "«El Jilguero de América», una de las voces emblemáticas del vallenato. Falleció en 2021.",
       [_c("Ausencia", 1977), _c("El más fuerte", 1990, "Aurelio Núñez"),
        _c("No comprendí tu amor", 1990, "José Alfonso «Chiche» Maestre")]),
    _a("Peter Manjarrés", V, "Pedro Rafael Manjarrés Romero", "Valledupar", 1974,
       "Cantante vallenato ganador del Grammy Latino.",
       [_c("Me llevas al cielo")]),
    _a("Martín Elías", V, None, None, None,
       "Cantante vallenato, hijo de Diomedes Díaz. Falleció en 2017.", []),
    _a("Kaleth Morales", V, None, None, None,
       "Cantante y compositor que renovó el vallenato con un estilo juvenil. Falleció en 2005.",
       [_c("Vivo en el limbo"), _c("Aparentemente")]),
    _a("Binomio de Oro de América", V, None, "Valledupar", None,
       "Agrupación vallenata fundada por Rafael Orozco e Israel Romero.",
       [_c("Esa chica"), _c("Cualquier momento es preciso para amar")]),
    _a("Felipe Peláez", V, None, None, None,
       "Cantante vallenato con más de dos décadas de carrera.",
       [_c("Después de ti"), _c("Tu hombre soy yo"), _c("El amor más grande del planeta")]),
    _a("Jean Carlos Centeno", V, None, None, None,
       "Cantante de vallenato romántico, exvocalista del Binomio de Oro de América.",
       [_c("Te quiero igual que ayer")]),
    _a("Ana del Castillo", V, None, None, None,
       "Una de las cantantes de mayor proyección en la historia reciente del vallenato.",
       [_c("Apto 308", 2023), _c("Pa' que volver")]),
    _a("Elder Dayán Díaz", V, None, None, None,
       "Cantante vallenato, hijo de Diomedes Díaz, conocido como «El Cantor».",
       [_c("Modo avión")]),
    _a("Nelson Velásquez", V, None, None, None,
       "Cantante vallenato, voz de Los Inquietos del Vallenato en los años noventa.",
       [_c("Quiero saber de ti", 1996)]),
    _a("Mono Zabaleta", V, None, None, None, "Cantante vallenato.",
       [_c("El chacho de tus pretendientes")]),
    _a("Alejo Durán", V, None, "El Paso, Cesar", 1919,
       "Juglar vallenato, primer Rey del Festival de la Leyenda Vallenata. Falleció en 1989.",
       [_c("039")]),
    _a("Fabián Corrales", V, None, None, None, "Cantante vallenato.",
       [_c("Ni de aquí a la esquina")]),
    _a("Iván Villazón", V, None, None, None, "Cantante vallenato.", []),

    # ------------------------------------------------------------------ REGUETÓN Y URBANO (16)
    _a("J Balvin", R, "José Álvaro Osorio Balvín", "Medellín", 1985,
       "Figura clave en la expansión mundial del reguetón.",
       [_c("Ginza", 2015), _c("Mi gente", 2017)]),
    _a("Karol G", R, "Carolina Giraldo Navarro", "Medellín", 1991,
       "Cantante de reguetón y música urbana, conocida como «La Bichota».",
       [_c("Tusa", 2019), _c("Bichota", 2020), _c("Provenza", 2022)]),
    _a("Maluma", R, "Juan Luis Londoño Arias", "Medellín", 1994,
       "Cantante de reguetón y pop latino.",
       [_c("Felices los 4", 2017), _c("Hawái", 2020)]),
    _a("Feid", R, "Salomón Villada Hoyos", "Medellín", 1992,
       "Cantante y productor de música urbana, conocido como «Ferxxo».",
       [_c("Normal", 2022)]),
    _a("Blessd", R, "Stiven Mesa Londoño", "Medellín", None,
       "Parte de la nueva generación del reguetón paisa.",
       [_c("Medallo")]),
    _a("Ryan Castro", R, "Bryan Castro Sosa", "Medellín", 1994,
       "Parte de la nueva generación del reguetón paisa.",
       [_c("Jordan"), _c("El ritmo que nos une")]),
    _a("Reykon", R, None, None, None,
       "Uno de los pioneros del reguetón en Colombia.",
       [_c("Señorita", 2013)]),
    _a("Kevin Roldán", R, None, "Cali", None,
       "Reguetonero caleño, en la música desde los 13 años.",
       [_c("Salgamos"), _c("Si no te enamoras", 2015), _c("Una noche más")]),
    _a("Manuel Turizo", R, None, "Montería", 2000,
       "Cantante de música urbana.",
       [_c("Una lady como tú")]),
    _a("Andy Rivera", R, None, None, None,
       "Cantante de música urbana, hijo de Jhonny Rivera.", []),
    _a("Piso 21", R, None, "Medellín", None, "Agrupación de música urbana y pop.",
       [_c("Me llamas")]),
    _a("Lalo Ebratt", R, None, None, None, "Cantante de música urbana.",
       [_c("Mocca")]),
    _a("Beéle", R, None, "Barranquilla", None, "Cantante de música urbana y afrobeat.",
       [_c("Loco")]),
    _a("Greeicy", R, None, "Cali", None, "Cantante y actriz de pop urbano.",
       [_c("Amantes")]),
    _a("Mike Bahía", R, None, None, None, "Cantante de pop urbano.", []),
    _a("Pirlo", R, None, "Cali", None, "Cantante caleño de música urbana.", []),

    # ------------------------------------------------------------------ MÚSICA POPULAR (16)
    _a("Jhonny Rivera", P, "Jhon Jairo Rivera Valencia", "Pereira", None,
       "Uno de los grandes exponentes de la música popular, apodado «El caballero de la música popular».",
       [_c("Soy soltero"), _c("Mejor solito"), _c("El dolor de una partida")]),
    _a("Darío Gómez", P, "Darío de Jesús Gómez Zapata", "San Jerónimo, Antioquia", 1951,
       "«El Rey del Despecho», pionero de la música popular colombiana. Falleció en 2022.",
       [_c("Nadie es eterno", 1989, "Darío Gómez"), _c("Entre comillas")]),
    _a("Yeison Jiménez", P, "Yeison Orlando Jiménez Galeano", "Manzanares, Caldas", 1991,
       "Una de las figuras del auge de la música popular, que llevó el género a los estadios. "
       "Falleció en enero de 2026.",
       [_c("Aventurero"), _c("Vete"), _c("Se acabó")]),
    _a("Jessi Uribe", P, None, None, None, "Cantante de música popular.",
       [_c("Dulce pecado"), _c("OK"), _c("La culpa")]),
    _a("Paola Jara", P, "Paula Andrea Zapata Jaramillo", "Antioquia", None,
       "Cantante y actriz, una de las artistas más reconocidas de la música popular.",
       [_c("Murió el amor"), _c("Como si nada")]),
    _a("Pipe Bueno", P, None, "Cali", None,
       "Cantante de música popular; comenzó su carrera a los 16 años.",
       [_c("Perdón", 2026)]),
    _a("Arelys Henao", P, None, None, None,
       "Conocida como la «Reina de la Canción Popular».",
       [_c("Mujeres y despecho"), _c("Bala perdida", 2026)]),
    _a("Luis Alberto Posada", P, None, None, None, "Pionero de la música popular colombiana.", []),
    _a("El Charrito Negro", P, None, None, None, "Pionero de la música popular colombiana.", []),
    _a("Giovanny Ayala", P, None, "Villavicencio", None, "Cantante de música popular.", []),
    _a("Galy Galiano", P, None, None, None, "Referente de la música popular desde los años ochenta.", []),
    _a("Francy", P, None, None, None, "Cantante de música popular.", []),
    _a("Alzate", P, None, None, None, "Cantante de música popular.",
       [_c("La cagué", 2026)]),
    _a("Jhon Alex Castaño", P, None, None, None, "Cantante de música popular.", []),
    _a("Luis Alfonso", P, None, None, None, "Una de las voces jóvenes de la música popular.", []),
    _a("Fernando Burbano", P, None, None, None, "Cantante de música popular.", []),
]


def sembrar(artistas: CasosUsoArtistas, canciones: CasosUsoCanciones) -> int:
    """Agrega los artistas que falten (por nombre) con sus canciones. Devuelve cuántos agregó.

    Es seguro ejecutarla varias veces: no duplica ni modifica lo que ya existe.
    """
    existentes = {a.nombre_artistico.lower() for a in artistas.listar(limite=10_000)}
    creados = 0
    for datos in ARTISTAS:
        if datos["nombre_artistico"].lower() in existentes:
            continue
        datos = dict(datos)
        lista = datos.pop("canciones")
        artista = artistas.crear(**datos)
        for cancion in lista:
            canciones.crear(artista_id=artista.id, **cancion)
        creados += 1
    return creados
