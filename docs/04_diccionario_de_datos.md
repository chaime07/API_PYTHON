# Fase 1: Diccionario de Datos

A continuación se documentan todas las columnas, tipos, tamaños, nulidad, restricciones y claves de las 7 tablas del sistema.

## 1. Tabla `personas`
| Nombre | Descripción | Tipo de dato (SQLite / SQL Estándar) | Tamaño | Permite nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `id` | Identificador único de la persona | `INTEGER` / `INT` | Auto | No | `AUTOINCREMENT` | PK |
| `tipo_documento` | Tipo de documento de identidad | `TEXT` / `VARCHAR(5)` | 5 | No | `CHECK (tipo_documento IN ('CC','TI','CE','PAS','PPT'))` | - |
| `numero_documento` | Número único de identificación | `TEXT` / `VARCHAR(30)` | 30 | No | `UNIQUE`, no vacío | UK |
| `nombres` | Nombres de la persona | `TEXT` / `VARCHAR(100)` | 100 | No | `length(trim(nombres)) > 0` | - |
| `apellidos` | Apellidos de la persona | `TEXT` / `VARCHAR(100)` | 100 | No | `length(trim(apellidos)) > 0` | - |
| `correo` | Correo electrónico institucional o personal | `TEXT` / `VARCHAR(150)` | 150 | No | `UNIQUE`, formato con `@` | UK |
| `telefono` | Número telefónico de contacto | `TEXT` / `VARCHAR(20)` | 20 | Sí | `DEFAULT ''` | - |
| `activo` | Estado lógico del registro (1=activo, 0=inactivo) | `INTEGER` / `BOOLEAN` | 1 | No | `DEFAULT 1`, `CHECK (activo IN (0,1))` | - |
| `creado_en` | Fecha y hora de creación del registro | `TEXT` / `DATETIME` | ISO-8601 | No | `DEFAULT (datetime('now'))` | - |

## 2. Tabla `profesores`
| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `persona_id` | Referencia a la persona asociada | `INTEGER` / `INT` | - | No | `ON DELETE CASCADE ON UPDATE CASCADE` | PK, FK (`personas.id`) |
| `especialidad` | Área principal de conocimiento del profesor | `TEXT` / `VARCHAR(120)` | 120 | No | `length(trim(especialidad)) > 0` | - |
| `titulo_academico` | Título profesional o posgrado | `TEXT` / `VARCHAR(120)` | 120 | No | `length(trim(titulo_academico)) > 0` | - |
| `fecha_vinculacion` | Fecha de ingreso como docente | `TEXT` / `DATE` | 10 (YYYY-MM-DD) | No | Formato fecha ISO | - |

## 3. Tabla `aprendices`
| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `persona_id` | Referencia a la persona asociada | `INTEGER` / `INT` | - | No | `ON DELETE CASCADE ON UPDATE CASCADE` | PK, FK (`personas.id`) |
| `codigo_ficha` | Código de la ficha o cohorte académica | `TEXT` / `VARCHAR(30)` | 30 | No | `length(trim(codigo_ficha)) > 0` | - |
| `programa_formacion` | Nombre del programa de formación | `TEXT` / `VARCHAR(150)` | 150 | No | `length(trim(programa_formacion)) > 0` | - |
| `fecha_ingreso` | Fecha de ingreso del aprendiz | `TEXT` / `DATE` | 10 (YYYY-MM-DD) | No | Formato fecha ISO | - |

## 4. Tabla `modalidades`
| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `id` | Identificador único de la modalidad | `INTEGER` / `INT` | Auto | No | `AUTOINCREMENT` | PK |
| `nombre` | Nombre de la modalidad (Titulada, Complementaria) | `TEXT` / `VARCHAR(80)` | 80 | No | `UNIQUE`, no vacío | UK |
| `descripcion` | Detalle de la modalidad formativa | `TEXT` / `TEXT` | - | No | `DEFAULT ''` | - |
| `activo` | Indica si la modalidad está vigente | `INTEGER` / `BOOLEAN` | 1 | No | `DEFAULT 1`, `CHECK (activo IN (0,1))` | - |

