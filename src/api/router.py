"""Enrutador HTTP manual con soporte para parámetros de ruta."""

from __future__ import annotations

import re
from typing import Any, Callable, Optional


HandlerFunc = Callable[..., tuple[int, Any]]


class Router:
    """Registra rutas HTTP y resuelve coincidencias con parámetros dinámicos."""

    def __init__(self) -> None:
        self._rutas: list[tuple[str, re.Pattern[str], HandlerFunc]] = []

    def agregar(self, metodo: str, patron: str, handler: HandlerFunc) -> None:
        regex_str = re.sub(r"\{([a-zA-Z_][a-zA-Z0-9_]*)\}", r"(?P<\1>[^/]+)", patron.rstrip("/") or "/")
        compilado = re.compile(f"^{regex_str}$")
        self._rutas.append((metodo.upper(), compilado, handler))

    def resolver(self, metodo: str, path: str) -> Optional[tuple[HandlerFunc, dict[str, str]]]:
        limpio = path.rstrip("/") or "/"
        for met, regex, handler in self._rutas:
            if met == metodo.upper():
                match = regex.match(limpio)
                if match:
                    return handler, match.groupdict()
        return None
