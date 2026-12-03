"""Repositorios en memoria (demuestran OCP y LSP frente a SQLite)."""

from __future__ import annotations

from typing import Optional

from src.domain.entities import (
    Aprendiz,
    Calificacion,
    Curso,
    Inscripcion,
    Modalidad,
    Profesor,
)
from src.domain.exceptions import ConflictoNegocioError, EntidadNoEncontradaError
from src.repositories.interfaces import (
    IAprendizRepositorio,
    ICalificacionRepositorio,
    ICursoRepositorio,
    IInscripcionRepositorio,
    IModalidadRepositorio,
    IProfesorRepositorio,
)


class MemoriaProfesorRepositorio(IProfesorRepositorio):
    def __init__(self) -> None:
        self._datos: dict[int, Profesor] = {}
        self._seq = 1

    def crear(self, entidad: Profesor) -> Profesor:
        for p in self._datos.values():
            if p.numero_documento == entidad.numero_documento or p.correo == entidad.correo:
                raise ConflictoNegocioError("Ya existe un profesor con ese documento o correo.")
        entidad.id = self._seq
        self._datos[self._seq] = entidad
        self._seq += 1
        return entidad

    def obtener_por_id(self, entidad_id: int) -> Optional[Profesor]:
        return self._datos.get(entidad_id)

    def listar_todos(self) -> list[Profesor]:
        return list(self._datos.values())

    def buscar(self, criterio: str) -> list[Profesor]:
        q = criterio.strip().lower()
        return [
            p
            for p in self._datos.values()
            if q in p.nombres.lower()
            or q in p.apellidos.lower()
            or q in p.numero_documento.lower()
            or q in p.especialidad.lower()
        ]


class MemoriaAprendizRepositorio(IAprendizRepositorio):
    def __init__(self) -> None:
        self._datos: dict[int, Aprendiz] = {}
        self._seq = 1

    def crear(self, entidad: Aprendiz) -> Aprendiz:
        for a in self._datos.values():
            if a.numero_documento == entidad.numero_documento or a.correo == entidad.correo:
                raise ConflictoNegocioError("Ya existe un aprendiz con ese documento o correo.")
        entidad.id = self._seq
        self._datos[self._seq] = entidad
        self._seq += 1
        return entidad

    def obtener_por_id(self, entidad_id: int) -> Optional[Aprendiz]:
        return self._datos.get(entidad_id)

    def listar_todos(self) -> list[Aprendiz]:
        return list(self._datos.values())

    def buscar(self, criterio: str) -> list[Aprendiz]:
        q = criterio.strip().lower()
        return [
            a
            for a in self._datos.values()
            if q in a.nombres.lower()
            or q in a.apellidos.lower()
            or q in a.numero_documento.lower()
            or q in a.codigo_ficha.lower()
        ]


class MemoriaModalidadRepositorio(IModalidadRepositorio):
    def __init__(self) -> None:
        self._datos: dict[int, Modalidad] = {}
        self._seq = 1

    def crear(self, entidad: Modalidad) -> Modalidad:
        if self.obtener_por_nombre(entidad.nombre):
            raise ConflictoNegocioError("Ya existe una modalidad con ese nombre.")
        entidad.id = self._seq
        self._datos[self._seq] = entidad
        self._seq += 1
        return entidad

    def obtener_por_id(self, entidad_id: int) -> Optional[Modalidad]:
        return self._datos.get(entidad_id)

    def obtener_por_nombre(self, nombre: str) -> Optional[Modalidad]:
        q = nombre.strip().lower()
        for m in self._datos.values():
            if m.nombre.lower() == q:
                return m
        return None

    def listar_todos(self) -> list[Modalidad]:
        return list(self._datos.values())


