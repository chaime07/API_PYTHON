"""Servicios de aplicación que encapsulan las reglas de negocio académicas."""

from __future__ import annotations

import threading
from typing import Any, Optional

from src.domain.entities import (
    Aprendiz,
    Calificacion,
    Curso,
    Inscripcion,
    Modalidad,
    Profesor,
)
from src.domain.exceptions import (
    ConflictoNegocioError,
    EntidadNoEncontradaError,
    ValidacionError,
)
from src.repositories.interfaces import (
    IAprendizRepositorio,
    ICalificacionRepositorio,
    ICursoRepositorio,
    IInscripcionRepositorio,
    IModalidadRepositorio,
    IProfesorRepositorio,
)

NOTA_MINIMA_APROBACION_DEFAULT = 3.0


class ProfesorService:
    """Módulo Profesores: registrar, consultar, listar y buscar."""

    def __init__(self, profesor_repo: IProfesorRepositorio) -> None:
        self._repo = profesor_repo

    def registrar(
        self,
        tipo_documento: str,
        numero_documento: str,
        nombres: str,
        apellidos: str,
        correo: str,
        especialidad: str,
        titulo_academico: str,
        fecha_vinculacion: str,
        telefono: str = "",
    ) -> Profesor:
        profesor = Profesor(
            tipo_documento=tipo_documento,
            numero_documento=numero_documento,
            nombres=nombres,
            apellidos=apellidos,
            correo=correo,
            especialidad=especialidad,
            titulo_academico=titulo_academico,
            fecha_vinculacion=fecha_vinculacion,
            telefono=telefono,
        )
        return self._repo.crear(profesor)

    def consultar(self, profesor_id: int) -> Profesor:
        profesor = self._repo.obtener_por_id(profesor_id)
        if profesor is None:
            raise EntidadNoEncontradaError(f"Profesor con id {profesor_id} no encontrado.")
        return profesor

    def listar(self) -> list[Profesor]:
        return self._repo.listar_todos()

    def buscar(self, criterio: str) -> list[Profesor]:
        if not criterio or not criterio.strip():
            return self.listar()
        return self._repo.buscar(criterio)


class AprendizService:
    """Módulo Aprendices: registrar, consultar, listar y buscar."""

    def __init__(self, aprendiz_repo: IAprendizRepositorio) -> None:
        self._repo = aprendiz_repo

    def registrar(
        self,
        tipo_documento: str,
        numero_documento: str,
        nombres: str,
        apellidos: str,
        correo: str,
        codigo_ficha: str,
        programa_formacion: str,
        fecha_ingreso: str,
        telefono: str = "",
    ) -> Aprendiz:
        aprendiz = Aprendiz(
            tipo_documento=tipo_documento,
            numero_documento=numero_documento,
            nombres=nombres,
            apellidos=apellidos,
            correo=correo,
            codigo_ficha=codigo_ficha,
            programa_formacion=programa_formacion,
            fecha_ingreso=fecha_ingreso,
            telefono=telefono,
        )
        return self._repo.crear(aprendiz)

    def consultar(self, aprendiz_id: int) -> Aprendiz:
        aprendiz = self._repo.obtener_por_id(aprendiz_id)
        if aprendiz is None:
            raise EntidadNoEncontradaError(f"Aprendiz con id {aprendiz_id} no encontrado.")
        return aprendiz

    def listar(self) -> list[Aprendiz]:
        return self._repo.listar_todos()

    def buscar(self, criterio: str) -> list[Aprendiz]:
        if not criterio or not criterio.strip():
            return self.listar()
        return self._repo.buscar(criterio)


class ModalidadService:
    """Catálogo de modalidades formativas."""

    def __init__(self, modalidad_repo: IModalidadRepositorio) -> None:
        self._repo = modalidad_repo

    def crear(self, nombre: str, descripcion: str = "") -> Modalidad:
        modalidad = Modalidad(nombre=nombre, descripcion=descripcion)
        return self._repo.crear(modalidad)

    def consultar(self, modalidad_id: int) -> Modalidad:
        modalidad = self._repo.obtener_por_id(modalidad_id)
        if modalidad is None:
            raise EntidadNoEncontradaError(f"Modalidad con id {modalidad_id} no encontrada.")
        return modalidad

    def listar(self) -> list[Modalidad]:
        return self._repo.listar_todos()


