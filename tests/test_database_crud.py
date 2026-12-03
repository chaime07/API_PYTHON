"""Pruebas directas de base de datos SQLite: esquema, restricciones y CRUD SQL."""

import sqlite3
import tempfile
import unittest
from pathlib import Path

from src.repositories.sqlite_connection import SQLiteConnectionManager

ROOT = Path(__file__).resolve().parent.parent


class TestDatabaseCRUD(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test_academico.db"
        self.cm = SQLiteConnectionManager(self.db_path)
        self.cm.inicializar_esquema()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_seed_y_crud_sql_funcionan(self) -> None:
        seed_sql = (ROOT / "sql" / "seed.sql").read_text(encoding="utf-8")
        crud_sql = (ROOT / "sql" / "crud_pruebas.sql").read_text(encoding="utf-8")
        with self.cm.conectar() as conn:
            conn.executescript(seed_sql)
            conn.executescript(crud_sql)
            total_profesores = conn.execute("SELECT COUNT(*) FROM profesores").fetchone()[0]
            total_aprendices = conn.execute("SELECT COUNT(*) FROM aprendices").fetchone()[0]
            self.assertEqual(total_profesores, 2)
            self.assertEqual(total_aprendices, 2)

    def test_restricciones_integridad_referencial_y_check(self) -> None:
        with self.cm.conectar() as conn:
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute(
                    "INSERT INTO inscripciones (aprendiz_id, curso_id) VALUES (999, 999)"
                )
            conn.execute("INSERT INTO modalidades (nombre) VALUES ('Titulada')")
            with self.assertRaises(sqlite3.IntegrityError):
                conn.execute(
                    """
                    INSERT INTO cursos (codigo, nombre, modalidad_id, cupo_maximo, fecha_inicio, fecha_fin)
                    VALUES ('C-1', 'Curso Inválido', 1, 0, '2026-01-01', '2026-02-01')
                    """
                )


if __name__ == "__main__":
    unittest.main()
