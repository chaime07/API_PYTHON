-- ============================================================================
-- Sistema de Gestión Académica - Esquema Relacional (PostgreSQL)
-- Cumple 1FN, 2FN y 3FN. Integridad referencial y restricciones de dominio.
-- ============================================================================

CREATE TABLE IF NOT EXISTS personas (
    id SERIAL PRIMARY KEY,
    tipo_documento VARCHAR(5) NOT NULL CHECK (tipo_documento IN ('CC', 'TI', 'CE', 'PAS', 'PPT')),
    numero_documento VARCHAR(30) NOT NULL UNIQUE,
    nombres VARCHAR(100) NOT NULL CHECK (length(trim(nombres)) > 0),
    apellidos VARCHAR(100) NOT NULL CHECK (length(trim(apellidos)) > 0),
    correo VARCHAR(150) NOT NULL UNIQUE CHECK (position('@' IN correo) > 1),
    telefono VARCHAR(20) DEFAULT '',
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    creado_en TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS profesores (
    persona_id INTEGER PRIMARY KEY REFERENCES personas(id) ON DELETE CASCADE ON UPDATE CASCADE,
    especialidad VARCHAR(120) NOT NULL CHECK (length(trim(especialidad)) > 0),
    titulo_academico VARCHAR(120) NOT NULL CHECK (length(trim(titulo_academico)) > 0),
    fecha_vinculacion DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS aprendices (
    persona_id INTEGER PRIMARY KEY REFERENCES personas(id) ON DELETE CASCADE ON UPDATE CASCADE,
    codigo_ficha VARCHAR(30) NOT NULL CHECK (length(trim(codigo_ficha)) > 0),
    programa_formacion VARCHAR(150) NOT NULL CHECK (length(trim(programa_formacion)) > 0),
    fecha_ingreso DATE NOT NULL
);

CREATE TABLE IF NOT EXISTS modalidades (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(80) NOT NULL UNIQUE CHECK (length(trim(nombre)) > 0),
    descripcion TEXT NOT NULL DEFAULT '',
    activo BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE IF NOT EXISTS cursos (
    id SERIAL PRIMARY KEY,
    codigo VARCHAR(30) NOT NULL UNIQUE CHECK (length(trim(codigo)) > 0),
    nombre VARCHAR(150) NOT NULL CHECK (length(trim(nombre)) > 0),
    descripcion TEXT NOT NULL DEFAULT '',
    modalidad_id INTEGER NOT NULL REFERENCES modalidades(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    profesor_id INTEGER NULL REFERENCES profesores(persona_id) ON DELETE SET NULL ON UPDATE CASCADE,
    cupo_maximo INTEGER NOT NULL CHECK (cupo_maximo > 0),
    fecha_inicio DATE NOT NULL,
    fecha_fin DATE NOT NULL,
    activo BOOLEAN NOT NULL DEFAULT TRUE,
    CHECK (fecha_fin >= fecha_inicio)
);

CREATE TABLE IF NOT EXISTS inscripciones (
    id SERIAL PRIMARY KEY,
    aprendiz_id INTEGER NOT NULL REFERENCES aprendices(persona_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    curso_id INTEGER NOT NULL REFERENCES cursos(id) ON DELETE RESTRICT ON UPDATE CASCADE,
    fecha_inscripcion DATE NOT NULL DEFAULT CURRENT_DATE,
    estado VARCHAR(20) NOT NULL DEFAULT 'ACTIVA'
        CHECK (estado IN ('ACTIVA', 'FINALIZADA', 'RETIRADA', 'ANULADA')),
    UNIQUE (aprendiz_id, curso_id)
);

CREATE TABLE IF NOT EXISTS calificaciones (
    id SERIAL PRIMARY KEY,
    inscripcion_id INTEGER NOT NULL REFERENCES inscripciones(id) ON DELETE CASCADE ON UPDATE CASCADE,
    actividad VARCHAR(120) NOT NULL CHECK (length(trim(actividad)) > 0),
    nota NUMERIC(3, 2) NOT NULL CHECK (nota >= 0.0 AND nota <= 5.0),
    porcentaje NUMERIC(5, 2) NOT NULL CHECK (porcentaje > 0.0 AND porcentaje <= 100.0),
    fecha_registro TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    observacion TEXT NOT NULL DEFAULT '',
    UNIQUE (inscripcion_id, actividad)
);

CREATE INDEX IF NOT EXISTS idx_personas_documento ON personas(numero_documento);
CREATE INDEX IF NOT EXISTS idx_aprendices_ficha ON aprendices(codigo_ficha);
CREATE INDEX IF NOT EXISTS idx_cursos_modalidad ON cursos(modalidad_id);
CREATE INDEX IF NOT EXISTS idx_cursos_profesor ON cursos(profesor_id);
CREATE INDEX IF NOT EXISTS idx_inscripciones_aprendiz ON inscripciones(aprendiz_id);
CREATE INDEX IF NOT EXISTS idx_inscripciones_curso ON inscripciones(curso_id);
CREATE INDEX IF NOT EXISTS idx_calificaciones_inscripcion ON calificaciones(inscripcion_id);