class CursoService:
    """Módulo Cursos: crear cursos, consultar información y asignar profesor responsable."""

    def __init__(
        self,
        curso_repo: ICursoRepositorio,
        modalidad_repo: IModalidadRepositorio,
        profesor_repo: IProfesorRepositorio,
    ) -> None:
        self._curso_repo = curso_repo
        self._modalidad_repo = modalidad_repo
        self._profesor_repo = profesor_repo

    def crear(
        self,
        codigo: str,
        nombre: str,
        modalidad_id: int,
        cupo_maximo: int,
        fecha_inicio: str,
        fecha_fin: str,
        descripcion: str = "",
        profesor_id: Optional[int] = None,
    ) -> Curso:
        if self._modalidad_repo.obtener_por_id(modalidad_id) is None:
            raise EntidadNoEncontradaError(f"Modalidad con id {modalidad_id} no encontrada.")
        if profesor_id is not None and self._profesor_repo.obtener_por_id(profesor_id) is None:
            raise EntidadNoEncontradaError(f"Profesor con id {profesor_id} no encontrado.")

        curso = Curso(
            codigo=codigo,
            nombre=nombre,
            modalidad_id=modalidad_id,
            cupo_maximo=cupo_maximo,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            descripcion=descripcion,
            profesor_id=profesor_id,
        )
        return self._curso_repo.crear(curso)

    def consultar(self, curso_id: int) -> dict[str, Any]:
        curso = self._curso_repo.obtener_por_id(curso_id)
        if curso is None:
            raise EntidadNoEncontradaError(f"Curso con id {curso_id} no encontrado.")
        modalidad = self._modalidad_repo.obtener_por_id(curso.modalidad_id)
        profesor = self._profesor_repo.obtener_por_id(curso.profesor_id) if curso.profesor_id else None
        datos = curso.to_dict()
        datos["modalidad"] = modalidad.to_dict() if modalidad else None
        datos["profesor"] = profesor.to_dict() if profesor else None
        return datos

    def listar(self) -> list[Curso]:
        return self._curso_repo.listar_todos()

    def asignar_profesor(self, curso_id: int, profesor_id: int) -> Curso:
        profesor = self._profesor_repo.obtener_por_id(profesor_id)
        if profesor is None:
            raise EntidadNoEncontradaError(f"Profesor con id {profesor_id} no encontrado.")
        if not profesor.activo:
            raise ConflictoNegocioError("No se puede asignar un profesor inactivo.")
        return self._curso_repo.asignar_profesor(curso_id, profesor_id)


class InscripcionService:
    """Módulo Inscripciones: inscribir aprendices, consultar inscripciones y gestionar estados."""

    def __init__(
        self,
        inscripcion_repo: IInscripcionRepositorio,
        aprendiz_repo: IAprendizRepositorio,
        curso_repo: ICursoRepositorio,
    ) -> None:
        self._inscripcion_repo = inscripcion_repo
        self._aprendiz_repo = aprendiz_repo
        self._curso_repo = curso_repo
        self._lock = threading.Lock()

    def inscribir(self, aprendiz_id: int, curso_id: int) -> Inscripcion:
        aprendiz = self._aprendiz_repo.obtener_por_id(aprendiz_id)
        if aprendiz is None:
            raise EntidadNoEncontradaError(f"Aprendiz con id {aprendiz_id} no encontrado.")
        if not aprendiz.activo:
            raise ConflictoNegocioError("El aprendiz está inactivo y no puede inscribirse.")

        curso = self._curso_repo.obtener_por_id(curso_id)
        if curso is None:
            raise EntidadNoEncontradaError(f"Curso con id {curso_id} no encontrado.")
        if not curso.activo:
            raise ConflictoNegocioError("El curso está inactivo y no admite inscripciones.")

        with self._lock:
            activas = self._inscripcion_repo.contar_activas_en_curso(curso_id)
            if activas >= curso.cupo_maximo:
                raise ConflictoNegocioError(f"El curso '{curso.nombre}' alcanzó su cupo máximo ({curso.cupo_maximo}).")

            inscripcion = Inscripcion(aprendiz_id=aprendiz_id, curso_id=curso_id)
            return self._inscripcion_repo.crear(inscripcion)

    def consultar(self, inscripcion_id: int) -> Inscripcion:
        inscripcion = self._inscripcion_repo.obtener_por_id(inscripcion_id)
        if inscripcion is None:
            raise EntidadNoEncontradaError(f"Inscripción con id {inscripcion_id} no encontrada.")
        return inscripcion

    def listar(
        self,
        aprendiz_id: Optional[int] = None,
        curso_id: Optional[int] = None,
    ) -> list[Inscripcion]:
        if aprendiz_id is not None:
            return self._inscripcion_repo.listar_por_aprendiz(aprendiz_id)
        if curso_id is not None:
            return self._inscripcion_repo.listar_por_curso(curso_id)
        return self._inscripcion_repo.listar_todos()

    def cambiar_estado(self, inscripcion_id: int, nuevo_estado: str) -> Inscripcion:
        temporal = Inscripcion(aprendiz_id=1, curso_id=1, estado=nuevo_estado)
        return self._inscripcion_repo.actualizar_estado(inscripcion_id, temporal.estado)


