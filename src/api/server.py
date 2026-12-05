"""Punto de entrada del servidor REST y Web en Python puro."""

from __future__ import annotations

import os
from http.server import ThreadingHTTPServer
from typing import Optional

from dotenv import load_dotenv

from src.api.http_handler import construir_router, crear_handler_class
from src.container import ContenedorServicios, construir_contenedor_desde_env, construir_contenedor_sqlite


def crear_servidor(
    host: str = "127.0.0.1",
    port: int = 8000,
    db_path: Optional[str] = None,
    contenedor: Optional[ContenedorServicios] = None,
) -> ThreadingHTTPServer:
    if contenedor is None:
        if db_path is not None:
            contenedor = construir_contenedor_sqlite(db_path=db_path, inicializar=True)
        else:
            contenedor = construir_contenedor_desde_env(inicializar=True)
    router = construir_router(contenedor)
    handler_cls = crear_handler_class(router)
    return ThreadingHTTPServer((host, port), handler_cls)


def main() -> None:
    load_dotenv()
    host = os.getenv("APP_HOST", "127.0.0.1")
    port = int(os.getenv("APP_PORT", "8000"))

    contenedor = construir_contenedor_desde_env(inicializar=True)
    servidor = crear_servidor(host=host, port=port, contenedor=contenedor)
    print(f"Servidor Web y API REST iniciado en http://{host}:{port} (BD: {contenedor.motor})")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    main()
