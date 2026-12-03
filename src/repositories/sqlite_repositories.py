"""Implementaciones concretas de repositorios usando SQLite 3."""

from __future__ import annotations

import sqlite3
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
from src.repositories.sqlite_connection import SQLiteConnectionManager


def _manejar_integrity_error(exc: sqlite3.IntegrityError, contexto: str) -> None:
    mensaje = str(exc).lower()
    if "unique" in mensaje:
        raise ConflictoNegocioError(f"Ya existe un registro con datos únicos repetidos en {contexto}.") from exc
    if "foreign key" in mensaje:
        raise ConflictoNegocioError(f"Referencia foránea inválida en {contexto}.") from exc
    raise ConflictoNegocioError(f"Error de integridad en {contexto}: {exc}") from exc


class SQLiteProfesorRepositorio(IProfesorRepositorio):
    def __init__(self, conn_manager: SQLiteConnectionManager) -> None:
        self._cm = conn_manager

    @staticmethod
    def _row_to_entity(row: sqlite3.Row) -> Profesor:
        return Profesor(
            entidad_id=row["id"],
            tipo_documento=row["tipo_documento"],
            numero_documento=row["numero_documento"],
            nombres=row["nombres"],
            apellidos=row["apellidos"],
            correo=row["correo"],
            telefono=row["telefono"] or "",
            activo=bool(row["activo"]),
            creado_en=row["creado_en"],
            especialidad=row["especialidad"],
            titulo_academico=row["titulo_academico"],
            fecha_vinculacion=row["fecha_vinculacion"],
        )

    def crear(self, entidad: Profesor) -> Profesor:
        try:
            with self._cm.conectar() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO personas (tipo_documento, numero_documento, nombres, apellidos, correo, telefono, activo, creado_en)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        entidad.tipo_documento,
                        entidad.numero_documento,
                        entidad.nombres,
                        entidad.apellidos,
                        entidad.correo,
                        entidad.telefono,
                        int(entidad.activo),
                        entidad.creado_en,
                    ),
                )
                persona_id = cur.lastrowid
                conn.execute(
                    """
                    INSERT INTO profesores (persona_id, especialidad, titulo_academico, fecha_vinculacion)
                    VALUES (?, ?, ?, ?)
                    """,
                    (persona_id, entidad.especialidad, entidad.titulo_academico, entidad.fecha_vinculacion),
                )
                entidad.id = persona_id
                return entidad
        except sqlite3.IntegrityError as exc:
            _manejar_integrity_error(exc, "profesores")
            raise

    def obtener_por_id(self, entidad_id: int) -> Optional[Profesor]:
        with self._cm.conectar() as conn:
            row = conn.execute(
                """
                SELECT p.*, pr.especialidad, pr.titulo_academico, pr.fecha_vinculacion
                FROM personas p
                INNER JOIN profesores pr ON pr.persona_id = p.id
                WHERE p.id = ?
                """,
                (entidad_id,),
            ).fetchone()
            return self._row_to_entity(row) if row else None

    def listar_todos(self) -> list[Profesor]:
        with self._cm.conectar() as conn:
            rows = conn.execute(
                """
                SELECT p.*, pr.especialidad, pr.titulo_academico, pr.fecha_vinculacion
                FROM personas p
                INNER JOIN profesores pr ON pr.persona_id = p.id
                ORDER BY p.id ASC
                """
            ).fetchall()
            return [self._row_to_entity(r) for r in rows]

    def buscar(self, criterio: str) -> list[Profesor]:
        patron = f"%{criterio.strip()}%"
        with self._cm.conectar() as conn:
            rows = conn.execute(
                """
                SELECT p.*, pr.especialidad, pr.titulo_academico, pr.fecha_vinculacion
                FROM personas p
                INNER JOIN profesores pr ON pr.persona_id = p.id
                WHERE p.nombres LIKE ?
                   OR p.apellidos LIKE ?
                   OR p.numero_documento LIKE ?
                   OR pr.especialidad LIKE ?
                ORDER BY p.id ASC
                """,
                (patron, patron, patron, patron),
            ).fetchall()
            return [self._row_to_entity(r) for r in rows]


