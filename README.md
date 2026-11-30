# Middleware de registro de solicitudes (Django)

Proyecto Django `eafc_crud` (CRUD de cartas de EA FC) con un middleware que registra el **método HTTP**, la **URL** y la **fecha y hora** de cada solicitud que recibe el backend.

## Propósito

El middleware `RequestLoggingMiddleware` genera una entrada por cada solicitud, sin importar la ruta (incluidas las rutas inexistentes que responden 404). Sirve para auditar qué endpoints se consultan, con qué método y en qué momento. Después de registrar, deja que Django continúe y responda normalmente.

## Ubicación y configuración

- Código: `eafc_crud/request_logging.py` (clase `RequestLoggingMiddleware`).
- Se habilita en `eafc_crud/settings.py`, como primer elemento de `MIDDLEWARE`:

```python
MIDDLEWARE = [
    "eafc_crud.request_logging.RequestLoggingMiddleware",
    "django.middleware.security.SecurityMiddleware",
    # ... el resto sin cambios
]
```

Va primero para que también registre las solicitudes a rutas que no existen.

## Ejecución

Requisitos: Python 3.12 o superior y Django 6.0.

```bash
# (opcional) crear y activar un entorno virtual
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux / macOS

pip install django
python manage.py migrate       # la base db.sqlite3 ya incluye datos de ejemplo
python manage.py runserver
```

El servidor queda en `http://127.0.0.1:8000/`.

## Consulta de registros

Cada entrada se muestra en dos lugares:

1. **Consola del servidor** (la terminal donde corre `runserver`), con la etiqueta `[REQUEST_LOG]`.
2. **Archivo `request_log.txt`**, en la raíz del proyecto (junto a `manage.py`). Las solicitudes nuevas se agregan al final y se conservan las anteriores.

Formato (siempre el mismo orden):

```
[REQUEST_LOG] AAAA-MM-DD HH:MM:SS UTC | MÉTODO | URL
```

Ejemplo:

```
[REQUEST_LOG] 2026-11-30 03:15:42 UTC | GET | /
[REQUEST_LOG] 2026-11-30 03:16:10 UTC | POST | /agregar/
```

- **Zona horaria:** UTC (la configurada en `TIME_ZONE = "UTC"` de `settings.py`). Si tu hora local es UTC-8, una solicitud a las 7:15 PM aparece como 03:15 UTC del día siguiente.
- **URL:** incluye la ruta y, si existe, la query string (`/?q=demo`).

## Reproducción de las pruebas (Postman)

Con el servidor corriendo, envía cada solicitud en Postman y revisa después la consola o `request_log.txt`.

### Prueba 1. GET a una ruta existente

- Método y URL: `GET http://127.0.0.1:8000/`
- Resultado esperado: `200 OK` (lista de cartas) y una entrada `GET | /`.
- Capturas: `capturas/prueba1_postman.png` y `capturas/prueba1_log.png`

### Prueba 2. POST con datos válidos

La vista usa protección CSRF de Django, por lo que el POST necesita el token:

1. En Postman, haz un `GET http://127.0.0.1:8000/agregar/`. Postman guarda la cookie `csrftoken` (Cookies, dominio `127.0.0.1`).
2. Copia el valor de esa cookie `csrftoken`.
3. Envía `POST http://127.0.0.1:8000/agregar/` con body `x-www-form-urlencoded`:

| Clave | Valor de ejemplo |
|---|---|
| csrfmiddlewaretoken | (valor de la cookie `csrftoken`) |
| nombre | Carta Prueba 1 |
| posicion | ST |
| media | 90 |
| club | Club Demo |
| liga | Liga Demo |
| nacionalidad | Mexico |
| tipo_carta | Oro |
| precio | 1000 |

- Resultado esperado: la app guarda la carta y responde con redirección `302` a `/` (si Postman sigue la redirección verás `200` con la lista). Verifícalo con `GET /`: la carta nueva aparece. Usa datos distintos en cada envío.
- Registro esperado: una entrada `POST | /agregar/` (y, si Postman sigue la redirección, una `GET | /` justo después).
- Capturas: `capturas/prueba2_postman.png` y `capturas/prueba2_log.png`

### Prueba 3. Solicitudes repetidas

- Envía tres veces `GET http://127.0.0.1:8000/`, con una pausa breve entre envíos.
- Resultado esperado: tres entradas `GET | /` con marcas de tiempo crecientes.
- Capturas: `capturas/prueba3_postman.png` y `capturas/prueba3_log.png`

### Prueba 4. Ruta inexistente

- Método y URL: `GET http://127.0.0.1:8000/ruta-que-no-existe/`
- Resultado esperado: `404 Not Found` y una entrada `GET | /ruta-que-no-existe/`.
- Capturas: `capturas/prueba4_postman.png` y `capturas/prueba4_log.png`

## Pruebas automáticas (opcional)

Incluyen los 4 casos anteriores y se ejecutan con:

```bash
python manage.py test
```

Estas pruebas usan un archivo de registro temporal y no modifican `request_log.txt`.
