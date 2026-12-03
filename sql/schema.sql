-- ============================================================================
-- Sistema de Gestión Académica - Esquema Relacional (SQLite 3)
-- Cumple 1FN, 2FN y 3FN. Integridad referencial y restricciones de dominio.
-- ============================================================================

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS personas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tipo_documento TEXT NOT NULL CHECK (tipo_documento IN ('CC', 'TI', 'CE', 'PAS', 'PPT')),
    numero_documento TEXT NOT NULL UNIQUE,
    nombres TEXT NOT NULL CHECK (length(trim(nombres)) > 0),
    apellidos TEXT NOT NULL CHECK (length(trim(apellidos)) > 0),
    correo TEXT NOT NULL UNIQUE CHECK (instr(correo, '@') > 1),
    telefono TEXT DEFAULT '',
    activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1)),
    creado_en TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS profesores (
    persona_id INTEGER PRIMARY KEY,
    especialidad TEXT NOT NULL CHECK (length(trim(especialidad)) > 0),
    titulo_academico TEXT NOT NULL CHECK (length(trim(titulo_academico)) > 0),
    fecha_vinculacion TEXT NOT NULL,
    FOREIGN KEY (persona_id) REFERENCES personas(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS aprendices (
    persona_id INTEGER PRIMARY KEY,
    codigo_ficha TEXT NOT NULL CHECK (length(trim(codigo_ficha)) > 0),
    programa_formacion TEXT NOT NULL CHECK (length(trim(programa_formacion)) > 0),
    fecha_ingreso TEXT NOT NULL,
    FOREIGN KEY (persona_id) REFERENCES personas(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS modalidades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE CHECK (length(trim(nombre)) > 0),
    descripcion TEXT NOT NULL DEFAULT '',
    activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1))
);

CREATE TABLE IF NOT EXISTS cursos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo TEXT NOT NULL UNIQUE CHECK (length(trim(codigo)) > 0),
    nombre TEXT NOT NULL CHECK (length(trim(nombre)) > 0),
    descripcion TEXT NOT NULL DEFAULT '',
    modalidad_id INTEGER NOT NULL,
    profesor_id INTEGER NULL,
    cupo_maximo INTEGER NOT NULL CHECK (cupo_maximo > 0),
    fecha_inicio TEXT NOT NULL,
    fecha_fin TEXT NOT NULL,
    activo INTEGER NOT NULL DEFAULT 1 CHECK (activo IN (0, 1)),
    CHECK (fecha_fin >= fecha_inicio),
    FOREIGN KEY (modalidad_id) REFERENCES modalidades(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    FOREIGN KEY (profesor_id) REFERENCES profesores(persona_id)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS inscripciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    aprendiz_id INTEGER NOT NULL,
    curso_id INTEGER NOT NULL,
    fecha_inscripcion TEXT NOT NULL DEFAULT (date('now')),
    estado TEXT NOT NULL DEFAULT 'ACTIVA'
        CHECK (estado IN ('ACTIVA', 'FINALIZADA', 'RETIRADA', 'ANULADA')),
    UNIQUE (aprendiz_id, curso_id),
    FOREIGN KEY (aprendiz_id) REFERENCES aprendices(persona_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE,
    FOREIGN KEY (curso_id) REFERENCES cursos(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

CREATE TABLE IF NOT EXISTS calificaciones (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    inscripcion_id INTEGER NOT NULL,
    actividad TEXT NOT NULL CHECK (length(trim(actividad)) > 0),
    nota REAL NOT NULL CHECK (nota >= 0.0 AND nota <= 5.0),
    porcentaje REAL NOT NULL CHECK (porcentaje > 0.0 AND porcentaje <= 100.0),
    fecha_registro TEXT NOT NULL DEFAULT (datetime('now')),
    observacion TEXT NOT NULL DEFAULT '',
    UNIQUE (inscripcion_id, actividad),
    FOREIGN KEY (inscripcion_id) REFERENCES inscripciones(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- Índices para acelerar búsquedas y consultas frecuentes
CREATE INDEX IF NOT EXISTS idx_personas_documento ON personas(numero_documento);
CREATE INDEX IF NOT EXISTS idx_aprendices_ficha ON aprendices(codigo_ficha);
CREATE INDEX IF NOT EXISTS idx_cursos_modalidad ON cursos(modalidad_id);
CREATE INDEX IF NOT EXISTS idx_cursos_profesor ON cursos(profesor_id);
CREATE INDEX IF NOT EXISTS idx_inscripciones_aprendiz ON inscripciones(aprendiz_id);
CREATE INDEX IF NOT EXISTS idx_inscripciones_curso ON inscripciones(curso_id);
CREATE INDEX IF NOT EXISTS idx_calificaciones_inscripcion ON calificaciones(inscripcion_id);
