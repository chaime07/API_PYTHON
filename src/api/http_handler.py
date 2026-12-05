"""Controlador HTTP en Python puro (BaseHTTPRequestHandler) para la API REST."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler
from typing import Any
from urllib.parse import parse_qs, urlparse

from src.api.router import Router
from src.container import ContenedorServicios
from src.domain.exceptions import (
    ConflictoNegocioError,
    EntidadNoEncontradaError,
    ValidacionError,
)


def construir_router(contenedor: ContenedorServicios) -> Router:
    router = Router()

    def root(_ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        return 200, {
            "nombre": "API REST Gestión Académica",
            "motor_bd": contenedor.motor,
            "endpoints": [
                "/api/health",
                "/api/modalidades",
                "/api/profesores",
                "/api/aprendices",
                "/api/cursos",
                "/api/inscripciones",
                "/api/calificaciones",
                "/api/rendimiento/inscripciones/{id}",
                "/api/rendimiento/aprendices/{id}",
                "/api/rendimiento/cursos/{id}",
            ],
        }

    def health(_ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        return 200, {
            "status": "ok",
            "motor_bd": contenedor.motor,
            "mensaje": f"API REST Gestión Académica (Python puro + {contenedor.motor.upper()}) funcionando",
        }

    # --- Modalidades ---
    def listar_modalidades(_ctx: dict[str, Any]) -> tuple[int, list[dict[str, Any]]]:
        return 200, [m.to_dict() for m in contenedor.modalidad_service.listar()]

    def crear_modalidad(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        body = ctx["body"]
        creada = contenedor.modalidad_service.crear(
            nombre=body["nombre"],
            descripcion=body.get("descripcion", ""),
        )
        return 201, creada.to_dict()

    # --- Profesores ---
    def listar_profesores(ctx: dict[str, Any]) -> tuple[int, list[dict[str, Any]]]:
        q = ctx["query"].get("q", [""])[0]
        datos = contenedor.profesor_service.buscar(q) if q else contenedor.profesor_service.listar()
        return 200, [p.to_dict() for p in datos]

    def consultar_profesor(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        profesor_id = int(ctx["params"]["id"])
        return 200, contenedor.profesor_service.consultar(profesor_id).to_dict()

    def registrar_profesor(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        b = ctx["body"]
        profesor = contenedor.profesor_service.registrar(
            tipo_documento=b["tipo_documento"],
            numero_documento=b["numero_documento"],
            nombres=b["nombres"],
            apellidos=b["apellidos"],
            correo=b["correo"],
            especialidad=b["especialidad"],
            titulo_academico=b["titulo_academico"],
            fecha_vinculacion=b["fecha_vinculacion"],
            telefono=b.get("telefono", ""),
        )
        return 201, profesor.to_dict()

    # --- Aprendices ---
    def listar_aprendices(ctx: dict[str, Any]) -> tuple[int, list[dict[str, Any]]]:
        q = ctx["query"].get("q", [""])[0]
        datos = contenedor.aprendiz_service.buscar(q) if q else contenedor.aprendiz_service.listar()
        return 200, [a.to_dict() for a in datos]

    def consultar_aprendiz(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        aprendiz_id = int(ctx["params"]["id"])
        return 200, contenedor.aprendiz_service.consultar(aprendiz_id).to_dict()

    def registrar_aprendiz(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        b = ctx["body"]
        aprendiz = contenedor.aprendiz_service.registrar(
            tipo_documento=b["tipo_documento"],
            numero_documento=b["numero_documento"],
            nombres=b["nombres"],
            apellidos=b["apellidos"],
            correo=b["correo"],
            codigo_ficha=b["codigo_ficha"],
            programa_formacion=b["programa_formacion"],
            fecha_ingreso=b["fecha_ingreso"],
            telefono=b.get("telefono", ""),
        )
        return 201, aprendiz.to_dict()

    # --- Cursos ---
    def listar_cursos(_ctx: dict[str, Any]) -> tuple[int, list[dict[str, Any]]]:
        return 200, [c.to_dict() for c in contenedor.curso_service.listar()]

    def consultar_curso(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        curso_id = int(ctx["params"]["id"])
        return 200, contenedor.curso_service.consultar(curso_id)

    def crear_curso(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        b = ctx["body"]
        curso = contenedor.curso_service.crear(
            codigo=b["codigo"],
            nombre=b["nombre"],
            modalidad_id=int(b["modalidad_id"]),
            cupo_maximo=int(b["cupo_maximo"]),
            fecha_inicio=b["fecha_inicio"],
            fecha_fin=b["fecha_fin"],
            descripcion=b.get("descripcion", ""),
            profesor_id=int(b["profesor_id"]) if b.get("profesor_id") is not None else None,
        )
        return 201, curso.to_dict()

    def asignar_profesor_curso(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        curso_id = int(ctx["params"]["id"])
        profesor_id = int(ctx["body"]["profesor_id"])
        curso = contenedor.curso_service.asignar_profesor(curso_id, profesor_id)
        return 200, curso.to_dict()

    # --- Inscripciones ---
    def listar_inscripciones(ctx: dict[str, Any]) -> tuple[int, list[dict[str, Any]]]:
        aprendiz_q = ctx["query"].get("aprendiz_id", [None])[0]
        curso_q = ctx["query"].get("curso_id", [None])[0]
        aprendiz_id = int(aprendiz_q) if aprendiz_q is not None else None
        curso_id = int(curso_q) if curso_q is not None else None
        datos = contenedor.inscripcion_service.listar(aprendiz_id=aprendiz_id, curso_id=curso_id)
        return 200, [i.to_dict() for i in datos]

    def consultar_inscripcion(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        inscripcion_id = int(ctx["params"]["id"])
        return 200, contenedor.inscripcion_service.consultar(inscripcion_id).to_dict()

    def crear_inscripcion(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        b = ctx["body"]
        ins = contenedor.inscripcion_service.inscribir(
            aprendiz_id=int(b["aprendiz_id"]),
            curso_id=int(b["curso_id"]),
        )
        return 201, ins.to_dict()

    def cambiar_estado_inscripcion(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        inscripcion_id = int(ctx["params"]["id"])
        nuevo_estado = ctx["body"]["estado"]
        ins = contenedor.inscripcion_service.cambiar_estado(inscripcion_id, nuevo_estado)
        return 200, ins.to_dict()

    # --- Calificaciones ---
    def listar_calificaciones_inscripcion(ctx: dict[str, Any]) -> tuple[int, list[dict[str, Any]]]:
        inscripcion_id = int(ctx["params"]["id"])
        notas = contenedor.calificacion_service.consultar_por_inscripcion(inscripcion_id)
        return 200, [n.to_dict() for n in notas]

    def registrar_calificacion(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        b = ctx["body"]
        cal = contenedor.calificacion_service.registrar(
            inscripcion_id=int(b["inscripcion_id"]),
            actividad=b["actividad"],
            nota=float(b["nota"]),
            porcentaje=float(b["porcentaje"]),
            observacion=b.get("observacion", ""),
        )
        return 201, cal.to_dict()

    def modificar_calificacion(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        calificacion_id = int(ctx["params"]["id"])
        b = ctx["body"]
        cal = contenedor.calificacion_service.modificar(
            calificacion_id=calificacion_id,
            nota=float(b["nota"]),
            porcentaje=float(b["porcentaje"]) if "porcentaje" in b else None,
            observacion=b.get("observacion"),
        )
        return 200, cal.to_dict()

    # --- Rendimiento Académico ---
    def rendimiento_inscripcion(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        inscripcion_id = int(ctx["params"]["id"])
        return 200, contenedor.rendimiento_service.calcular_inscripcion(inscripcion_id)

    def rendimiento_aprendiz(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        aprendiz_id = int(ctx["params"]["id"])
        return 200, contenedor.rendimiento_service.informe_aprendiz(aprendiz_id)

    def rendimiento_curso(ctx: dict[str, Any]) -> tuple[int, dict[str, Any]]:
        curso_id = int(ctx["params"]["id"])
        return 200, contenedor.rendimiento_service.informe_curso(curso_id)

    # Registro de rutas
    router.agregar("GET", "/", root)
    router.agregar("GET", "/api/health", health)

    router.agregar("GET", "/api/modalidades", listar_modalidades)
    router.agregar("POST", "/api/modalidades", crear_modalidad)

    router.agregar("GET", "/api/profesores", listar_profesores)
    router.agregar("GET", "/api/profesores/{id}", consultar_profesor)
    router.agregar("POST", "/api/profesores", registrar_profesor)

    router.agregar("GET", "/api/aprendices", listar_aprendices)
    router.agregar("GET", "/api/aprendices/{id}", consultar_aprendiz)
    router.agregar("POST", "/api/aprendices", registrar_aprendiz)

    router.agregar("GET", "/api/cursos", listar_cursos)
    router.agregar("GET", "/api/cursos/{id}", consultar_curso)
    router.agregar("POST", "/api/cursos", crear_curso)
    router.agregar("PATCH", "/api/cursos/{id}/profesor", asignar_profesor_curso)

    router.agregar("GET", "/api/inscripciones", listar_inscripciones)
    router.agregar("GET", "/api/inscripciones/{id}", consultar_inscripcion)
    router.agregar("POST", "/api/inscripciones", crear_inscripcion)
    router.agregar("PATCH", "/api/inscripciones/{id}/estado", cambiar_estado_inscripcion)

    router.agregar("GET", "/api/inscripciones/{id}/calificaciones", listar_calificaciones_inscripcion)
    router.agregar("POST", "/api/calificaciones", registrar_calificacion)
    router.agregar("PUT", "/api/calificaciones/{id}", modificar_calificacion)

    router.agregar("GET", "/api/rendimiento/inscripciones/{id}", rendimiento_inscripcion)
    router.agregar("GET", "/api/rendimiento/aprendices/{id}", rendimiento_aprendiz)
    router.agregar("GET", "/api/rendimiento/cursos/{id}", rendimiento_curso)

    return router


def crear_handler_class(router: Router) -> type[BaseHTTPRequestHandler]:
    """Fábrica de la clase Handler enlazada al enrutador."""

    class AcademicoHTTPHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

        def _enviar_json(self, status_code: int, payload: Any) -> None:
            cuerpo = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status_code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(cuerpo)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()
            self.wfile.write(cuerpo)

        def _leer_body_json(self) -> dict[str, Any]:
            content_length = int(self.headers.get("Content-Length", "0"))
            if content_length <= 0:
                return {}
            raw = self.rfile.read(content_length).decode("utf-8")
            data = json.loads(raw)
            if not isinstance(data, dict):
                raise ValidacionError("El cuerpo JSON debe ser un objeto.")
            return data

        def _despachar(self, metodo: str) -> None:
            parsed = urlparse(self.path)
            resuelto = router.resolver(metodo, parsed.path)
            if resuelto is None:
                self._enviar_json(404, {"error": f"Ruta no encontrada: {metodo} {parsed.path}"})
                return

            handler_fn, params = resuelto
            try:
                body = self._leer_body_json() if metodo in ("POST", "PUT", "PATCH") else {}
                ctx = {
                    "params": params,
                    "query": parse_qs(parsed.query),
                    "body": body,
                }
                status_code, respuesta = handler_fn(ctx)
                self._enviar_json(status_code, respuesta)
            except json.JSONDecodeError:
                self._enviar_json(400, {"error": "JSON inválido en el cuerpo de la petición."})
            except (KeyError, TypeError, ValueError) as exc:
                self._enviar_json(400, {"error": f"Parámetro o campo faltante/inválido: {exc}"})
            except ValidacionError as exc:
                self._enviar_json(422, {"error": str(exc)})
            except EntidadNoEncontradaError as exc:
                self._enviar_json(404, {"error": str(exc)})
            except ConflictoNegocioError as exc:
                self._enviar_json(409, {"error": str(exc)})
            except Exception as exc:  # pragma: no cover
                self._enviar_json(500, {"error": f"Error interno del servidor: {exc}"})

        def do_OPTIONS(self) -> None:  # noqa: N802
            self._enviar_json(200, {"status": "ok"})

        def do_GET(self) -> None:  # noqa: N802
            self._despachar("GET")

        def do_POST(self) -> None:  # noqa: N802
            self._despachar("POST")

        def do_PUT(self) -> None:  # noqa: N802
            self._despachar("PUT")

        def do_PATCH(self) -> None:  # noqa: N802
            self._despachar("PATCH")

    return AcademicoHTTPHandler
