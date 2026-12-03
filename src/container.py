"""Contenedor de dependencias (Inyección de Dependencias / DIP)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from src.repositories.sqlite_connection import SQLiteConnectionManager
from src.repositories.sqlite_repositories import (
    SQLiteAprendizRepositorio,
    SQLiteCalificacionRepositorio,
    SQLiteCursoRepositorio,
    SQLiteInscripcionRepositorio,
    SQLiteModalidadRepositorio,
    SQLiteProfesorRepositorio,
)
from src.services.academico_services import (
    AprendizService,
    CalificacionService,
    CursoService,
    InscripcionService,
    ModalidadService,
    ProfesorService,
    RendimientoService,
)


@dataclass
class ContenedorServicios:
    profesor_service: ProfesorService
    aprendiz_service: AprendizService
    modalidad_service: ModalidadService
    curso_service: CursoService
    inscripcion_service: InscripcionService
    calificacion_service: CalificacionService
    rendimiento_service: RendimientoService
    conn_manager: SQLiteConnectionManager


def construir_contenedor_sqlite(
    db_path: str | Path = "data/academico.db",
    inicializar: bool = True,
) -> ContenedorServicios:
    conn_manager = SQLiteConnectionManager(db_path=db_path)
    if inicializar:
        conn_manager.inicializar_esquema()

    profesor_repo = SQLiteProfesorRepositorio(conn_manager)
    aprendiz_repo = SQLiteAprendizRepositorio(conn_manager)
    modalidad_repo = SQLiteModalidadRepositorio(conn_manager)
    curso_repo = SQLiteCursoRepositorio(conn_manager)
    inscripcion_repo = SQLiteInscripcionRepositorio(conn_manager)
    calificacion_repo = SQLiteCalificacionRepositorio(conn_manager)

    return ContenedorServicios(
        profesor_service=ProfesorService(profesor_repo),
        aprendiz_service=AprendizService(aprendiz_repo),
        modalidad_service=ModalidadService(modalidad_repo),
        curso_service=CursoService(curso_repo, modalidad_repo, profesor_repo),
        inscripcion_service=InscripcionService(inscripcion_repo, aprendiz_repo, curso_repo),
        calificacion_service=CalificacionService(calificacion_repo, inscripcion_repo),
        rendimiento_service=RendimientoService(
            inscripcion_repo, calificacion_repo, aprendiz_repo, curso_repo
        ),
        conn_manager=conn_manager,
    )
