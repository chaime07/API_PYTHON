"""Interfaces segregadas de repositorio (Interface Segregation & Dependency Inversion)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Generic, Optional, TypeVar

from src.domain.entities import (
    Aprendiz,
    Calificacion,
    Curso,
    Inscripcion,
    Modalidad,
    Profesor,
)

T = TypeVar("T")


class IRepositorioBase(ABC, Generic[T]):
    """Contrato mínimo común de lectura y creación."""

    @abstractmethod
    def crear(self, entidad: T) -> T:
        """Persiste una nueva entidad y retorna la instancia con su ID asignado."""

    @abstractmethod
    def obtener_por_id(self, entidad_id: int) -> Optional[T]:
        """Retorna una entidad por su identificador o None si no existe."""

    @abstractmethod
    def listar_todos(self) -> list[T]:
        """Lista todas las entidades registradas."""


class IProfesorRepositorio(IRepositorioBase[Profesor], ABC):
    @abstractmethod
    def buscar(self, criterio: str) -> list[Profesor]:
        """Busca profesores por nombre, apellido, documento o especialidad."""


class IAprendizRepositorio(IRepositorioBase[Aprendiz], ABC):
    @abstractmethod
    def buscar(self, criterio: str) -> list[Aprendiz]:
        """Busca aprendices por nombre, apellido, documento o código de ficha."""


class IModalidadRepositorio(IRepositorioBase[Modalidad], ABC):
    @abstractmethod
    def obtener_por_nombre(self, nombre: str) -> Optional[Modalidad]:
        """Busca una modalidad por nombre exacto."""


class ICursoRepositorio(IRepositorioBase[Curso], ABC):
    @abstractmethod
    def asignar_profesor(self, curso_id: int, profesor_id: int) -> Curso:
        """Asigna o actualiza el profesor responsable del curso."""


class IInscripcionRepositorio(IRepositorioBase[Inscripcion], ABC):
    @abstractmethod
    def listar_por_aprendiz(self, aprendiz_id: int) -> list[Inscripcion]:
        """Lista inscripciones de un aprendiz."""

    @abstractmethod
    def listar_por_curso(self, curso_id: int) -> list[Inscripcion]:
        """Lista inscripciones de un curso."""

    @abstractmethod
    def contar_activas_en_curso(self, curso_id: int) -> int:
        """Cuenta inscripciones en estado ACTIVA para control de cupo."""

    @abstractmethod
    def actualizar_estado(self, inscripcion_id: int, nuevo_estado: str) -> Inscripcion:
        """Actualiza el estado de una inscripción."""


class ICalificacionRepositorio(IRepositorioBase[Calificacion], ABC):
    @abstractmethod
    def listar_por_inscripcion(self, inscripcion_id: int) -> list[Calificacion]:
        """Lista calificaciones asociadas a una inscripción."""

    @abstractmethod
    def actualizar_nota(
        self,
        calificacion_id: int,
        nota: float,
        porcentaje: Optional[float] = None,
        observacion: Optional[str] = None,
    ) -> Calificacion:
        """Modifica una calificación existente."""
