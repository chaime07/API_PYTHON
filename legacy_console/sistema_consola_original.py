"""Referencia del aplicativo original con almacenamiento temporal en memoria RAM.

Demuestra las limitaciones analizadas en la Fase 1 (los datos desaparecen al cerrar)
y el principio LSP/OCP al reutilizar los mismos servicios con repositorios en memoria.
"""

from __future__ import annotations

from src.repositories.memory_repositories import (
    MemoriaAprendizRepositorio,
    MemoriaCalificacionRepositorio,
    MemoriaCursoRepositorio,
    MemoriaInscripcionRepositorio,
    MemoriaModalidadRepositorio,
    MemoriaProfesorRepositorio,
)
from src.services.academico_services import (
    AprendizService,
    CalificacionService,
    CursoService,
    InscripcionService,
    ModalidadService,
    ProfesorService,
    RendimientoService,
)


def demo_en_memoria() -> None:
    prof_repo = MemoriaProfesorRepositorio()
    apr_repo = MemoriaAprendizRepositorio()
    mod_repo = MemoriaModalidadRepositorio()
    cur_repo = MemoriaCursoRepositorio()
    ins_repo = MemoriaInscripcionRepositorio()
    cal_repo = MemoriaCalificacionRepositorio()

    modalidad_srv = ModalidadService(mod_repo)
    profesor_srv = ProfesorService(prof_repo)
    aprendiz_srv = AprendizService(apr_repo)
    curso_srv = CursoService(cur_repo, mod_repo, prof_repo)
    inscripcion_srv = InscripcionService(ins_repo, apr_repo, cur_repo)
    calificacion_srv = CalificacionService(cal_repo, ins_repo)
    rendimiento_srv = RendimientoService(ins_repo, cal_repo, apr_repo, cur_repo)

    mod = modalidad_srv.crear("Formación Titulada", "Programas técnicos y tecnólogos")
    prof = profesor_srv.registrar(
        "CC", "1001", "Carlos", "Mendoza", "carlos@edu.co", "Python", "Ingeniero", "2022-01-10"
    )
    apr = aprendiz_srv.registrar(
        "TI", "2001", "Jaime", "Ladino", "jaime@edu.co", "2875100", "ADSO", "2025-02-01"
    )
    curso = curso_srv.crear("PY-101", "Python POO", mod.id, 20, "2026-02-01", "2026-06-30", profesor_id=prof.id)  # type: ignore[arg-type]
    ins = inscripcion_srv.inscribir(apr.id, curso.id)  # type: ignore[arg-type]
    calificacion_srv.registrar(ins.id, "Parcial 1", 4.5, 100.0)  # type: ignore[arg-type]
    print("Rendimiento temporal en RAM:", rendimiento_srv.calcular_inscripcion(ins.id))  # type: ignore[arg-type]


if __name__ == "__main__":
    demo_en_memoria()