class CalificacionService:
    """Módulo Calificaciones: registrar, modificar y consultar notas por inscripción."""

    def __init__(
        self,
        calificacion_repo: ICalificacionRepositorio,
        inscripcion_repo: IInscripcionRepositorio,
    ) -> None:
        self._calificacion_repo = calificacion_repo
        self._inscripcion_repo = inscripcion_repo
        self._lock = threading.Lock()

    def registrar(
        self,
        inscripcion_id: int,
        actividad: str,
        nota: float,
        porcentaje: float,
        observacion: str = "",
    ) -> Calificacion:
        inscripcion = self._inscripcion_repo.obtener_por_id(inscripcion_id)
        if inscripcion is None:
            raise EntidadNoEncontradaError(f"Inscripción con id {inscripcion_id} no encontrada.")
        if inscripcion.estado in ("RETIRADA", "ANULADA"):
            raise ConflictoNegocioError(
                f"No se pueden registrar notas en una inscripción en estado {inscripcion.estado}."
            )

        with self._lock:
            existentes = self._calificacion_repo.listar_por_inscripcion(inscripcion_id)
            acumulado = sum(c.porcentaje for c in existentes)
            if round(acumulado + float(porcentaje), 2) > 100.0:
                raise ValidacionError(
                    f"La suma de porcentajes ({acumulado + float(porcentaje):.2f}%) supera el 100%."
                )

            calificacion = Calificacion(
                inscripcion_id=inscripcion_id,
                actividad=actividad,
                nota=nota,
                porcentaje=porcentaje,
                observacion=observacion,
            )
            return self._calificacion_repo.crear(calificacion)

    def modificar(
        self,
        calificacion_id: int,
        nota: float,
        porcentaje: Optional[float] = None,
        observacion: Optional[str] = None,
    ) -> Calificacion:
        with self._lock:
            actual = self._calificacion_repo.obtener_por_id(calificacion_id)
            if actual is None:
                raise EntidadNoEncontradaError(f"Calificación con id {calificacion_id} no encontrada.")

            if porcentaje is not None:
                existentes = self._calificacion_repo.listar_por_inscripcion(actual.inscripcion_id)
                acumulado_otros = sum(c.porcentaje for c in existentes if c.id != calificacion_id)
                if round(acumulado_otros + float(porcentaje), 2) > 100.0:
                    raise ValidacionError("La suma de porcentajes de la inscripción supera el 100%.")

            return self._calificacion_repo.actualizar_nota(
                calificacion_id=calificacion_id,
                nota=nota,
                porcentaje=porcentaje,
                observacion=observacion,
            )

    def consultar_por_inscripcion(self, inscripcion_id: int) -> list[Calificacion]:
        if self._inscripcion_repo.obtener_por_id(inscripcion_id) is None:
            raise EntidadNoEncontradaError(f"Inscripción con id {inscripcion_id} no encontrada.")
        return self._calificacion_repo.listar_por_inscripcion(inscripcion_id)


