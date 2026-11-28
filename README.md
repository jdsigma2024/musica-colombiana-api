# Uniminuto 2026 -  Música Colombiana API
## Profesor: José Sánchez

API REST con **FastAPI** y **SQLite** sobre **50 artistas colombianos** de **vallenato**, **reguetón** y
**música popular** (el despecho de Jhonny Rivera, Darío Gómez o Jessi Uribe),
sus **canciones**, **letras** e **imágenes**, construida con **arquitectura hexagonal**
(puertos y adaptadores). Proyecto académico · UNIMINUTO.

## 1. Instalación y ejecución

```bash
python -m venv venv
# Windows: venv\Scripts\activate      Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Abra **http://127.0.0.1:8000/docs** (Swagger UI) para probar todos los servicios desde el navegador.
La primera vez se crea `musica.db` con 50 artistas (18 de vallenato, 16 de reguetón y 16 de música
popular) y 66 canciones, y la carpeta `imagenes/`. Si ya tenía una base de la versión anterior, al
arrancar se agregan los artistas que falten y la columna nueva `credito_imagen`, sin borrar nada.

Variables de entorno opcionales: `MUSICA_BD` (ruta de la base), `MUSICA_IMAGENES` (carpeta de imágenes)
y `MUSICA_CORS` (sitios web autorizados a consultar la API desde el navegador).

**CORS:** por defecto la API acepta peticiones de cualquier página servida en `localhost` o `127.0.0.1`,
en cualquier puerto (Live Server 5500 o 5501, Vite 5173, `python -m http.server`, Live Preview 3000...).
Al publicarla, fije la lista exacta de sitios: `MUSICA_CORS="https://mi-sitio.com" uvicorn app.main:app`.
Abrir el HTML con doble clic (`file://`) no funciona: use un servidor local.

## 2. Arquitectura hexagonal

![Arquitectura](docs/arquitectura.png)

La idea central: **el dominio y los casos de uso no dependen de nada externo**. FastAPI, SQLite y el
disco son *detalles* que se conectan por los bordes a través de **puertos** (interfaces).

```
app/
├── dominio/                    CENTRO: entidades y reglas. Solo Python, sin librerías.
│   ├── modelos.py              Artista, Cancion, Genero (validaciones del negocio)
│   └── errores.py              DatosInvalidos, NoEncontrado, Conflicto
├── aplicacion/
│   ├── puertos/salida.py       Interfaces que la aplicación NECESITA (repositorios, almacén)
│   └── casos_uso/              Puerto de ENTRADA: lo que la aplicación OFRECE
│       ├── artistas.py         CRUD, nombre único, imagen validada, no borrar con canciones
│       └── canciones.py        CRUD, el artista debe existir, letra
├── infraestructura/            Adaptadores de SALIDA
│   ├── sqlite/                 Repositorios con sqlite3 (consultas parametrizadas)
│   ├── imagenes/               Almacén de imágenes en disco (protegido contra path traversal)
│   └── semilla.py              Datos iniciales
├── api/                        Adaptador de ENTRADA (FastAPI)
│   ├── esquemas.py             DTO de Pydantic: el contrato HTTP
│   ├── rutas_artistas.py       Endpoints de artistas e imágenes
│   ├── rutas_canciones.py      Endpoints de canciones y letras
│   ├── dependencias.py         Inyección de casos de uso y traducción de errores a HTTP
│   └── avatar.py               Avatar SVG con iniciales
├── cargar_fotos.py             Adaptador de entrada por línea de comandos (carga masiva de fotos)
├── contenedor.py               Raíz de composición: el único lugar que conecta puertos y adaptadores
└── main.py                     Crea la aplicación FastAPI
```

**Regla de dependencias:** las flechas apuntan hacia adentro. `api` e `infraestructura` conocen a
`aplicacion` y `dominio`; nunca al revés. Por eso:

- Cambiar SQLite por PostgreSQL = escribir otro adaptador que implemente `RepositorioArtistas` y
  cambiar una línea en `contenedor.py`. El dominio y los casos de uso no se tocan.
- Los casos de uso se prueban con repositorios **en memoria** (`tests/fakes.py`), sin base de datos
  ni servidor.

## 3. Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| GET | `/artistas?genero=&q=&limite=&desplazamiento=` | Listar y filtrar artistas |
| POST | `/artistas` | Crear artista |
| GET | `/artistas/{id}` | Ver artista |
| PUT | `/artistas/{id}` | Actualizar artista |
| DELETE | `/artistas/{id}` | Eliminar artista (409 si tiene canciones) |
| GET | `/artistas/{id}/canciones` | Canciones del artista |
| GET | `/artistas/{id}/imagen` | Imagen del artista, o avatar SVG con iniciales |
| PUT | `/artistas/{id}/imagen` | Subir o cambiar la imagen (PNG, JPG o WEBP, máx. 2 MB) |
| DELETE | `/artistas/{id}/imagen` | Quitar la imagen |
| GET | `/canciones?artista_id=&q=&limite=&desplazamiento=` | Listar y buscar canciones |
| POST | `/canciones` | Crear canción (con letra opcional) |
| GET | `/canciones/{id}` | Ver canción con su letra |
| PUT | `/canciones/{id}` | Actualizar canción |
| DELETE | `/canciones/{id}` | Eliminar canción |
| GET | `/canciones/{id}/letra` | Solo la letra (404 si no tiene) |

