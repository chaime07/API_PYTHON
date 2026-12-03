"""Entidades de dominio aplicando los 4 pilares de POO (Abstracción, Encapsulamiento, Herencia, Polimorfismo)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import date, datetime
from typing import Any, Optional

from src.domain.exceptions import ValidacionError

TIPOS_DOCUMENTO_VALIDOS = ("CC", "TI", "CE", "PAS", "PPT")
ESTADOS_INSCRIPCION_VALIDOS = ("ACTIVA", "FINALIZADA", "RETIRADA", "ANULADA")


def _validar_texto_no_vacio(valor: str, campo: str) -> str:
    if not isinstance(valor, str) or not valor.strip():
        raise ValidacionError(f"El campo '{campo}' es obligatorio y no puede estar vacío.")
    return valor.strip()


def _validar_fecha_iso(valor: str, campo: str) -> str:
    texto = _validar_texto_no_vacio(valor, campo)
    try:
        date.fromisoformat(texto[:10])
    except ValueError as exc:
        raise ValidacionError(f"El campo '{campo}' debe tener formato ISO YYYY-MM-DD.") from exc
    return texto[:10]


class EntidadBase(ABC):
    """Clase base abstracta que define el contrato común de todas las entidades."""

    def __init__(self, entidad_id: Optional[int] = None) -> None:
        self._id = entidad_id

    @property
    def id(self) -> Optional[int]:
        return self._id

    @id.setter
    def id(self, valor: Optional[int]) -> None:
        if valor is not None and (not isinstance(valor, int) or valor <= 0):
            raise ValidacionError("El identificador debe ser un entero positivo.")
        self._id = valor

    @abstractmethod
    def validar(self) -> None:
        """Valida las invariantes de la entidad."""

    @abstractmethod
    def to_dict(self) -> dict[str, Any]:
        """Serializa la entidad a un diccionario JSON-compatible."""


class Persona(EntidadBase):
    """Entidad base para personas del sistema académico (Profesores y Aprendices)."""

    def __init__(
        self,
        tipo_documento: str,
        numero_documento: str,
        nombres: str,
        apellidos: str,
        correo: str,
        telefono: str = "",
        activo: bool = True,
        creado_en: Optional[str] = None,
        entidad_id: Optional[int] = None,
    ) -> None:
        super().__init__(entidad_id=entidad_id)
        self.tipo_documento = tipo_documento
        self.numero_documento = numero_documento
        self.nombres = nombres
        self.apellidos = apellidos
        self.correo = correo
        self.telefono = telefono or ""
        self._activo = bool(activo)
        self._creado_en = creado_en or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def tipo_documento(self) -> str:
        return self._tipo_documento

    @tipo_documento.setter
    def tipo_documento(self, valor: str) -> None:
        limpio = _validar_texto_no_vacio(valor, "tipo_documento").upper()
        if limpio not in TIPOS_DOCUMENTO_VALIDOS:
            raise ValidacionError(
                f"tipo_documento inválido '{limpio}'. Valores permitidos: {', '.join(TIPOS_DOCUMENTO_VALIDOS)}."
            )
        self._tipo_documento = limpio

    @property
    def numero_documento(self) -> str:
        return self._numero_documento

    @numero_documento.setter
    def numero_documento(self, valor: str) -> None:
        self._numero_documento = _validar_texto_no_vacio(valor, "numero_documento")

    @property
    def nombres(self) -> str:
        return self._nombres

    @nombres.setter
    def nombres(self, valor: str) -> None:
        self._nombres = _validar_texto_no_vacio(valor, "nombres")

    @property
    def apellidos(self) -> str:
        return self._apellidos

    @apellidos.setter
    def apellidos(self, valor: str) -> None:
        self._apellidos = _validar_texto_no_vacio(valor, "apellidos")

    @property
    def nombre_completo(self) -> str:
        return f"{self._nombres} {self._apellidos}"

    @property
    def correo(self) -> str:
        return self._correo

    @correo.setter
    def correo(self, valor: str) -> None:
        limpio = _validar_texto_no_vacio(valor, "correo").lower()
        if "@" not in limpio or "." not in limpio.split("@")[-1]:
            raise ValidacionError("El correo electrónico no tiene un formato válido.")
        self._correo = limpio

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, valor: str) -> None:
        self._telefono = valor.strip() if isinstance(valor, str) else ""

    @property
    def activo(self) -> bool:
        return self._activo

    @activo.setter
    def activo(self, valor: bool) -> None:
        self._activo = bool(valor)

    @property
    def creado_en(self) -> str:
        return self._creado_en

    def obtener_rol(self) -> str:
        """Método polimórfico sobrescrito por las subclases."""
        return "PERSONA"

    def resumen(self) -> str:
        """Representación polimórfica legible."""
        return f"[{self.obtener_rol()}] {self.nombre_completo} ({self.tipo_documento} {self.numero_documento})"

    def validar(self) -> None:
        _ = (self._tipo_documento, self._numero_documento, self._nombres, self._apellidos, self._correo)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "rol": self.obtener_rol(),
            "tipo_documento": self.tipo_documento,
            "numero_documento": self.numero_documento,
            "nombres": self.nombres,
            "apellidos": self.apellidos,
            "nombre_completo": self.nombre_completo,
            "correo": self.correo,
            "telefono": self.telefono,
            "activo": self.activo,
            "creado_en": self.creado_en,
        }


class Profesor(Persona):
    """Especialización de Persona para docentes responsables de cursos."""

    def __init__(
        self,
        tipo_documento: str,
        numero_documento: str,
        nombres: str,
        apellidos: str,
        correo: str,
        especialidad: str,
        titulo_academico: str,
        fecha_vinculacion: str,
        telefono: str = "",
        activo: bool = True,
        creado_en: Optional[str] = None,
        entidad_id: Optional[int] = None,
    ) -> None:
        super().__init__(
            tipo_documento=tipo_documento,
            numero_documento=numero_documento,
            nombres=nombres,
            apellidos=apellidos,
            correo=correo,
            telefono=telefono,
            activo=activo,
            creado_en=creado_en,
            entidad_id=entidad_id,
        )
        self.especialidad = especialidad
        self.titulo_academico = titulo_academico
        self.fecha_vinculacion = fecha_vinculacion

    @property
    def especialidad(self) -> str:
        return self._especialidad

    @especialidad.setter
    def especialidad(self, valor: str) -> None:
        self._especialidad = _validar_texto_no_vacio(valor, "especialidad")

    @property
    def titulo_academico(self) -> str:
        return self._titulo_academico

    @titulo_academico.setter
    def titulo_academico(self, valor: str) -> None:
        self._titulo_academico = _validar_texto_no_vacio(valor, "titulo_academico")

    @property
    def fecha_vinculacion(self) -> str:
        return self._fecha_vinculacion

    @fecha_vinculacion.setter
    def fecha_vinculacion(self, valor: str) -> None:
        self._fecha_vinculacion = _validar_fecha_iso(valor, "fecha_vinculacion")

    def obtener_rol(self) -> str:
        return "PROFESOR"

    def resumen(self) -> str:
        return f"{super().resumen()} - Especialidad: {self.especialidad}"

    def to_dict(self) -> dict[str, Any]:
        datos = super().to_dict()
        datos.update(
            {
                "especialidad": self.especialidad,
                "titulo_academico": self.titulo_academico,
                "fecha_vinculacion": self.fecha_vinculacion,
            }
        )
        return datos


class Aprendiz(Persona):
    """Especialización de Persona para aprendices en formación titulada o complementaria."""

    def __init__(
        self,
        tipo_documento: str,
        numero_documento: str,
        nombres: str,
        apellidos: str,
        correo: str,
        codigo_ficha: str,
        programa_formacion: str,
        fecha_ingreso: str,
        telefono: str = "",
        activo: bool = True,
        creado_en: Optional[str] = None,
        entidad_id: Optional[int] = None,
    ) -> None:
        super().__init__(
            tipo_documento=tipo_documento,
            numero_documento=numero_documento,
            nombres=nombres,
            apellidos=apellidos,
            correo=correo,
            telefono=telefono,
            activo=activo,
            creado_en=creado_en,
            entidad_id=entidad_id,
        )
        self.codigo_ficha = codigo_ficha
        self.programa_formacion = programa_formacion
        self.fecha_ingreso = fecha_ingreso

    @property
    def codigo_ficha(self) -> str:
        return self._codigo_ficha

    @codigo_ficha.setter
    def codigo_ficha(self, valor: str) -> None:
        self._codigo_ficha = _validar_texto_no_vacio(valor, "codigo_ficha")

    @property
    def programa_formacion(self) -> str:
        return self._programa_formacion

    @programa_formacion.setter
    def programa_formacion(self, valor: str) -> None:
        self._programa_formacion = _validar_texto_no_vacio(valor, "programa_formacion")

    @property
    def fecha_ingreso(self) -> str:
        return self._fecha_ingreso

    @fecha_ingreso.setter
    def fecha_ingreso(self, valor: str) -> None:
        self._fecha_ingreso = _validar_fecha_iso(valor, "fecha_ingreso")

    def obtener_rol(self) -> str:
        return "APRENDIZ"

    def resumen(self) -> str:
        return f"{super().resumen()} - Ficha: {self.codigo_ficha}"

    def to_dict(self) -> dict[str, Any]:
        datos = super().to_dict()
        datos.update(
            {
                "codigo_ficha": self.codigo_ficha,
                "programa_formacion": self.programa_formacion,
                "fecha_ingreso": self.fecha_ingreso,
            }
        )
        return datos


class Modalidad(EntidadBase):
    """Entidad de catálogo para modalidades académicas."""

    def __init__(
        self,
        nombre: str,
        descripcion: str = "",
        activo: bool = True,
        entidad_id: Optional[int] = None,
    ) -> None:
        super().__init__(entidad_id=entidad_id)
        self.nombre = nombre
        self.descripcion = descripcion or ""
        self.activo = bool(activo)

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        self._nombre = _validar_texto_no_vacio(valor, "nombre")

    def validar(self) -> None:
        _ = self._nombre

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "activo": self.activo,
        }


class Curso(EntidadBase):
    """Entidad que representa un curso académico ofertado."""

    def __init__(
        self,
        codigo: str,
        nombre: str,
        modalidad_id: int,
        cupo_maximo: int,
        fecha_inicio: str,
        fecha_fin: str,
        descripcion: str = "",
        profesor_id: Optional[int] = None,
        activo: bool = True,
        entidad_id: Optional[int] = None,
    ) -> None:
        super().__init__(entidad_id=entidad_id)
        self.codigo = codigo
        self.nombre = nombre
        self.descripcion = descripcion or ""
        self.modalidad_id = int(modalidad_id)
        self.profesor_id = int(profesor_id) if profesor_id is not None else None
        self.cupo_maximo = cupo_maximo
        self.fecha_inicio = fecha_inicio
        self.fecha_fin = fecha_fin
        self.activo = bool(activo)
        self.validar()

    @property
    def codigo(self) -> str:
        return self._codigo

    @codigo.setter
    def codigo(self, valor: str) -> None:
        self._codigo = _validar_texto_no_vacio(valor, "codigo").upper()

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str) -> None:
        self._nombre = _validar_texto_no_vacio(valor, "nombre")

    @property
    def cupo_maximo(self) -> int:
        return self._cupo_maximo

    @cupo_maximo.setter
    def cupo_maximo(self, valor: int) -> None:
        if not isinstance(valor, int) or valor <= 0:
            raise ValidacionError("cupo_maximo debe ser un entero mayor que cero.")
        self._cupo_maximo = valor

    @property
    def fecha_inicio(self) -> str:
        return self._fecha_inicio

    @fecha_inicio.setter
    def fecha_inicio(self, valor: str) -> None:
        self._fecha_inicio = _validar_fecha_iso(valor, "fecha_inicio")

    @property
    def fecha_fin(self) -> str:
        return self._fecha_fin

    @fecha_fin.setter
    def fecha_fin(self, valor: str) -> None:
        self._fecha_fin = _validar_fecha_iso(valor, "fecha_fin")

    def validar(self) -> None:
        if date.fromisoformat(self.fecha_fin) < date.fromisoformat(self.fecha_inicio):
            raise ValidacionError("fecha_fin no puede ser anterior a fecha_inicio.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "codigo": self.codigo,
            "nombre": self.nombre,
            "descripcion": self.descripcion,
            "modalidad_id": self.modalidad_id,
            "profesor_id": self.profesor_id,
            "cupo_maximo": self.cupo_maximo,
            "fecha_inicio": self.fecha_inicio,
            "fecha_fin": self.fecha_fin,
            "activo": self.activo,
        }


class Inscripcion(EntidadBase):
    """Entidad asociativa que resuelve la relación N:M entre Aprendiz y Curso."""

    def __init__(
        self,
        aprendiz_id: int,
        curso_id: int,
        estado: str = "ACTIVA",
        fecha_inscripcion: Optional[str] = None,
        entidad_id: Optional[int] = None,
    ) -> None:
        super().__init__(entidad_id=entidad_id)
        self.aprendiz_id = int(aprendiz_id)
        self.curso_id = int(curso_id)
        self.estado = estado
        self.fecha_inscripcion = fecha_inscripcion or date.today().isoformat()

    @property
    def estado(self) -> str:
        return self._estado

    @estado.setter
    def estado(self, valor: str) -> None:
        limpio = _validar_texto_no_vacio(valor, "estado").upper()
        if limpio not in ESTADOS_INSCRIPCION_VALIDOS:
            raise ValidacionError(
                f"estado inválido '{limpio}'. Permitidos: {', '.join(ESTADOS_INSCRIPCION_VALIDOS)}."
            )
        self._estado = limpio

    @property
    def fecha_inscripcion(self) -> str:
        return self._fecha_inscripcion

    @fecha_inscripcion.setter
    def fecha_inscripcion(self, valor: str) -> None:
        self._fecha_inscripcion = _validar_fecha_iso(valor, "fecha_inscripcion")

    def validar(self) -> None:
        if self.aprendiz_id <= 0 or self.curso_id <= 0:
            raise ValidacionError("aprendiz_id y curso_id deben ser enteros positivos.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "aprendiz_id": self.aprendiz_id,
            "curso_id": self.curso_id,
            "fecha_inscripcion": self.fecha_inscripcion,
            "estado": self.estado,
        }


class Calificacion(EntidadBase):
    """Entidad que representa una nota registrada para una inscripción."""

    def __init__(
        self,
        inscripcion_id: int,
        actividad: str,
        nota: float,
        porcentaje: float,
        observacion: str = "",
        fecha_registro: Optional[str] = None,
        entidad_id: Optional[int] = None,
    ) -> None:
        super().__init__(entidad_id=entidad_id)
        self.inscripcion_id = int(inscripcion_id)
        self.actividad = actividad
        self.nota = float(nota)
        self.porcentaje = float(porcentaje)
        self.observacion = observacion or ""
        self.fecha_registro = fecha_registro or datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @property
    def actividad(self) -> str:
        return self._actividad

    @actividad.setter
    def actividad(self, valor: str) -> None:
        self._actividad = _validar_texto_no_vacio(valor, "actividad")

    @property
    def nota(self) -> float:
        return self._nota

    @nota.setter
    def nota(self, valor: float) -> None:
        numero = float(valor)
        if numero < 0.0 or numero > 5.0:
            raise ValidacionError("La nota debe estar entre 0.0 y 5.0.")
        self._nota = round(numero, 2)

    @property
    def porcentaje(self) -> float:
        return self._porcentaje

    @porcentaje.setter
    def porcentaje(self, valor: float) -> None:
        numero = float(valor)
        if numero <= 0.0 or numero > 100.0:
            raise ValidacionError("El porcentaje debe ser mayor a 0.0 y menor o igual a 100.0.")
        self._porcentaje = round(numero, 2)

    def validar(self) -> None:
        if self.inscripcion_id <= 0:
            raise ValidacionError("inscripcion_id debe ser un entero positivo.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "inscripcion_id": self.inscripcion_id,
            "actividad": self.actividad,
            "nota": self.nota,
            "porcentaje": self.porcentaje,
            "fecha_registro": self.fecha_registro,
            "observacion": self.observacion,
        }
