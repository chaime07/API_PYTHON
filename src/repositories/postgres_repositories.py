"""Implementaciones concretas de repositorios usando PostgreSQL (psycopg 3)."""

from __future__ import annotations

from typing import Any, Optional

import psycopg
from psycopg import errors as pg_errors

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
from src.repositories.postgres_connection import PostgresConnectionManager


def _manejar_pg_error(exc: psycopg.Error, contexto: str) -> None:
    if isinstance(exc, pg_errors.UniqueViolation):
        raise ConflictoNegocioError(f"Ya existe un registro con datos únicos repetidos en {contexto}.") from exc
    if isinstance(exc, pg_errors.ForeignKeyViolation):
        raise ConflictoNegocioError(f"Referencia foránea inválida en {contexto}.") from exc
    raise ConflictoNegocioError(f"Error de integridad en {contexto}: {exc}") from exc


def _fecha_str(valor: Any) -> str:
    return valor.isoformat()[:10] if hasattr(valor, "isoformat") else str(valor)[:10]


def _ts_str(valor: Any) -> str:
    return valor.strftime("%Y-%m-%d %H:%M:%S") if hasattr(valor, "strftime") else str(valor)


class PostgresProfesorRepositorio(IProfesorRepositorio):
    def __init__(self, conn_manager: PostgresConnectionManager) -> None:
        self._cm = conn_manager

    @staticmethod
    def _row_to_entity(row: dict[str, Any]) -> Profesor:
        return Profesor(
            entidad_id=row["id"],
            tipo_documento=row["tipo_documento"],
            numero_documento=row["numero_documento"],
            nombres=row["nombres"],
            apellidos=row["apellidos"],
            correo=row["correo"],
            telefono=row["telefono"] or "",
            activo=bool(row["activo"]),
            creado_en=_ts_str(row["creado_en"]),
            especialidad=row["especialidad"],
            titulo_academico=row["titulo_academico"],
            fecha_vinculacion=_fecha_str(row["fecha_vinculacion"]),
        )

    def crear(self, entidad: Profesor) -> Profesor:
        try:
            with self._cm.conectar() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO personas (tipo_documento, numero_documento, nombres, apellidos, correo, telefono, activo, creado_en)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        RETURNING id
                        """,
                        (
                            entidad.tipo_documento,
                            entidad.numero_documento,
                            entidad.nombres,
                            entidad.apellidos,
                            entidad.correo,
                            entidad.telefono,
                            entidad.activo,
                            entidad.creado_en,
                        ),
                    )
                    persona_id = cur.fetchone()["id"]
                    cur.execute(
                        """
                        INSERT INTO profesores (persona_id, especialidad, titulo_academico, fecha_vinculacion)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (persona_id, entidad.especialidad, entidad.titulo_academico, entidad.fecha_vinculacion),
                    )
                    entidad.id = persona_id
                    return entidad
        except psycopg.Error as exc:
            _manejar_pg_error(exc, "profesores")
            raise

    def obtener_por_id(self, entidad_id: int) -> Optional[Profesor]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.*, pr.especialidad, pr.titulo_academico, pr.fecha_vinculacion
                    FROM personas p
                    INNER JOIN profesores pr ON pr.persona_id = p.id
                    WHERE p.id = %s
                    """,
                    (entidad_id,),
                )
                row = cur.fetchone()
                return self._row_to_entity(row) if row else None

    def listar_todos(self) -> list[Profesor]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.*, pr.especialidad, pr.titulo_academico, pr.fecha_vinculacion
                    FROM personas p
                    INNER JOIN profesores pr ON pr.persona_id = p.id
                    ORDER BY p.id ASC
                    """
                )
                return [self._row_to_entity(r) for r in cur.fetchall()]

    def buscar(self, criterio: str) -> list[Profesor]:
        patron = f"%{criterio.strip()}%"
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.*, pr.especialidad, pr.titulo_academico, pr.fecha_vinculacion
                    FROM personas p
                    INNER JOIN profesores pr ON pr.persona_id = p.id
                    WHERE p.nombres ILIKE %s
                       OR p.apellidos ILIKE %s
                       OR p.numero_documento ILIKE %s
                       OR pr.especialidad ILIKE %s
                    ORDER BY p.id ASC
                    """,
                    (patron, patron, patron, patron),
                )
                return [self._row_to_entity(r) for r in cur.fetchall()]


class PostgresAprendizRepositorio(IAprendizRepositorio):
    def __init__(self, conn_manager: PostgresConnectionManager) -> None:
        self._cm = conn_manager

    @staticmethod
    def _row_to_entity(row: dict[str, Any]) -> Aprendiz:
        return Aprendiz(
            entidad_id=row["id"],
            tipo_documento=row["tipo_documento"],
            numero_documento=row["numero_documento"],
            nombres=row["nombres"],
            apellidos=row["apellidos"],
            correo=row["correo"],
            telefono=row["telefono"] or "",
            activo=bool(row["activo"]),
            creado_en=_ts_str(row["creado_en"]),
            codigo_ficha=row["codigo_ficha"],
            programa_formacion=row["programa_formacion"],
            fecha_ingreso=_fecha_str(row["fecha_ingreso"]),
        )

    def crear(self, entidad: Aprendiz) -> Aprendiz:
        try:
            with self._cm.conectar() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO personas (tipo_documento, numero_documento, nombres, apellidos, correo, telefono, activo, creado_en)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        RETURNING id
                        """,
                        (
                            entidad.tipo_documento,
                            entidad.numero_documento,
                            entidad.nombres,
                            entidad.apellidos,
                            entidad.correo,
                            entidad.telefono,
                            entidad.activo,
                            entidad.creado_en,
                        ),
                    )
                    persona_id = cur.fetchone()["id"]
                    cur.execute(
                        """
                        INSERT INTO aprendices (persona_id, codigo_ficha, programa_formacion, fecha_ingreso)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (persona_id, entidad.codigo_ficha, entidad.programa_formacion, entidad.fecha_ingreso),
                    )
                    entidad.id = persona_id
                    return entidad
        except psycopg.Error as exc:
            _manejar_pg_error(exc, "aprendices")
            raise

    def obtener_por_id(self, entidad_id: int) -> Optional[Aprendiz]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.*, a.codigo_ficha, a.programa_formacion, a.fecha_ingreso
                    FROM personas p
                    INNER JOIN aprendices a ON a.persona_id = p.id
                    WHERE p.id = %s
                    """,
                    (entidad_id,),
                )
                row = cur.fetchone()
                return self._row_to_entity(row) if row else None

    def listar_todos(self) -> list[Aprendiz]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.*, a.codigo_ficha, a.programa_formacion, a.fecha_ingreso
                    FROM personas p
                    INNER JOIN aprendices a ON a.persona_id = p.id
                    ORDER BY p.id ASC
                    """
                )
                return [self._row_to_entity(r) for r in cur.fetchall()]

    def buscar(self, criterio: str) -> list[Aprendiz]:
        patron = f"%{criterio.strip()}%"
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT p.*, a.codigo_ficha, a.programa_formacion, a.fecha_ingreso
                    FROM personas p
                    INNER JOIN aprendices a ON a.persona_id = p.id
                    WHERE p.nombres ILIKE %s
                       OR p.apellidos ILIKE %s
                       OR p.numero_documento ILIKE %s
                       OR a.codigo_ficha ILIKE %s
                    ORDER BY p.id ASC
                    """,
                    (patron, patron, patron, patron),
                )
                return [self._row_to_entity(r) for r in cur.fetchall()]


