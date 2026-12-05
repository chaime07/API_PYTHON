-- ============================================================================
-- Pruebas SQL de Inserción, Consulta, Actualización y Eliminación (PostgreSQL)
-- ============================================================================

-- 1. INSERCIÓN (CREATE)
INSERT INTO modalidades (nombre, descripcion)
VALUES ('Virtual Complementaria', 'Cursos 100% virtuales.')
ON CONFLICT (nombre) DO NOTHING;

WITH nueva_persona AS (
    INSERT INTO personas (tipo_documento, numero_documento, nombres, apellidos, correo, telefono)
    VALUES ('CC', '9988776655', 'Andrés Felipe', 'Rojas Vega', 'andres.rojas@institucion.edu.co', '3205556677')
    RETURNING id
)
INSERT INTO aprendices (persona_id, codigo_ficha, programa_formacion, fecha_ingreso)
SELECT id, '2900111', 'Desarrollo Web', '2026-01-20'
FROM nueva_persona;

-- 2. CONSULTA (READ)
SELECT p.id, p.numero_documento, p.nombres || ' ' || p.apellidos AS nombre_completo, a.codigo_ficha
FROM personas p
INNER JOIN aprendices a ON a.persona_id = p.id
WHERE p.numero_documento = '9988776655';

-- 3. ACTUALIZACIÓN (UPDATE)
UPDATE personas
SET telefono = '3209998877'
WHERE numero_documento = '9988776655';

-- 4. ELIMINACIÓN (DELETE) - ON DELETE CASCADE elimina el registro hijo en aprendices
DELETE FROM personas
WHERE numero_documento = '9988776655';

DELETE FROM modalidades
WHERE nombre = 'Virtual Complementaria';
