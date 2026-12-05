# Fase 1: Modelo Relacional, Normalización (1FN–3FN) y Selección del Gestor

## 1. Modelo Relacional
A partir del MER se derivan 7 tablas relacionales (implementadas en [schema.sql](file:///c:/Users/ladin/OneDrive/Documentos/curso%20python/api_python/sql/schema.sql)):

- **`personas`** (`id` PK, `tipo_documento`, `numero_documento` UNIQUE, `nombres`, `apellidos`, `correo` UNIQUE, `telefono`, `activo`, `creado_en`)
- **`profesores`** (`persona_id` PK/FK → `personas.id`, `especialidad`, `titulo_academico`, `fecha_vinculacion`)
- **`aprendices`** (`persona_id` PK/FK → `personas.id`, `codigo_ficha`, `programa_formacion`, `fecha_ingreso`)
- **`modalidades`** (`id` PK, `nombre` UNIQUE, `descripcion`, `activo`)
- **`cursos`** (`id` PK, `codigo` UNIQUE, `nombre`, `descripcion`, `modalidad_id` FK → `modalidades.id`, `profesor_id` FK → `profesores.persona_id`, `cupo_maximo`, `fecha_inicio`, `fecha_fin`, `activo`)
- **`inscripciones`** (`id` PK, `aprendiz_id` FK → `aprendices.persona_id`, `curso_id` FK → `cursos.id`, `fecha_inscripcion`, `estado`, UNIQUE(`aprendiz_id`, `curso_id`))
- **`calificaciones`** (`id` PK, `inscripcion_id` FK → `inscripciones.id`, `actividad`, `nota`, `porcentaje`, `fecha_registro`, `observacion`, UNIQUE(`inscripcion_id`, `actividad`))

---

## 2. Normalización y justificación

### Primera Forma Normal (1FN)
- **Regla**: Todos los atributos deben contener valores atómicos (indivisibles), sin grupos repetitivos ni listas dentro de una columna, y cada tabla debe poseer una clave primaria única.
- **Aplicación**:
  - Se separan `nombres` y `apellidos` en columnas atómicas en `personas`.
  - No se almacenan listas de cursos dentro de `aprendices`, ni listas de notas como texto/JSON dentro de `inscripciones`; cada calificación es una fila independiente en `calificaciones`.
  - Todas las tablas poseen clave primaria explícita (`id` o `persona_id`).

### Segunda Forma Normal (2FN)
- **Regla**: Cumplir 1FN y garantizar que toda columna no clave dependa funcionalmente de la **clave primaria completa** (sin dependencias parciales).
- **Aplicación**:
  - Todas las tablas usan clave primaria simple (`id` o `persona_id`).
  - En `inscripciones`, aunque existe la restricción única compuesta `(aprendiz_id, curso_id)`, los atributos `fecha_inscripcion` y `estado` dependen de la combinación completa del aprendiz en ese curso, no solo del aprendiz ni solo del curso.
  - Los datos propios del curso (`nombre`, `cupo_maximo`) permanecen en `cursos` y los del aprendiz (`codigo_ficha`, `programa_formacion`) en `aprendices`, evitando redundancias parciales.

### Tercera Forma Normal (3FN)
- **Regla**: Cumplir 2FN y eliminar **dependencias transitivas** (ningún atributo no clave debe depender de otro atributo no clave).
- **Aplicación**:
  - **Separación de `modalidades`**: En lugar de guardar `modalidad_nombre` y `modalidad_descripcion` repetidos en `cursos`, se extrae la tabla `modalidades` y `cursos` solo referencia `modalidad_id`. Si cambia la descripción de una modalidad, se actualiza en un único registro sin anomalías de actualización.
  - **Separación de `personas` / `profesores` / `aprendices`**: Se evita duplicar `nombres`, `apellidos`, `correo` y `numero_documento` en dos tablas distintas o mezclar campos nulos de profesor y aprendiz en una sola tabla.
  - **Cálculo de rendimiento sin redundancia**: El promedio de notas y el estado de aprobación (`APROBADO`/`REPROBADO`) no se almacenan como columnas estáticas en `inscripciones` (ya que dependerían transitivamente de las filas de `calificaciones`); se calculan dinámicamente en `RendimientoService` a partir de `calificaciones`, eliminando anomalías de actualización cuando se modifica una nota.

---

## 3. Selección y justificación del gestor de base de datos: PostgreSQL (con respaldo SQLite 3)
Se selecciona **PostgreSQL** como gestor de base de datos relacional principal por las siguientes razones técnicas:
1. **Robustez empresarial y cumplimiento ACID**: Soporta concurrencia multiusuario (MVCC), transacciones atómicas, claves foráneas estrictas, restricciones `UNIQUE`, `CHECK`, tipos nativos (`SERIAL`, `NUMERIC`, `DATE`, `TIMESTAMP`, `BOOLEAN`) e índices avanzados.
2. **Preparado para entorno Web y API REST**: Permite múltiples conexiones simultáneas desde clientes web, servicios y herramientas administrativas (`pgAdmin`, `psql`).
3. **Alineación con la migración progresiva (DIP)**: Gracias al patrón Repositorio (`I*Repositorio`), el sistema opera sobre PostgreSQL en producción (`sql/schema_postgres.sql`, `postgres_repositories.py`) y mantiene SQLite 3 como adaptador intercambiable para pruebas aisladas sin servidor.
