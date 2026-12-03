# Fase 1: Modelo Entidad-Relación (MER)

## 1. Entidades identificadas
De acuerdo con el análisis del dominio académico, se definen las siguientes 7 entidades:
1. **`Persona`**: Centraliza los datos de identificación y contacto comunes para evitar duplicidad entre docentes y estudiantes.
2. **`Profesor`**: Especialización de `Persona` con datos propios de vinculación docente.
3. **`Aprendiz`**: Especialización de `Persona` con datos propios de su ficha y programa de formación.
4. **`Modalidad`**: Catálogo de modalidades académicas (ej. *Formación Titulada*, *Formación Complementaria*).
5. **`Curso`**: Unidad académica ofertada en una modalidad y dirigida por un profesor responsable.
6. **`Inscripcion`**: Entidad asociativa que resuelve la relación muchos a muchos (N:M) entre `Aprendiz` y `Curso`.
7. **`Calificacion`**: Registra las notas parciales o actividades evaluadas dentro de una `Inscripcion`.

## 2. Relaciones y cardinalidades
- **`Persona` (1) — (0..1) `Profesor`** (`1:1` de especialización): Toda fila en `profesores` corresponde exactamente a una fila en `personas` mediante clave primaria compartida (`persona_id`).
- **`Persona` (1) — (0..1) `Aprendiz`** (`1:1` de especialización): Toda fila en `aprendices` corresponde exactamente a una fila en `personas` mediante clave primaria compartida (`persona_id`).
- **`Modalidad` (1) — (N) `Curso`** (`1:N`): Una modalidad agrupa muchos cursos; cada curso pertenece obligatoriamente a una modalidad.
- **`Profesor` (1) — (N) `Curso`** (`1:N`): Un profesor puede dirigir varios cursos; un curso tiene un profesor responsable (opcional al crearse, asignable posteriormente).
- **`Aprendiz` (N) — (M) `Curso` resuelta por `Inscripcion`**:
  - **`Aprendiz` (1) — (N) `Inscripcion`** (`1:N`)
  - **`Curso` (1) — (N) `Inscripcion`** (`1:N`)
- **`Inscripcion` (1) — (N) `Calificacion`** (`1:N`): Una inscripción puede tener múltiples calificaciones (por actividad); cada calificación pertenece a una única inscripción.

## 3. Diagrama Entidad-Relación (Mermaid)

```mermaid
erDiagram
    PERSONA {
        int id PK
        string tipo_documento
        string numero_documento UK
        string nombres
        string apellidos
        string correo UK
        string telefono
        bool activo
        datetime creado_en
    }

    PROFESOR {
        int persona_id PK, FK
        string especialidad
        string titulo_academico
        date fecha_vinculacion
    }

    APRENDIZ {
        int persona_id PK, FK
        string codigo_ficha
        string programa_formacion
        date fecha_ingreso
    }

    MODALIDAD {
        int id PK
        string nombre UK
        string descripcion
        bool activo
    }

    CURSO {
        int id PK
        string codigo UK
        string nombre
        string descripcion
        int modalidad_id FK
        int profesor_id FK
        int cupo_maximo
        date fecha_inicio
        date fecha_fin
        bool activo
    }

    INSCRIPCION {
        int id PK
        int aprendiz_id FK
        int curso_id FK
        date fecha_inscripcion
        string estado
    }

    CALIFICACION {
        int id PK
        int inscripcion_id FK
        string actividad
        float nota
        float porcentaje
        datetime fecha_registro
        string observacion
    }

    PERSONA ||--o| PROFESOR : "es"
    PERSONA ||--o| APRENDIZ : "es"
    MODALIDAD ||--o{ CURSO : "clasifica"
    PROFESOR ||--o{ CURSO : "dirige"
    APRENDIZ ||--o{ INSCRIPCION : "realiza"
    CURSO ||--o{ INSCRIPCION : "recibe"
    INSCRIPCION ||--o{ CALIFICACION : "registra"
```
