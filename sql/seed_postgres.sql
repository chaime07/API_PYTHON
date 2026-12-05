-- ============================================================================
-- Datos iniciales de ejemplo (Seed) para PostgreSQL
-- ============================================================================

INSERT INTO modalidades (id, nombre, descripcion, activo) VALUES
(1, 'Formación Titulada', 'Programas técnicos y tecnólogos de formación integral.', TRUE),
(2, 'Formación Complementaria', 'Cursos cortos de actualización y fortalecimiento.', TRUE)
ON CONFLICT (id) DO NOTHING;

INSERT INTO personas (id, tipo_documento, numero_documento, nombres, apellidos, correo, telefono, activo) VALUES
(1, 'CC', '1001234567', 'Carlos Andrés', 'Mendoza Ruiz', 'carlos.mendoza@institucion.edu.co', '3001112233', TRUE),
(2, 'CC', '1009876543', 'Laura Sofía', 'Gómez Díaz', 'laura.gomez@institucion.edu.co', '3014445566', TRUE),
(3, 'TI', '1023456789', 'Jaime Andrés', 'Ladino Montealegre', 'jaime.ladino@aprendiz.edu.co', '3107778899', TRUE),
(4, 'CC', '1034567890', 'Karol Daniela', 'Pérez Castro', 'karol.perez@aprendiz.edu.co', '3112223344', TRUE)
ON CONFLICT (id) DO NOTHING;

INSERT INTO profesores (persona_id, especialidad, titulo_academico, fecha_vinculacion) VALUES
(1, 'Desarrollo de Software', 'Ingeniero de Sistemas', '2022-02-01'),
(2, 'Bases de Datos y Analítica', 'Magíster en Ciencias de la Computación', '2023-01-15')
ON CONFLICT (persona_id) DO NOTHING;

INSERT INTO aprendices (persona_id, codigo_ficha, programa_formacion, fecha_ingreso) VALUES
(3, '2875100', 'Análisis y Desarrollo de Software', '2025-02-01'),
(4, '2875100', 'Análisis y Desarrollo de Software', '2025-02-01')
ON CONFLICT (persona_id) DO NOTHING;

INSERT INTO cursos (id, codigo, nombre, descripcion, modalidad_id, profesor_id, cupo_maximo, fecha_inicio, fecha_fin, activo) VALUES
(1, 'ADS-101', 'Programación Orientada a Objetos en Python', 'Fundamentos de POO, SOLID y persistencia.', 1, 1, 30, '2026-02-01', '2026-06-30', TRUE),
(2, 'BDD-201', 'Diseño de Bases de Datos Relacionales', 'MER, modelo relacional, 1FN-3FN y SQL.', 2, 2, 25, '2026-03-01', '2026-05-15', TRUE)
ON CONFLICT (id) DO NOTHING;

INSERT INTO inscripciones (id, aprendiz_id, curso_id, fecha_inscripcion, estado) VALUES
(1, 3, 1, '2026-02-02', 'ACTIVA'),
(2, 3, 2, '2026-03-02', 'ACTIVA'),
(3, 4, 1, '2026-02-02', 'ACTIVA')
ON CONFLICT (id) DO NOTHING;

INSERT INTO calificaciones (id, inscripcion_id, actividad, nota, porcentaje, observacion) VALUES
(1, 1, 'Taller POO', 4.50, 40.00, 'Excelente aplicación de herencia y encapsulamiento'),
(2, 1, 'Proyecto API REST', 4.20, 60.00, 'Cumple arquitectura limpia'),
(3, 2, 'Diagrama MER y 3FN', 4.80, 100.00, 'Diseño normalizado sin anomalías'),
(4, 3, 'Taller POO', 3.80, 40.00, 'Buen manejo de clases')
ON CONFLICT (id) DO NOTHING;

-- Sincronizar secuencias SERIAL tras inserciones con ID explícito
SELECT setval(pg_get_serial_sequence('modalidades', 'id'), COALESCE((SELECT MAX(id) FROM modalidades), 1));
SELECT setval(pg_get_serial_sequence('personas', 'id'), COALESCE((SELECT MAX(id) FROM personas), 1));
SELECT setval(pg_get_serial_sequence('cursos', 'id'), COALESCE((SELECT MAX(id) FROM cursos), 1));
SELECT setval(pg_get_serial_sequence('inscripciones', 'id'), COALESCE((SELECT MAX(id) FROM inscripciones), 1));
SELECT setval(pg_get_serial_sequence('calificaciones', 'id'), COALESCE((SELECT MAX(id) FROM calificaciones), 1));
