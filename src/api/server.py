"""Punto de entrada del servidor REST en Python puro."""

from __future__ import annotations

import os
from http.server import ThreadingHTTPServer

from dotenv import load_dotenv

from src.api.http_handler import construir_router, crear_handler_class
from src.container import construir_contenedor_sqlite


def crear_servidor(
    host: str = "127.0.0.1",
    port: int = 8000,
    db_path: str = "data/academico.db",
) -> ThreadingHTTPServer:
    contenedor = construir_contenedor_sqlite(db_path=db_path, inicializar=True)
    router = construir_router(contenedor)
    handler_cls = crear_handler_class(router)
    return ThreadingHTTPServer((host, port), handler_cls)


def main() -> None:
    load_dotenv()
    host = os.getenv("APP_HOST", "127.0.0.1")
    port = int(os.getenv("APP_PORT", "8000"))
    db_path = os.getenv("DB_PATH", "data/academico.db")

    servidor = crear_servidor(host=host, port=port, db_path=db_path)
    print(f"Servidor REST iniciado en http://{host}:{port} (BD: {db_path})")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
