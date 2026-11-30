import tempfile
from pathlib import Path
from unittest.mock import patch

from django.test import TestCase

from eafc_crud import request_logging


class RequestLoggingMiddlewareTests(TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.log_file = Path(tmp.name) / "request_log.txt"
        patcher = patch.object(request_logging, "LOG_FILE", self.log_file)
        patcher.start()
        self.addCleanup(patcher.stop)

    def lines(self):
        if not self.log_file.exists():
            return []
        return self.log_file.read_text(encoding="utf-8").splitlines()

    def test_get_existente_se_registra(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(self.lines()), 1)
        self.assertIn("| GET | /", self.lines()[0])
        self.assertTrue(self.lines()[0].startswith("[REQUEST_LOG] "))
        self.assertIn("UTC", self.lines()[0])

    def test_post_se_registra_y_se_procesa(self):
        response = self.client.post("/agregar/", {
            "nombre": "Carta Prueba",
            "posicion": "ST",
            "media": 90,
            "club": "Club X",
            "liga": "Liga X",
            "nacionalidad": "Mexico",
            "tipo_carta": "Oro",
            "precio": 1000,
        })
        self.assertEqual(response.status_code, 302)
        self.assertIn("| POST | /agregar/", self.lines()[0])

    def test_tres_get_iguales_generan_tres_entradas(self):
        for _ in range(3):
            self.client.get("/")
        self.assertEqual(len(self.lines()), 3)

    def test_ruta_inexistente_da_404_y_se_registra(self):
        response = self.client.get("/ruta-que-no-existe/")
        self.assertEqual(response.status_code, 404)
        self.assertIn("| GET | /ruta-que-no-existe/", self.lines()[0])

    def test_query_string_se_incluye_en_la_url(self):
        self.client.get("/?q=demo")
        self.assertIn("| GET | /?q=demo", self.lines()[0])
