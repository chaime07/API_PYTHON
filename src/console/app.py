"""Aplicativo de consola migrado a base de datos relacional SQLite."""

from __future__ import annotations

import os
from dotenv import load_dotenv

from src.container import ContenedorServicios, construir_contenedor_sqlite
from src.domain.exceptions import DominioError


def mostrar_menu() -> None:
    print("\n=== SISTEMA DE GESTIÓN ACADÉMICA (PERSISTENCIA SQLITE) ===")
    print("1. Registrar profesor")
    print("2. Listar / buscar profesores")
    print("3. Registrar aprendiz")
    print("4. Listar / buscar aprendices")
    print("5. Crear modalidad")
    print("6. Crear curso")
    print("7. Asignar profesor a curso")
    print("8. Inscribir aprendiz en curso")
    print("9. Registrar calificación")
    print("10. Consultar rendimiento de inscripción")
    print("0. Salir")


def ejecutar_consola(contenedor: ContenedorServicios) -> None:
    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción: ").strip()
        try:
            if opcion == "0":
                print("Saliendo del sistema...")
                break
            if opcion == "1":
                prof = contenedor.profesor_service.registrar(
                    tipo_documento=input("Tipo doc (CC/TI/CE/PAS/PPT): "),
                    numero_documento=input("Número documento: "),
                    nombres=input("Nombres: "),
                    apellidos=input("Apellidos: "),
                    correo=input("Correo: "),
                    especialidad=input("Especialidad: "),
                    titulo_academico=input("Título académico: "),
                    fecha_vinculacion=input("Fecha vinculación (YYYY-MM-DD): "),
                    telefono=input("Teléfono (opcional): "),
                )
                print(f"Profesor registrado con ID {prof.id}: {prof.resumen()}")
            elif opcion == "2":
                criterio = input("Criterio de búsqueda (vacío para listar todos): ")
                for p in contenedor.profesor_service.buscar(criterio):
                    print(f"[{p.id}] {p.resumen()}")
            elif opcion == "3":
                apr = contenedor.aprendiz_service.registrar(
                    tipo_documento=input("Tipo doc (CC/TI/CE/PAS/PPT): "),
                    numero_documento=input("Número documento: "),
                    nombres=input("Nombres: "),
                    apellidos=input("Apellidos: "),
                    correo=input("Correo: "),
                    codigo_ficha=input("Código ficha: "),
                    programa_formacion=input("Programa de formación: "),
                    fecha_ingreso=input("Fecha ingreso (YYYY-MM-DD): "),
                    telefono=input("Teléfono (opcional): "),
                )
                print(f"Aprendiz registrado con ID {apr.id}: {apr.resumen()}")
            elif opcion == "4":
                criterio = input("Criterio de búsqueda (vacío para listar todos): ")
                for a in contenedor.aprendiz_service.buscar(criterio):
                    print(f"[{a.id}] {a.resumen()}")
            elif opcion == "5":
                mod = contenedor.modalidad_service.crear(
                    nombre=input("Nombre modalidad: "),
                    descripcion=input("Descripción: "),
                )
                print(f"Modalidad creada con ID {mod.id}: {mod.nombre}")
            elif opcion == "6":
                prof_raw = input("ID Profesor (opcional, Enter para omitir): ").strip()
                curso = contenedor.curso_service.crear(
                    codigo=input("Código curso: "),
                    nombre=input("Nombre curso: "),
                    modalidad_id=int(input("ID Modalidad: ")),
                    cupo_maximo=int(input("Cupo máximo: ")),
                    fecha_inicio=input("Fecha inicio (YYYY-MM-DD): "),
                    fecha_fin=input("Fecha fin (YYYY-MM-DD): "),
                    descripcion=input("Descripción: "),
                    profesor_id=int(prof_raw) if prof_raw else None,
                )
                print(f"Curso creado con ID {curso.id}: {curso.codigo} - {curso.nombre}")
            elif opcion == "7":
                curso = contenedor.curso_service.asignar_profesor(
                    curso_id=int(input("ID Curso: ")),
                    profesor_id=int(input("ID Profesor: ")),
                )
                print(f"Profesor {curso.profesor_id} asignado al curso {curso.nombre}.")
            elif opcion == "8":
                ins = contenedor.inscripcion_service.inscribir(
                    aprendiz_id=int(input("ID Aprendiz: ")),
                    curso_id=int(input("ID Curso: ")),
                )
                print(f"Inscripción creada con ID {ins.id} (estado: {ins.estado}).")
            elif opcion == "9":
                cal = contenedor.calificacion_service.registrar(
                    inscripcion_id=int(input("ID Inscripción: ")),
                    actividad=input("Actividad: "),
                    nota=float(input("Nota (0.0 - 5.0): ")),
                    porcentaje=float(input("Porcentaje (1 - 100): ")),
                    observacion=input("Observación: "),
                )
                print(f"Calificación registrada con ID {cal.id}: {cal.actividad} = {cal.nota}")
            elif opcion == "10":
                rep = contenedor.rendimiento_service.calcular_inscripcion(int(input("ID Inscripción: ")))
                print(rep)
            else:
                print("Opción inválida.")
        except (DominioError, ValueError) as exc:
            print(f"Error: {exc}")


def main() -> None:
    load_dotenv()
    db_path = os.getenv("DB_PATH", "data/academico.db")
    contenedor = construir_contenedor_sqlite(db_path=db_path, inicializar=True)
    ejecutar_consola(contenedor)


if __name__ == "__main__":
    main()
