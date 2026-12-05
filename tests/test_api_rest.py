"""Pruebas de integración HTTP de la API REST en Python puro."""

import io
import json
import tempfile
import unittest
from pathlib import Path
from typing import Any

from src.api.http_handler import construir_router, crear_handler_class
from src.container import construir_contenedor_sqlite


class _FakeSocket:
    def __init__(self, request_bytes: bytes) -> None:
        self._rfile = io.BytesIO(request_bytes)
        self._wfile = io.BytesIO()

    def makefile(self, mode: str, *_args: Any, **_kwargs: Any) -> io.BytesIO:
        if "r" in mode:
            return self._rfile
        return self._wfile

    def sendall(self, data: bytes) -> None:
        self._wfile.write(data)

    @property
    def response_bytes(self) -> bytes:
        return self._wfile.getvalue()


class TestAPIRest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        db_path = str(Path(self.tmp.name) / "api_test.db")
        self.contenedor = construir_contenedor_sqlite(db_path=db_path, inicializar=True)
        self.router = construir_router(self.contenedor)
        self.handler_cls = crear_handler_class(self.router)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _request(self, method: str, path: str, body: dict[str, Any] | None = None) -> tuple[int, Any]:
        payload = json.dumps(body).encode("utf-8") if body is not None else b""
        headers = [f"{method} {path} HTTP/1.1", "Host: localhost"]
        if body is not None:
            headers.append("Content-Type: application/json")
            headers.append(f"Content-Length: {len(payload)}")
        raw_request = ("\r\n".join(headers) + "\r\n\r\n").encode("utf-8") + payload

        sock = _FakeSocket(raw_request)
        self.handler_cls(sock, ("127.0.0.1", 12345), None)  # type: ignore[arg-type]

        raw_response = sock.response_bytes.decode("utf-8")
        head, _, resp_body = raw_response.partition("\r\n\r\n")
        status_line = head.splitlines()[0]
        status_code = int(status_line.split(" ")[1])
        return status_code, json.loads(resp_body)

    def test_raiz_retorna_info_api_json(self) -> None:
        status, data = self._request("GET", "/")
        self.assertEqual(status, 200)
        self.assertEqual(data["nombre"], "API REST Gestión Académica")
        self.assertIn("/api/health", data["endpoints"])

    def test_health_y_flujo_endpoints_completo(self) -> None:
        status, health = self._request("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(health["status"], "ok")

        # Crear modalidad
        status, mod = self._request("POST", "/api/modalidades", {"nombre": "Formación Titulada"})
        self.assertEqual(status, 201)

        # Registrar profesor
        status, prof = self._request(
            "POST",
            "/api/profesores",
            {
                "tipo_documento": "CC",
                "numero_documento": "100123",
                "nombres": "Carlos",
                "apellidos": "Mendoza",
                "correo": "carlos@edu.co",
                "especialidad": "Python",
                "titulo_academico": "Ingeniero",
                "fecha_vinculacion": "2023-01-15",
            },
        )
        self.assertEqual(status, 201)

        # Buscar profesor
        status, encontrados = self._request("GET", "/api/profesores?q=Carlos")
        self.assertEqual(status, 200)
        self.assertEqual(len(encontrados), 1)

        # Registrar aprendiz
        status, apr = self._request(
            "POST",
            "/api/aprendices",
            {
                "tipo_documento": "TI",
                "numero_documento": "200456",
                "nombres": "Jaime",
                "apellidos": "Ladino",
                "correo": "jaime@edu.co",
                "codigo_ficha": "2875100",
                "programa_formacion": "ADSO",
                "fecha_ingreso": "2025-02-01",
            },
        )
        self.assertEqual(status, 201)

        # Crear curso y asignar profesor
        status, curso = self._request(
            "POST",
            "/api/cursos",
            {
                "codigo": "PY-101",
                "nombre": "Python Avanzado",
                "modalidad_id": mod["id"],
                "cupo_maximo": 20,
                "fecha_inicio": "2026-02-01",
                "fecha_fin": "2026-06-30",
            },
        )
        self.assertEqual(status, 201)

        status, curso_asig = self._request(
            "PATCH", f"/api/cursos/{curso['id']}/profesor", {"profesor_id": prof["id"]}
        )
        self.assertEqual(status, 200)
        self.assertEqual(curso_asig["profesor_id"], prof["id"])

        # Inscribir aprendiz
        status, ins = self._request(
            "POST", "/api/inscripciones", {"aprendiz_id": apr["id"], "curso_id": curso["id"]}
        )
        self.assertEqual(status, 201)

        # Duplicado debe retornar 409
        status, _ = self._request(
            "POST", "/api/inscripciones", {"aprendiz_id": apr["id"], "curso_id": curso["id"]}
        )
        self.assertEqual(status, 409)

        # Cambiar estado de inscripción
        status, ins_upd = self._request(
            "PATCH", f"/api/inscripciones/{ins['id']}/estado", {"estado": "FINALIZADA"}
        )
        self.assertEqual(status, 200)
        self.assertEqual(ins_upd["estado"], "FINALIZADA")

        # Registrar y modificar calificación
        status, cal = self._request(
            "POST",
            "/api/calificaciones",
            {"inscripcion_id": ins["id"], "actividad": "Proyecto Final", "nota": 4.5, "porcentaje": 100.0},
        )
        self.assertEqual(status, 201)

        status, cal_upd = self._request("PUT", f"/api/calificaciones/{cal['id']}", {"nota": 4.8})
        self.assertEqual(status, 200)
        self.assertEqual(cal_upd["nota"], 4.8)

        # Consultar calificaciones de inscripción
        status, notas = self._request("GET", f"/api/inscripciones/{ins['id']}/calificaciones")
        self.assertEqual(status, 200)
        self.assertEqual(len(notas), 1)

        # Rendimiento
        status, rend = self._request("GET", f"/api/rendimiento/aprendices/{apr['id']}")
        self.assertEqual(status, 200)
        self.assertEqual(rend["cursos_aprobados"], 1)
        self.assertEqual(rend["promedio_general"], 4.8)

        # Manejo de errores 404 y 422
        status, _ = self._request("GET", "/api/profesores/9999")
        self.assertEqual(status, 404)

        status, _ = self._request(
            "POST",
            "/api/calificaciones",
            {"inscripcion_id": ins["id"], "actividad": "Otra", "nota": 9.9, "porcentaje": 10.0},
        )
        self.assertEqual(status, 422)


if __name__ == "__main__":
    unittest.main()
