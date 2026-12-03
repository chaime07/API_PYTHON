"""Pruebas de servicios, reglas de negocio, POO y persistencia permanente."""

import tempfile
import unittest
from pathlib import Path

from src.container import construir_contenedor_sqlite
from src.domain.entities import Aprendiz, Persona, Profesor
from src.domain.exceptions import (
    ConflictoNegocioError,
    EntidadNoEncontradaError,
    ValidacionError,
)


class TestServiciosAcademicos(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "academico.db"
        self.c = construir_contenedor_sqlite(db_path=self.db_path, inicializar=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_polimorfismo_y_herencia_persona(self) -> None:
        prof = self.c.profesor_service.registrar(
            "CC", "111", "Ana", "López", "ana@edu.co", "BD", "Ing.", "2023-01-01"
        )
        apr = self.c.aprendiz_service.registrar(
            "TI", "222", "Luis", "Pérez", "luis@edu.co", "2875100", "ADSO", "2025-02-01"
        )
        personas: list[Persona] = [prof, apr]
        self.assertEqual([p.obtener_rol() for p in personas], ["PROFESOR", "APRENDIZ"])
        self.assertIsInstance(prof, Profesor)
        self.assertIsInstance(apr, Aprendiz)

    def test_persistencia_permanente_entre_instancias(self) -> None:
        mod = self.c.modalidad_service.crear("Titulada", "Formación titulada")
        prof = self.c.profesor_service.registrar(
            "CC", "1010", "Carlos", "Mendoza", "c@edu.co", "Python", "Ing.", "2022-05-01"
        )
        # Nueva instancia apuntando al mismo archivo SQLite
        nuevo_contenedor = construir_contenedor_sqlite(db_path=self.db_path, inicializar=False)
        self.assertEqual(len(nuevo_contenedor.modalidad_service.listar()), 1)
        self.assertEqual(nuevo_contenedor.profesor_service.consultar(prof.id).correo, "c@edu.co")  # type: ignore[arg-type]
        self.assertEqual(nuevo_contenedor.modalidad_service.consultar(mod.id).nombre, "Titulada")  # type: ignore[arg-type]

    def test_flujo_completo_academico_y_rendimiento(self) -> None:
        mod = self.c.modalidad_service.crear("Complementaria")
        prof = self.c.profesor_service.registrar(
            "CC", "3030", "Laura", "Gómez", "laura@edu.co", "APIs", "MSc", "2021-03-10"
        )
        apr = self.c.aprendiz_service.registrar(
            "CC", "4040", "Jaime", "Ladino", "jaime@edu.co", "2875100", "ADSO", "2025-01-15"
        )
        curso = self.c.curso_service.crear(
            "API-101", "API REST Python", mod.id, 1, "2026-02-01", "2026-04-01"  # type: ignore[arg-type]
        )
        self.c.curso_service.asignar_profesor(curso.id, prof.id)  # type: ignore[arg-type]
        ins = self.c.inscripcion_service.inscribir(apr.id, curso.id)  # type: ignore[arg-type]

        # Cupo máximo = 1: otro aprendiz debe fallar con ConflictoNegocioError
        apr2 = self.c.aprendiz_service.registrar(
            "CC", "5050", "Karol", "Castro", "karol@edu.co", "2875100", "ADSO", "2025-01-15"
        )
        with self.assertRaises(ConflictoNegocioError):
            self.c.inscripcion_service.inscribir(apr2.id, curso.id)  # type: ignore[arg-type]

        c1 = self.c.calificacion_service.registrar(ins.id, "Taller 1", 4.0, 40.0)  # type: ignore[arg-type]
        self.c.calificacion_service.registrar(ins.id, "Proyecto", 4.5, 60.0)  # type: ignore[arg-type]

        # Superar 100% debe fallar
        with self.assertRaises(ValidacionError):
            self.c.calificacion_service.registrar(ins.id, "Extra", 5.0, 10.0)  # type: ignore[arg-type]

        self.c.calificacion_service.modificar(c1.id, nota=4.2)  # type: ignore[arg-type]
        rend = self.c.rendimiento_service.calcular_inscripcion(ins.id)  # type: ignore[arg-type]
        self.assertTrue(rend["aprobado"])
        self.assertEqual(rend["estado_academico"], "APROBADO")
        self.assertEqual(rend["promedio_ponderado"], 4.38)

        informe_curso = self.c.rendimiento_service.informe_curso(curso.id)  # type: ignore[arg-type]
        self.assertEqual(informe_curso["aprobados"], 1)

    def test_error_entidad_no_encontrada(self) -> None:
        with self.assertRaises(EntidadNoEncontradaError):
            self.c.profesor_service.consultar(999)


if __name__ == "__main__":
    unittest.main()