class PostgresModalidadRepositorio(IModalidadRepositorio):
    def __init__(self, conn_manager: PostgresConnectionManager) -> None:
        self._cm = conn_manager

    @staticmethod
    def _row_to_entity(row: dict[str, Any]) -> Modalidad:
        return Modalidad(
            entidad_id=row["id"],
            nombre=row["nombre"],
            descripcion=row["descripcion"],
            activo=bool(row["activo"]),
        )

    def crear(self, entidad: Modalidad) -> Modalidad:
        try:
            with self._cm.conectar() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO modalidades (nombre, descripcion, activo) VALUES (%s, %s, %s) RETURNING id",
                        (entidad.nombre, entidad.descripcion, entidad.activo),
                    )
                    entidad.id = cur.fetchone()["id"]
                    return entidad
        except psycopg.Error as exc:
            _manejar_pg_error(exc, "modalidades")
            raise

    def obtener_por_id(self, entidad_id: int) -> Optional[Modalidad]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM modalidades WHERE id = %s", (entidad_id,))
                row = cur.fetchone()
                return self._row_to_entity(row) if row else None

    def obtener_por_nombre(self, nombre: str) -> Optional[Modalidad]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM modalidades WHERE lower(nombre) = lower(%s)", (nombre.strip(),))
                row = cur.fetchone()
                return self._row_to_entity(row) if row else None

    def listar_todos(self) -> list[Modalidad]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM modalidades ORDER BY id ASC")
                return [self._row_to_entity(r) for r in cur.fetchall()]