## 5. Tabla `cursos`
| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `id` | Identificador único del curso | `INTEGER` / `INT` | Auto | No | `AUTOINCREMENT` | PK |
| `codigo` | Código institucional único del curso | `TEXT` / `VARCHAR(30)` | 30 | No | `UNIQUE`, no vacío | UK |
| `nombre` | Nombre del curso | `TEXT` / `VARCHAR(150)` | 150 | No | `length(trim(nombre)) > 0` | - |
| `descripcion` | Descripción de objetivos y contenidos | `TEXT` / `TEXT` | - | No | `DEFAULT ''` | - |
| `modalidad_id` | Modalidad a la que pertenece el curso | `INTEGER` / `INT` | - | No | `ON DELETE RESTRICT ON UPDATE CASCADE` | FK (`modalidades.id`) |
| `profesor_id` | Profesor responsable asignado | `INTEGER` / `INT` | - | Sí | `ON DELETE SET NULL ON UPDATE CASCADE` | FK (`profesores.persona_id`) |
| `cupo_maximo` | Cantidad máxima de aprendices permitidos | `INTEGER` / `INT` | - | No | `CHECK (cupo_maximo > 0)` | - |
| `fecha_inicio` | Fecha de inicio del curso | `TEXT` / `DATE` | 10 (YYYY-MM-DD) | No | Fecha ISO | - |
| `fecha_fin` | Fecha de finalización del curso | `TEXT` / `DATE` | 10 (YYYY-MM-DD) | No | `CHECK (fecha_fin >= fecha_inicio)` | - |
| `activo` | Indica si el curso está habilitado | `INTEGER` / `BOOLEAN` | 1 | No | `DEFAULT 1`, `CHECK (activo IN (0,1))` | - |

## 6. Tabla `inscripciones`
| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `id` | Identificador único de la inscripción | `INTEGER` / `INT` | Auto | No | `AUTOINCREMENT` | PK |
| `aprendiz_id` | Aprendiz inscrito | `INTEGER` / `INT` | - | No | `ON DELETE RESTRICT`, `UNIQUE(aprendiz_id, curso_id)` | FK (`aprendices.persona_id`) |
| `curso_id` | Curso en el que se inscribe | `INTEGER` / `INT` | - | No | `ON DELETE RESTRICT`, `UNIQUE(aprendiz_id, curso_id)` | FK (`cursos.id`) |
| `fecha_inscripcion` | Fecha en la que se realiza la inscripción | `TEXT` / `DATE` | 10 (YYYY-MM-DD) | No | `DEFAULT (date('now'))` | - |
| `estado` | Estado actual de la matrícula | `TEXT` / `VARCHAR(20)` | 20 | No | `DEFAULT 'ACTIVA'`, `CHECK (estado IN ('ACTIVA','FINALIZADA','RETIRADA','ANULADA'))` | - |

## 7. Tabla `calificaciones`
| Nombre | Descripción | Tipo de dato | Tamaño | Permite nulos | Restricciones | Clave |
|---|---|---|---|---|---|---|
| `id` | Identificador único de la calificación | `INTEGER` / `INT` | Auto | No | `AUTOINCREMENT` | PK |
| `inscripcion_id` | Inscripción evaluada | `INTEGER` / `INT` | - | No | `ON DELETE CASCADE`, `UNIQUE(inscripcion_id, actividad)` | FK (`inscripciones.id`) |
| `actividad` | Nombre de la evidencia o actividad evaluada | `TEXT` / `VARCHAR(120)` | 120 | No | No vacío, `UNIQUE(inscripcion_id, actividad)` | - |
| `nota` | Calificación numérica en escala de 0.0 a 5.0 | `REAL` / `DECIMAL(3,2)` | (3,2) | No | `CHECK (nota >= 0.0 AND nota <= 5.0)` | - |
| `porcentaje` | Peso porcentual de la actividad | `REAL` / `DECIMAL(5,2)` | (5,2) | No | `CHECK (porcentaje > 0.0 AND porcentaje <= 100.0)` | - |
| `fecha_registro` | Fecha y hora de registro de la nota | `TEXT` / `DATETIME` | ISO-8601 | No | `DEFAULT (datetime('now'))` | - |
| `observacion` | Comentario cualitativo del docente | `TEXT` / `TEXT` | - | No | `DEFAULT ''` | - |