class RendimientoService:
    """Módulo Rendimiento Académico: promedios, aprobación e informes."""

    def __init__(
        self,
        inscripcion_repo: IInscripcionRepositorio,
        calificacion_repo: ICalificacionRepositorio,
        aprendiz_repo: IAprendizRepositorio,
        curso_repo: ICursoRepositorio,
        nota_minima_aprobacion: float = NOTA_MINIMA_APROBACION_DEFAULT,
    ) -> None:
        self._inscripcion_repo = inscripcion_repo
        self._calificacion_repo = calificacion_repo
        self._aprendiz_repo = aprendiz_repo
        self._curso_repo = curso_repo
        self._nota_minima = float(nota_minima_aprobacion)

    def calcular_inscripcion(self, inscripcion_id: int) -> dict[str, Any]:
        inscripcion = self._inscripcion_repo.obtener_por_id(inscripcion_id)
        if inscripcion is None:
            raise EntidadNoEncontradaError(f"Inscripción con id {inscripcion_id} no encontrada.")

        notas = self._calificacion_repo.listar_por_inscripcion(inscripcion_id)
        if not notas:
            return {
                "inscripcion_id": inscripcion_id,
                "aprendiz_id": inscripcion.aprendiz_id,
                "curso_id": inscripcion.curso_id,
                "estado_inscripcion": inscripcion.estado,
                "cantidad_notas": 0,
                "porcentaje_evaluado": 0.0,
                "promedio_simple": 0.0,
                "promedio_ponderado": 0.0,
                "aprobado": False,
                "estado_academico": "SIN_CALIFICACIONES",
            }

        promedio_simple = round(sum(n.nota for n in notas) / len(notas), 2)
        porcentaje_evaluado = round(sum(n.porcentaje for n in notas), 2)
        promedio_ponderado = round(sum(n.nota * (n.porcentaje / 100.0) for n in notas), 2)
        aprobado = promedio_ponderado >= self._nota_minima
        estado_academico = "APROBADO" if aprobado else "REPROBADO"

        return {
            "inscripcion_id": inscripcion_id,
            "aprendiz_id": inscripcion.aprendiz_id,
            "curso_id": inscripcion.curso_id,
            "estado_inscripcion": inscripcion.estado,
            "cantidad_notas": len(notas),
            "porcentaje_evaluado": porcentaje_evaluado,
            "promedio_simple": promedio_simple,
            "promedio_ponderado": promedio_ponderado,
            "nota_minima_aprobacion": self._nota_minima,
            "aprobado": aprobado,
            "estado_academico": estado_academico,
        }

    def informe_aprendiz(self, aprendiz_id: int) -> dict[str, Any]:
        aprendiz = self._aprendiz_repo.obtener_por_id(aprendiz_id)
        if aprendiz is None:
            raise EntidadNoEncontradaError(f"Aprendiz con id {aprendiz_id} no encontrado.")

        inscripciones = self._inscripcion_repo.listar_por_aprendiz(aprendiz_id)
        detalle = []
        for ins in inscripciones:
            curso = self._curso_repo.obtener_por_id(ins.curso_id)
            resumen = self.calcular_inscripcion(ins.id)  # type: ignore[arg-type]
            resumen["curso_codigo"] = curso.codigo if curso else None
            resumen["curso_nombre"] = curso.nombre if curso else None
            detalle.append(resumen)

        con_notas = [d for d in detalle if d["cantidad_notas"] > 0]
        promedio_general = (
            round(sum(d["promedio_ponderado"] for d in con_notas) / len(con_notas), 2)
            if con_notas
            else 0.0
        )

        return {
            "aprendiz": aprendiz.to_dict(),
            "total_cursos": len(detalle),
            "cursos_aprobados": sum(1 for d in con_notas if d["aprobado"]),
            "promedio_general": promedio_general,
            "cursos": detalle,
        }

    def informe_curso(self, curso_id: int) -> dict[str, Any]:
        curso = self._curso_repo.obtener_por_id(curso_id)
        if curso is None:
            raise EntidadNoEncontradaError(f"Curso con id {curso_id} no encontrado.")

        inscripciones = self._inscripcion_repo.listar_por_curso(curso_id)
        detalle = []
        for ins in inscripciones:
            aprendiz = self._aprendiz_repo.obtener_por_id(ins.aprendiz_id)
            resumen = self.calcular_inscripcion(ins.id)  # type: ignore[arg-type]
            resumen["aprendiz_nombre"] = aprendiz.nombre_completo if aprendiz else None
            resumen["aprendiz_documento"] = aprendiz.numero_documento if aprendiz else None
            detalle.append(resumen)

        con_notas = [d for d in detalle if d["cantidad_notas"] > 0]
        promedio_curso = (
            round(sum(d["promedio_ponderado"] for d in con_notas) / len(con_notas), 2)
            if con_notas
            else 0.0
        )

        return {
            "curso": curso.to_dict(),
            "total_inscritos": len(detalle),
            "aprobados": sum(1 for d in con_notas if d["aprobado"]),
            "reprobados": sum(1 for d in con_notas if not d["aprobado"]),
            "promedio_curso": promedio_curso,
            "estudiantes": detalle,
        }