class PostgresCursoRepositorio(ICursoRepositorio):
    def __init__(self, conn_manager: PostgresConnectionManager) -> None:
        self._cm = conn_manager

    @staticmethod
    def _row_to_entity(row: dict[str, Any]) -> Curso:
        return Curso(
            entidad_id=row["id"],
            codigo=row["codigo"],
            nombre=row["nombre"],
            descripcion=row["descripcion"],
            modalidad_id=row["modalidad_id"],
            profesor_id=row["profesor_id"],
            cupo_maximo=row["cupo_maximo"],
            fecha_inicio=_fecha_str(row["fecha_inicio"]),
            fecha_fin=_fecha_str(row["fecha_fin"]),
            activo=bool(row["activo"]),
        )

    def crear(self, entidad: Curso) -> Curso:
        try:
            with self._cm.conectar() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO cursos (codigo, nombre, descripcion, modalidad_id, profesor_id, cupo_maximo, fecha_inicio, fecha_fin, activo)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                        RETURNING id
                        """,
                        (
                            entidad.codigo,
                            entidad.nombre,
                            entidad.descripcion,
                            entidad.modalidad_id,
                            entidad.profesor_id,
                            entidad.cupo_maximo,
                            entidad.fecha_inicio,
                            entidad.fecha_fin,
                            entidad.activo,
                        ),
                    )
                    entidad.id = cur.fetchone()["id"]
                    return entidad
        except psycopg.Error as exc:
            _manejar_pg_error(exc, "cursos")
            raise

    def obtener_por_id(self, entidad_id: int) -> Optional[Curso]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM cursos WHERE id = %s", (entidad_id,))
                row = cur.fetchone()
                return self._row_to_entity(row) if row else None

    def listar_todos(self) -> list[Curso]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM cursos ORDER BY id ASC")
                return [self._row_to_entity(r) for r in cur.fetchall()]

    def asignar_profesor(self, curso_id: int, profesor_id: int) -> Curso:
        try:
            with self._cm.conectar() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "UPDATE cursos SET profesor_id = %s WHERE id = %s",
                        (profesor_id, curso_id),
                    )
                    if cur.rowcount == 0:
                        raise EntidadNoEncontradaError(f"Curso con id {curso_id} no encontrado.")
        except psycopg.Error as exc:
            _manejar_pg_error(exc, "cursos.profesor_id")
            raise
        actualizado = self.obtener_por_id(curso_id)
        assert actualizado is not None
        return actualizado


class PostgresInscripcionRepositorio(IInscripcionRepositorio):
    def __init__(self, conn_manager: PostgresConnectionManager) -> None:
        self._cm = conn_manager

    @staticmethod
    def _row_to_entity(row: dict[str, Any]) -> Inscripcion:
        return Inscripcion(
            entidad_id=row["id"],
            aprendiz_id=row["aprendiz_id"],
            curso_id=row["curso_id"],
            fecha_inscripcion=_fecha_str(row["fecha_inscripcion"]),
            estado=row["estado"],
        )

    def crear(self, entidad: Inscripcion) -> Inscripcion:
        try:
            with self._cm.conectar() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO inscripciones (aprendiz_id, curso_id, fecha_inscripcion, estado)
                        VALUES (%s, %s, %s, %s)
                        RETURNING id
                        """,
                        (entidad.aprendiz_id, entidad.curso_id, entidad.fecha_inscripcion, entidad.estado),
                    )
                    entidad.id = cur.fetchone()["id"]
                    return entidad
        except psycopg.Error as exc:
            _manejar_pg_error(exc, "inscripciones")
            raise

    def obtener_por_id(self, entidad_id: int) -> Optional[Inscripcion]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM inscripciones WHERE id = %s", (entidad_id,))
                row = cur.fetchone()
                return self._row_to_entity(row) if row else None

    def listar_todos(self) -> list[Inscripcion]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM inscripciones ORDER BY id ASC")
                return [self._row_to_entity(r) for r in cur.fetchall()]

    def listar_por_aprendiz(self, aprendiz_id: int) -> list[Inscripcion]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM inscripciones WHERE aprendiz_id = %s ORDER BY id ASC", (aprendiz_id,))
                return [self._row_to_entity(r) for r in cur.fetchall()]

    def listar_por_curso(self, curso_id: int) -> list[Inscripcion]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM inscripciones WHERE curso_id = %s ORDER BY id ASC", (curso_id,))
                return [self._row_to_entity(r) for r in cur.fetchall()]

    def contar_activas_en_curso(self, curso_id: int) -> int:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT COUNT(*) AS total FROM inscripciones WHERE curso_id = %s AND estado = 'ACTIVA'",
                    (curso_id,),
                )
                row = cur.fetchone()
                return int(row["total"]) if row else 0

    def actualizar_estado(self, inscripcion_id: int, nuevo_estado: str) -> Inscripcion:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("UPDATE inscripciones SET estado = %s WHERE id = %s", (nuevo_estado, inscripcion_id))
                if cur.rowcount == 0:
                    raise EntidadNoEncontradaError(f"Inscripción con id {inscripcion_id} no encontrada.")
        actualizada = self.obtener_por_id(inscripcion_id)
        assert actualizada is not None
        return actualizada


