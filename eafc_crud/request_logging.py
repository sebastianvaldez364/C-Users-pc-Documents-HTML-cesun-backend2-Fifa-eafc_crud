from pathlib import Path

from django.conf import settings
from django.utils import timezone

# Archivo donde se guardan los registros (en la raíz del proyecto, junto a manage.py)
LOG_FILE = Path(settings.BASE_DIR) / "request_log.txt"


class RequestLoggingMiddleware:
    """Registra método HTTP, URL y fecha/hora (UTC) de cada solicitud.

    Cada entrada se imprime en la consola del servidor y se agrega al final
    de request_log.txt. Formato:

        [REQUEST_LOG] 2026-11-30 03:15:42 UTC | GET | /agregar/
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        timestamp = timezone.now().strftime("%Y-%m-%d %H:%M:%S %Z")
        entry = (
            f"[REQUEST_LOG] {timestamp} | {request.method} | "
            f"{request.get_full_path()}"
        )

        print(entry, flush=True)
        with open(LOG_FILE, "a", encoding="utf-8") as archivo:
            archivo.write(entry + "\n")

        # Django sigue procesando la solicitud con normalidad
        return self.get_response(request)
