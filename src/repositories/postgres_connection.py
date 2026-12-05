"""Gestión de conexiones PostgreSQL usando psycopg 3."""

from __future__ import annotations

from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

import psycopg
from psycopg.rows import dict_row

RUTA_SCHEMA_POSTGRES = Path(__file__).resolve().parent.parent.parent / "sql" / "schema_postgres.sql"


class PostgresConnectionManager:
    """Administra conexiones a PostgreSQL con transacciones y dict_row."""

    def __init__(
        self,
        dbname: str,
        user: str,
        password: str,
        host: str = "localhost",
        port: int = 5432,
    ) -> None:
        self._conninfo = {
            "dbname": dbname,
            "user": user,
            "password": password,
            "host": host,
            "port": port,
        }

    @contextmanager
    def conectar(self) -> Iterator[psycopg.Connection]:
        conn = psycopg.connect(**self._conninfo, row_factory=dict_row)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def inicializar_esquema(self, schema_path: Path = RUTA_SCHEMA_POSTGRES) -> None:
        sql = schema_path.read_text(encoding="utf-8")
        with self.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