class SQLiteAprendizRepositorio(IAprendizRepositorio):
    def __init__(self, conn_manager: SQLiteConnectionManager) -> None:
        self._cm = conn_manager

    @staticmethod
    def _row_to_entity(row: sqlite3.Row) -> Aprendiz:
        return Aprendiz(
            entidad_id=row["id"],
            tipo_documento=row["tipo_documento"],
            numero_documento=row["numero_documento"],
            nombres=row["nombres"],
            apellidos=row["apellidos"],
            correo=row["correo"],
            telefono=row["telefono"] or "",
            activo=bool(row["activo"]),
            creado_en=row["creado_en"],
            codigo_ficha=row["codigo_ficha"],
            programa_formacion=row["programa_formacion"],
            fecha_ingreso=row["fecha_ingreso"],
        )

    def crear(self, entidad: Aprendiz) -> Aprendiz:
        try:
            with self._cm.conectar() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO personas (tipo_documento, numero_documento, nombres, apellidos, correo, telefono, activo, creado_en)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        entidad.tipo_documento,
                        entidad.numero_documento,
                        entidad.nombres,
                        entidad.apellidos,
                        entidad.correo,
                        entidad.telefono,
                        int(entidad.activo),
                        entidad.creado_en,
                    ),
                )
                persona_id = cur.lastrowid
                conn.execute(
                    """
                    INSERT INTO aprendices (persona_id, codigo_ficha, programa_formacion, fecha_ingreso)
                    VALUES (?, ?, ?, ?)
                    """,
                    (persona_id, entidad.codigo_ficha, entidad.programa_formacion, entidad.fecha_ingreso),
                )
                entidad.id = persona_id
                return entidad
        except sqlite3.IntegrityError as exc:
            _manejar_integrity_error(exc, "aprendices")
            raise

    def obtener_por_id(self, entidad_id: int) -> Optional[Aprendiz]:
        with self._cm.conectar() as conn:
            row = conn.execute(
                """
                SELECT p.*, a.codigo_ficha, a.programa_formacion, a.fecha_ingreso
                FROM personas p
                INNER JOIN aprendices a ON a.persona_id = p.id
                WHERE p.id = ?
                """,
                (entidad_id,),
            ).fetchone()
            return self._row_to_entity(row) if row else None

    def listar_todos(self) -> list[Aprendiz]:
        with self._cm.conectar() as conn:
            rows = conn.execute(
                """
                SELECT p.*, a.codigo_ficha, a.programa_formacion, a.fecha_ingreso
                FROM personas p
                INNER JOIN aprendices a ON a.persona_id = p.id
                ORDER BY p.id ASC
                """
            ).fetchall()
            return [self._row_to_entity(r) for r in rows]

    def buscar(self, criterio: str) -> list[Aprendiz]:
        patron = f"%{criterio.strip()}%"
        with self._cm.conectar() as conn:
            rows = conn.execute(
                """
                SELECT p.*, a.codigo_ficha, a.programa_formacion, a.fecha_ingreso
                FROM personas p
                INNER JOIN aprendices a ON a.persona_id = p.id
                WHERE p.nombres LIKE ?
                   OR p.apellidos LIKE ?
                   OR p.numero_documento LIKE ?
                   OR a.codigo_ficha LIKE ?
                ORDER BY p.id ASC
                """,
                (patron, patron, patron, patron),
            ).fetchall()
            return [self._row_to_entity(r) for r in rows]


class SQLiteModalidadRepositorio(IModalidadRepositorio):
    def __init__(self, conn_manager: SQLiteConnectionManager) -> None:
        self._cm = conn_manager

    @staticmethod
    def _row_to_entity(row: sqlite3.Row) -> Modalidad:
        return Modalidad(
            entidad_id=row["id"],
            nombre=row["nombre"],
            descripcion=row["descripcion"],
            activo=bool(row["activo"]),
        )

    def crear(self, entidad: Modalidad) -> Modalidad:
        try:
            with self._cm.conectar() as conn:
                cur = conn.execute(
                    "INSERT INTO modalidades (nombre, descripcion, activo) VALUES (?, ?, ?)",
                    (entidad.nombre, entidad.descripcion, int(entidad.activo)),
                )
                entidad.id = cur.lastrowid
                return entidad
        except sqlite3.IntegrityError as exc:
            _manejar_integrity_error(exc, "modalidades")
            raise

    def obtener_por_id(self, entidad_id: int) -> Optional[Modalidad]:
        with self._cm.conectar() as conn:
            row = conn.execute("SELECT * FROM modalidades WHERE id = ?", (entidad_id,)).fetchone()
            return self._row_to_entity(row) if row else None

    def obtener_por_nombre(self, nombre: str) -> Optional[Modalidad]:
        with self._cm.conectar() as conn:
            row = conn.execute("SELECT * FROM modalidades WHERE lower(nombre) = lower(?)", (nombre.strip(),)).fetchone()
            return self._row_to_entity(row) if row else None

    def listar_todos(self) -> list[Modalidad]:
        with self._cm.conectar() as conn:
            rows = conn.execute("SELECT * FROM modalidades ORDER BY id ASC").fetchall()
            return [self._row_to_entity(r) for r in rows]


