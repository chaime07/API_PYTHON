"""Excepciones de dominio para separar errores de negocio de la capa de transporte."""


class DominioError(Exception):
    """Error base del dominio académico."""


class ValidacionError(DominioError):
    """Error cuando los datos de entrada no cumplen reglas de validación."""


class EntidadNoEncontradaError(DominioError):
    """Error cuando una entidad solicitada no existe."""


class ConflictoNegocioError(DominioError):
    """Error cuando una operación viola una regla de negocio o unicidad."""
