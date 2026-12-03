# Fase 1: Análisis del Aplicativo de Consola Existente

## 1. Propósito del análisis
Comprender la estructura, el comportamiento y las limitaciones del aplicativo original de consola en Python (referenciado en `legacy_console/sistema_consola_original.py`) antes de ejecutar la migración hacia persistencia relacional y API REST.

## 2. Clases existentes, atributos, métodos y responsabilidades

| Clase | Atributos principales | Métodos y responsabilidades |
|---|---|---|
| `Persona` | `id`, `tipo_documento`, `numero_documento`, `nombres`, `apellidos`, `correo`, `telefono`, `activo` | Encapsular los datos personales comunes y validar formato básico. |
| `Profesor` (hereda de `Persona`) | `especialidad`, `titulo_academico`, `fecha_vinculacion` | Representar al docente responsable de impartir cursos; sobrescribe `obtener_rol()`. |
| `Aprendiz` (hereda de `Persona`) | `codigo_ficha`, `programa_formacion`, `fecha_ingreso` | Representar al estudiante matriculado; sobrescribe `obtener_rol()`. |
| `Modalidad` | `id`, `nombre`, `descripcion`, `activo` | Clasificar los cursos según su tipo de formación (`Formación Titulada`, `Formación Complementaria`). |
| `Curso` | `id`, `codigo`, `nombre`, `descripcion`, `modalidad`, `profesor`, `cupo_maximo`, `fecha_inicio`, `fecha_fin` | Agrupar la información de la oferta académica y vincular modalidad y profesor responsable. |
| `Inscripcion` | `id`, `aprendiz`, `curso`, `fecha_inscripcion`, `estado` | Resolver la relación muchos a muchos (N:M) entre `Aprendiz` y `Curso`, controlando el estado (`ACTIVA`, `FINALIZADA`, `RETIRADA`, `ANULADA`). |
| `Calificacion` | `id`, `inscripcion`, `actividad`, `nota`, `porcentaje`, `fecha_registro`, `observacion` | Registrar las evaluaciones asociadas a una inscripción (escala `0.0` a `5.0`). |
| `SistemaAcademicoConsola` | Listas/diccionarios en memoria (`profesores`, `aprendices`, `modalidades`, `cursos`, `inscripciones`, `calificaciones`) | Orquestar menú por consola, CRUD en RAM y cálculo de rendimiento. |

## 3. Relaciones entre los objetos
- **Herencia (`Persona` -> `Profesor`, `Aprendiz`)**: `Profesor` y `Aprendiz` reutilizan los atributos comunes de `Persona` y aplican polimorfismo en su representación y rol.
- **Asociación `Modalidad` (1) — (N) `Curso`**: Cada curso pertenece a una modalidad formativa.
- **Asociación `Profesor` (1) — (N) `Curso`**: Un profesor puede ser responsable de varios cursos; un curso tiene un profesor responsable asignado.
- **Asociación N:M `Aprendiz` — `Curso` mediante `Inscripcion`**: Un aprendiz puede inscribirse en múltiples cursos y un curso puede tener múltiples aprendices. `Inscripcion` actúa como entidad asociativa.
- **Composición/Asociación `Inscripcion` (1) — (N) `Calificacion`**: Cada inscripción acumula una o varias calificaciones por actividad.

## 4. Almacenamiento temporal de la información
En el aplicativo original, toda la información reside en estructuras volátiles en memoria RAM (`dict[int, Objeto]` y contadores autoincrementales en variables de instancia). Al finalizar la ejecución del proceso Python, la memoria se libera y todos los registros se pierden.

## 5. Operaciones que realizan los usuarios
1. **Profesores**: registrar, consultar por ID, listar todos y buscar por nombre o documento.
2. **Aprendices**: registrar, consultar por ID, listar todos y buscar por nombre, documento o ficha.
3. **Cursos**: crear cursos con modalidad, consultar detalle y asignar/cambiar profesor responsable.
4. **Inscripciones**: inscribir aprendices verificando cupo y evitando duplicados activos, consultar inscripciones por aprendiz o curso, cambiar estado.
5. **Calificaciones**: registrar nota, modificar nota existente y listar notas por inscripción.
6. **Rendimiento académico**: calcular promedio simple y ponderado, determinar aprobación (`nota >= 3.0`) y generar informes por aprendiz o por curso.

## 6. Limitaciones identificadas
- **Volatilidad**: los datos desaparecen al cerrar el programa.
- **Ausencia de histórico**: imposible conservar trazabilidad de periodos anteriores.
- **Integridad débil**: las restricciones (`UNIQUE`, `FOREIGN KEY`, `CHECK`) dependen solo de validaciones manuales en Python.
- **Acoplamiento a consola**: la lógica de negocio estaba ligada al menú interactivo (`input`/`print`), impidiendo su consumo desde web, móvil o integraciones externas.
