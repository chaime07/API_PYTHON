"""Contenedor de dependencias (Inyección de Dependencias / DIP) para PostgreSQL y SQLite."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from src.repositories.postgres_connection import PostgresConnectionManager
from src.repositories.postgres_repositories import (
    PostgresAprendizRepositorio,
    PostgresCalificacionRepositorio,
    PostgresCursoRepositorio,
    PostgresInscripcionRepositorio,
    PostgresModalidadRepositorio,
    PostgresProfesorRepositorio,
)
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
    conn_manager: Any
    motor: str = "sqlite"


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
        motor="sqlite",
    )


def construir_contenedor_postgres(
    dbname: str,
    user: str,
    password: str,
    host: str = "localhost",
    port: int = 5432,
    inicializar: bool = True,
) -> ContenedorServicios:
    conn_manager = PostgresConnectionManager(
        dbname=dbname, user=user, password=password, host=host, port=port
    )
    if inicializar:
        conn_manager.inicializar_esquema()

    profesor_repo = PostgresProfesorRepositorio(conn_manager)
    aprendiz_repo = PostgresAprendizRepositorio(conn_manager)
    modalidad_repo = PostgresModalidadRepositorio(conn_manager)
    curso_repo = PostgresCursoRepositorio(conn_manager)
    inscripcion_repo = PostgresInscripcionRepositorio(conn_manager)
    calificacion_repo = PostgresCalificacionRepositorio(conn_manager)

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
        motor="postgres",
    )


def construir_contenedor_desde_env(inicializar: bool = True) -> ContenedorServicios:
    motor = os.getenv("DB_ENGINE", "postgres").strip().lower()
    if motor == "sqlite":
        return construir_contenedor_sqlite(
            db_path=os.getenv("DB_PATH", "data/academico.db"),
            inicializar=inicializar,
        )
    return construir_contenedor_postgres(
        dbname=os.getenv("DB_NAME", "api_django_db"),
        user=os.getenv("DB_USER", "api_user"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        inicializar=inicializar,
    )
