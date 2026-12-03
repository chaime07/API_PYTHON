"""Gestión de conexiones SQLite 3 y creación del esquema relacional."""

from __future__ import annotations

from contextlib import contextmanager
import sqlite3
from pathlib import Path
from typing import Iterator

RUTA_SCHEMA_DEFAULT = Path(__file__).resolve().parent.parent.parent / "sql" / "schema.sql"


class SQLiteConnectionManager:
    """Administra conexiones SQLite con claves foráneas habilitadas."""

    def __init__(self, db_path: str | Path = "data/academico.db") -> None:
        self._db_path = str(db_path)
        if self._db_path != ":memory:":
            Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)

    @property
    def db_path(self) -> str:
        return self._db_path

    @contextmanager
    def conectar(self) -> Iterator[sqlite3.Connection]:
        conexion = sqlite3.connect(self._db_path, check_same_thread=False)
        conexion.row_factory = sqlite3.Row
        try:
            conexion.execute("PRAGMA foreign_keys = ON;")
            yield conexion
            conexion.commit()
        except Exception:
            conexion.rollback()
            raise
        finally:
            conexion.close()

    def inicializar_esquema(self, schema_path: Path = RUTA_SCHEMA_DEFAULT) -> None:
        sql = schema_path.read_text(encoding="utf-8")
        with self.conectar() as conn:
            conn.executescript(sql)