class SQLiteCursoRepositorio(ICursoRepositorio):
    def __init__(self, conn_manager: SQLiteConnectionManager) -> None:
        self._cm = conn_manager

    @staticmethod
    def _row_to_entity(row: sqlite3.Row) -> Curso:
        return Curso(
            entidad_id=row["id"],
            codigo=row["codigo"],
            nombre=row["nombre"],
            descripcion=row["descripcion"],
            modalidad_id=row["modalidad_id"],
            profesor_id=row["profesor_id"],
            cupo_maximo=row["cupo_maximo"],
            fecha_inicio=row["fecha_inicio"],
            fecha_fin=row["fecha_fin"],
            activo=bool(row["activo"]),
        )

    def crear(self, entidad: Curso) -> Curso:
        try:
            with self._cm.conectar() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO cursos (codigo, nombre, descripcion, modalidad_id, profesor_id, cupo_maximo, fecha_inicio, fecha_fin, activo)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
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
                        int(entidad.activo),
                    ),
                )
                entidad.id = cur.lastrowid
                return entidad
        except sqlite3.IntegrityError as exc:
            _manejar_integrity_error(exc, "cursos")
            raise

    def obtener_por_id(self, entidad_id: int) -> Optional[Curso]:
        with self._cm.conectar() as conn:
            row = conn.execute("SELECT * FROM cursos WHERE id = ?", (entidad_id,)).fetchone()
            return self._row_to_entity(row) if row else None

    def listar_todos(self) -> list[Curso]:
        with self._cm.conectar() as conn:
            rows = conn.execute("SELECT * FROM cursos ORDER BY id ASC").fetchall()
            return [self._row_to_entity(r) for r in rows]

    def asignar_profesor(self, curso_id: int, profesor_id: int) -> Curso:
        try:
            with self._cm.conectar() as conn:
                cur = conn.execute(
                    "UPDATE cursos SET profesor_id = ? WHERE id = ?",
                    (profesor_id, curso_id),
                )
                if cur.rowcount == 0:
                    raise EntidadNoEncontradaError(f"Curso con id {curso_id} no encontrado.")
        except sqlite3.IntegrityError as exc:
            _manejar_integrity_error(exc, "cursos.profesor_id")
            raise
        actualizado = self.obtener_por_id(curso_id)
        assert actualizado is not None
        return actualizado