class MemoriaCursoRepositorio(ICursoRepositorio):
    def __init__(self) -> None:
        self._datos: dict[int, Curso] = {}
        self._seq = 1

    def crear(self, entidad: Curso) -> Curso:
        for c in self._datos.values():
            if c.codigo == entidad.codigo:
                raise ConflictoNegocioError("Ya existe un curso con ese código.")
        entidad.id = self._seq
        self._datos[self._seq] = entidad
        self._seq += 1
        return entidad

    def obtener_por_id(self, entidad_id: int) -> Optional[Curso]:
        return self._datos.get(entidad_id)

    def listar_todos(self) -> list[Curso]:
        return list(self._datos.values())

    def asignar_profesor(self, curso_id: int, profesor_id: int) -> Curso:
        curso = self._datos.get(curso_id)
        if curso is None:
            raise EntidadNoEncontradaError(f"Curso con id {curso_id} no encontrado.")
        curso.profesor_id = profesor_id
        return curso


class MemoriaInscripcionRepositorio(IInscripcionRepositorio):
    def __init__(self) -> None:
        self._datos: dict[int, Inscripcion] = {}
        self._seq = 1

    def crear(self, entidad: Inscripcion) -> Inscripcion:
        for i in self._datos.values():
            if i.aprendiz_id == entidad.aprendiz_id and i.curso_id == entidad.curso_id:
                raise ConflictoNegocioError("El aprendiz ya está inscrito en este curso.")
        entidad.id = self._seq
        self._datos[self._seq] = entidad
        self._seq += 1
        return entidad

    def obtener_por_id(self, entidad_id: int) -> Optional[Inscripcion]:
        return self._datos.get(entidad_id)

    def listar_todos(self) -> list[Inscripcion]:
        return list(self._datos.values())

    def listar_por_aprendiz(self, aprendiz_id: int) -> list[Inscripcion]:
        return [i for i in self._datos.values() if i.aprendiz_id == aprendiz_id]

    def listar_por_curso(self, curso_id: int) -> list[Inscripcion]:
        return [i for i in self._datos.values() if i.curso_id == curso_id]

    def contar_activas_en_curso(self, curso_id: int) -> int:
        return sum(1 for i in self._datos.values() if i.curso_id == curso_id and i.estado == "ACTIVA")

    def actualizar_estado(self, inscripcion_id: int, nuevo_estado: str) -> Inscripcion:
        inscripcion = self._datos.get(inscripcion_id)
        if inscripcion is None:
            raise EntidadNoEncontradaError(f"Inscripción con id {inscripcion_id} no encontrada.")
        inscripcion.estado = nuevo_estado
        return inscripcion


class MemoriaCalificacionRepositorio(ICalificacionRepositorio):
    def __init__(self) -> None:
        self._datos: dict[int, Calificacion] = {}
        self._seq = 1

    def crear(self, entidad: Calificacion) -> Calificacion:
        for c in self._datos.values():
            if c.inscripcion_id == entidad.inscripcion_id and c.actividad.lower() == entidad.actividad.lower():
                raise ConflictoNegocioError("Ya existe esa actividad calificada en la inscripción.")
        entidad.id = self._seq
        self._datos[self._seq] = entidad
        self._seq += 1
        return entidad

    def obtener_por_id(self, entidad_id: int) -> Optional[Calificacion]:
        return self._datos.get(entidad_id)

    def listar_todos(self) -> list[Calificacion]:
        return list(self._datos.values())

    def listar_por_inscripcion(self, inscripcion_id: int) -> list[Calificacion]:
        return [c for c in self._datos.values() if c.inscripcion_id == inscripcion_id]

    def actualizar_nota(
        self,
        calificacion_id: int,
        nota: float,
        porcentaje: Optional[float] = None,
        observacion: Optional[str] = None,
    ) -> Calificacion:
        cal = self._datos.get(calificacion_id)
        if cal is None:
            raise EntidadNoEncontradaError(f"Calificación con id {calificacion_id} no encontrada.")
        cal.nota = nota
        if porcentaje is not None:
            cal.porcentaje = porcentaje
        if observacion is not None:
            cal.observacion = observacion
        return cal