class PostgresCalificacionRepositorio(ICalificacionRepositorio):
    def __init__(self, conn_manager: PostgresConnectionManager) -> None:
        self._cm = conn_manager

    @staticmethod
    def _row_to_entity(row: dict[str, Any]) -> Calificacion:
        return Calificacion(
            entidad_id=row["id"],
            inscripcion_id=row["inscripcion_id"],
            actividad=row["actividad"],
            nota=float(row["nota"]),
            porcentaje=float(row["porcentaje"]),
            observacion=row["observacion"] or "",
            fecha_registro=_ts_str(row["fecha_registro"]),
        )

    def crear(self, entidad: Calificacion) -> Calificacion:
        try:
            with self._cm.conectar() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO calificaciones (inscripcion_id, actividad, nota, porcentaje, fecha_registro, observacion)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        RETURNING id
                        """,
                        (
                            entidad.inscripcion_id,
                            entidad.actividad,
                            entidad.nota,
                            entidad.porcentaje,
                            entidad.fecha_registro,
                            entidad.observacion,
                        ),
                    )
                    entidad.id = cur.fetchone()["id"]
                    return entidad
        except psycopg.Error as exc:
            _manejar_pg_error(exc, "calificaciones")
            raise

    def obtener_por_id(self, entidad_id: int) -> Optional[Calificacion]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM calificaciones WHERE id = %s", (entidad_id,))
                row = cur.fetchone()
                return self._row_to_entity(row) if row else None

    def listar_todos(self) -> list[Calificacion]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM calificaciones ORDER BY id ASC")
                return [self._row_to_entity(r) for r in cur.fetchall()]

    def listar_por_inscripcion(self, inscripcion_id: int) -> list[Calificacion]:
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT * FROM calificaciones WHERE inscripcion_id = %s ORDER BY id ASC",
                    (inscripcion_id,),
                )
                return [self._row_to_entity(r) for r in cur.fetchall()]

    def actualizar_nota(
        self,
        calificacion_id: int,
        nota: float,
        porcentaje: Optional[float] = None,
        observacion: Optional[str] = None,
    ) -> Calificacion:
        actual = self.obtener_por_id(calificacion_id)
        if actual is None:
            raise EntidadNoEncontradaError(f"Calificación con id {calificacion_id} no encontrada.")
        actual.nota = nota
        if porcentaje is not None:
            actual.porcentaje = porcentaje
        if observacion is not None:
            actual.observacion = observacion
        with self._cm.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE calificaciones
                    SET nota = %s, porcentaje = %s, observacion = %s
                    WHERE id = %s
                    """,
                    (actual.nota, actual.porcentaje, actual.observacion, calificacion_id),
                )
        return actual