class SQLiteInscripcionRepositorio(IInscripcionRepositorio):
    def __init__(self, conn_manager: SQLiteConnectionManager) -> None:
        self._cm = conn_manager

    @staticmethod
    def _row_to_entity(row: sqlite3.Row) -> Inscripcion:
        return Inscripcion(
            entidad_id=row["id"],
            aprendiz_id=row["aprendiz_id"],
            curso_id=row["curso_id"],
            fecha_inscripcion=row["fecha_inscripcion"],
            estado=row["estado"],
        )

    def crear(self, entidad: Inscripcion) -> Inscripcion:
        try:
            with self._cm.conectar() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO inscripciones (aprendiz_id, curso_id, fecha_inscripcion, estado)
                    VALUES (?, ?, ?, ?)
                    """,
                    (entidad.aprendiz_id, entidad.curso_id, entidad.fecha_inscripcion, entidad.estado),
                )
                entidad.id = cur.lastrowid
                return entidad
        except sqlite3.IntegrityError as exc:
            _manejar_integrity_error(exc, "inscripciones")
            raise

    def obtener_por_id(self, entidad_id: int) -> Optional[Inscripcion]:
        with self._cm.conectar() as conn:
            row = conn.execute("SELECT * FROM inscripciones WHERE id = ?", (entidad_id,)).fetchone()
            return self._row_to_entity(row) if row else None

    def listar_todos(self) -> list[Inscripcion]:
        with self._cm.conectar() as conn:
            rows = conn.execute("SELECT * FROM inscripciones ORDER BY id ASC").fetchall()
            return [self._row_to_entity(r) for r in rows]

    def listar_por_aprendiz(self, aprendiz_id: int) -> list[Inscripcion]:
        with self._cm.conectar() as conn:
            rows = conn.execute(
                "SELECT * FROM inscripciones WHERE aprendiz_id = ? ORDER BY id ASC",
                (aprendiz_id,),
            ).fetchall()
            return [self._row_to_entity(r) for r in rows]

    def listar_por_curso(self, curso_id: int) -> list[Inscripcion]:
        with self._cm.conectar() as conn:
            rows = conn.execute(
                "SELECT * FROM inscripciones WHERE curso_id = ? ORDER BY id ASC",
                (curso_id,),
            ).fetchall()
            return [self._row_to_entity(r) for r in rows]

    def contar_activas_en_curso(self, curso_id: int) -> int:
        with self._cm.conectar() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS total FROM inscripciones WHERE curso_id = ? AND estado = 'ACTIVA'",
                (curso_id,),
            ).fetchone()
            return int(row["total"]) if row else 0

    def actualizar_estado(self, inscripcion_id: int, nuevo_estado: str) -> Inscripcion:
        with self._cm.conectar() as conn:
            cur = conn.execute(
                "UPDATE inscripciones SET estado = ? WHERE id = ?",
                (nuevo_estado, inscripcion_id),
            )
            if cur.rowcount == 0:
                raise EntidadNoEncontradaError(f"Inscripción con id {inscripcion_id} no encontrada.")
        actualizada = self.obtener_por_id(inscripcion_id)
        assert actualizada is not None
        return actualizada


class SQLiteCalificacionRepositorio(ICalificacionRepositorio):
    def __init__(self, conn_manager: SQLiteConnectionManager) -> None:
        self._cm = conn_manager

    @staticmethod
    def _row_to_entity(row: sqlite3.Row) -> Calificacion:
        return Calificacion(
            entidad_id=row["id"],
            inscripcion_id=row["inscripcion_id"],
            actividad=row["actividad"],
            nota=row["nota"],
            porcentaje=row["porcentaje"],
            observacion=row["observacion"] or "",
            fecha_registro=row["fecha_registro"],
        )

    def crear(self, entidad: Calificacion) -> Calificacion:
        try:
            with self._cm.conectar() as conn:
                cur = conn.execute(
                    """
                    INSERT INTO calificaciones (inscripcion_id, actividad, nota, porcentaje, fecha_registro, observacion)
                    VALUES (?, ?, ?, ?, ?, ?)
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
                entidad.id = cur.lastrowid
                return entidad
        except sqlite3.IntegrityError as exc:
            _manejar_integrity_error(exc, "calificaciones")
            raise

    def obtener_por_id(self, entidad_id: int) -> Optional[Calificacion]:
        with self._cm.conectar() as conn:
            row = conn.execute("SELECT * FROM calificaciones WHERE id = ?", (entidad_id,)).fetchone()
            return self._row_to_entity(row) if row else None

    def listar_todos(self) -> list[Calificacion]:
        with self._cm.conectar() as conn:
            rows = conn.execute("SELECT * FROM calificaciones ORDER BY id ASC").fetchall()
            return [self._row_to_entity(r) for r in rows]

    def listar_por_inscripcion(self, inscripcion_id: int) -> list[Calificacion]:
        with self._cm.conectar() as conn:
            rows = conn.execute(
                "SELECT * FROM calificaciones WHERE inscripcion_id = ? ORDER BY id ASC",
                (inscripcion_id,),
            ).fetchall()
            return [self._row_to_entity(r) for r in rows]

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
            conn.execute(
                """
                UPDATE calificaciones
                SET nota = ?, porcentaje = ?, observacion = ?
                WHERE id = ?
                """,
                (actual.nota, actual.porcentaje, actual.observacion, calificacion_id),
            )
        return actual