Géneros disponibles: `vallenato`, `regueton`, `popular`, `cumbia`, `champeta`, `salsa`.

Subir una imagen con curl, con su crédito:

```bash
curl -X PUT http://127.0.0.1:8000/artistas/1/imagen -F "archivo=@foto.jpg" \
     -F "credito=Foto: Nombre del autor, CC BY-SA 4.0"
```

## 4. Cargar las fotos de todos los artistas de una vez

1. Reúna las fotos en una carpeta, por ejemplo `fotos/`. Nombre cada archivo con el *slug* del artista:
   minúsculas, sin tildes y con guiones (`carlos-vives.jpg`, `karol-g.png`, `jorge-celedon.webp`).
   La lista completa de nombres está en `docs/nombres_de_fotos.txt`, o se genera con:
   ```bash
   python -m app.cargar_fotos --listar-nombres
   ```
2. (Opcional) Cree `fotos/creditos.csv` con el autor y la licencia de cada foto:
   ```csv
   archivo,credito
   carlos-vives.jpg,"Foto: Nombre del autor, CC BY-SA 4.0, Wikimedia Commons"
   ```
3. Ejecute:
   ```bash
   python -m app.cargar_fotos fotos/ --creditos fotos/creditos.csv
   ```
   El comando informa qué fotos cargó, cuáles no coinciden con ningún artista y cuáles rechazó
   (formato no permitido o más de 2 MB).

Este comando es un **segundo adaptador de entrada**: usa los mismos casos de uso que la API REST,
sin pasar por HTTP. Es un buen ejemplo de por qué el núcleo de una arquitectura hexagonal no
depende de FastAPI.

## 5. Letras, fotos y datos

- Los datos iniciales traen artistas y canciones **reales**, pero **sin letras ni fotografías**:
  las letras de estas canciones y las fotos de los artistas tienen derechos de autor.
- Agregue letras solo si tiene derecho a usarlas: letras propias, con licencia o de dominio público.
  Para practicar, escriba letras de ejemplo propias.
- Use fotos propias, con permiso o con licencia libre (por ejemplo Creative Commons) y registre el
  autor y la licencia en `credito_imagen`. Muchas fotos de Wikimedia Commons sirven, pero cada una
  tiene su propia licencia: revísela antes de usarla.
- Los datos de los artistas se tomaron de fuentes públicas. Cuando un dato no estaba confirmado
  (año de nacimiento, ciudad, nombre real) se dejó vacío en lugar de inventarlo: completarlo con
  fuentes es un buen ejercicio para los estudiantes.
- Sin imagen, la API muestra un avatar con las iniciales del artista.

## 6. Seguridad incluida

- **Consultas parametrizadas** en SQLite: sin inyección SQL. Las búsquedas escapan los comodines `%` y `_`.
- **Imágenes validadas por su contenido** (firma del archivo), no por el nombre ni el `Content-Type`
  que envía el cliente. Tamaño máximo de 2 MB.
- **Nombres de archivo generados por el servidor** y almacén protegido contra *path traversal*.
- **Avatar SVG con el texto escapado**: un nombre con `<script>` no se ejecuta.

## 7. Pruebas

```bash
pytest -v
```

| Archivo | Qué prueba | Necesita |
|---|---|---|
| `tests/test_dominio.py` | Reglas de las entidades | Solo Python |
| `tests/test_casos_uso.py` | Casos de uso con adaptadores en memoria | Solo Python |
| `tests/test_sqlite.py` | Adaptadores reales: SQLite, disco, semilla, migración y cargador de fotos | Solo Python |
| `tests/test_api.py` | Endpoints HTTP con `TestClient` | FastAPI y httpx |

## 8. Ejercicios sugeridos

1. Agregue el campo `album` a `Cancion`: ¿qué capas cambian y cuáles no?
2. Escriba un adaptador `RepositorioArtistasJSON` que guarde en un archivo JSON y cámbielo en `contenedor.py`.
3. Agregue el género `porro` o `bullerengue` y un artista de ese género.
4. Cree una CLI (`python -m app.cli listar`) que use los mismos casos de uso: un segundo adaptador de entrada.
5. Agregue paginación con el total de resultados en la cabecera `X-Total-Count`.
6. Complete con fuentes los datos vacíos (año, ciudad, nombre real) de 5 artistas usando `PUT /artistas/{id}`.
