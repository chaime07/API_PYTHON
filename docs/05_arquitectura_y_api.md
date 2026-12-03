# Arquitectura, POO, SOLID y Especificación de la API REST

## 1. Arquitectura en capas
El proyecto está organizado en capas desacopladas dentro de `src/`:
- **`src/domain/`**: Entidades de dominio y excepciones de negocio (sin dependencias de BD ni HTTP).
- **`src/repositories/`**: Interfaces abstractas (`ABC`) e implementaciones concretas para **SQLite** (`sqlite_repositories.py`) y **Memoria** (`memory_repositories.py`).
- **`src/services/`**: Casos de uso y reglas de negocio por módulo (`ProfesorService`, `AprendizService`, `ModalidadService`, `CursoService`, `InscripcionService`, `CalificacionService`, `RendimientoService`).
- **`src/console/`**: Aplicativo de consola adaptado para consumir los servicios con persistencia permanente en SQLite.
- **`src/api/`**: Servidor HTTP / API REST construido en **Python puro** (`http.server.ThreadingHTTPServer` + `BaseHTTPRequestHandler` + `json`), sin frameworks que resuelvan automáticamente la API (sin DRF, Flask ni FastAPI).

## 2. Aplicación de los 4 Pilares de la POO
1. **Abstracción**: `EntidadBase(ABC)` y las interfaces `IRepositorioBase`, `IProfesorRepositorio`, `IAprendizRepositorio`, etc. definen contratos esenciales ocultando detalles de almacenamiento.
2. **Encapsulamiento**: Los atributos sensibles (`_numero_documento`, `_correo`, `_nota`, `_porcentaje`, `_cupo_maximo`, `_estado`) se protegen mediante propiedades (`@property` y setters) que garantizan invariantes de dominio al construir o modificar objetos.
3. **Herencia**: `Profesor` y `Aprendiz` heredan de `Persona` (y esta de `EntidadBase`), reutilizando identificación, contacto y validaciones comunes.
4. **Polimorfismo**: `Profesor` y `Aprendiz` sobrescriben `obtener_rol()`, `resumen()` y `to_dict()`, permitiendo tratar colecciones heterogéneas de personas de forma uniforme.

## 3. Aplicación de los 5 Principios SOLID
1. **SRP (Responsabilidad Única)**: Cada entidad modela un concepto, cada repositorio solo persiste su tabla y cada servicio orquesta un único módulo funcional.
2. **OCP (Abierto/Cerrado)**: Se pueden agregar nuevos tipos de almacenamiento (ej. PostgreSQL) o nuevas estrategias de cálculo sin modificar los servicios existentes.
3. **LSP (Sustitución de Liskov)**: `Profesor` y `Aprendiz` son sustituibles donde se espere `Persona`; `SQLite*Repositorio` y `Memoria*Repositorio` son intercambiables bajo sus interfaces `I*Repositorio`.
4. **ISP (Segregación de Interfaces)**: En lugar de una interfaz monolítica de base de datos, existen interfaces específicas (`IProfesorRepositorio`, `IAprendizRepositorio`, `ICursoRepositorio`, etc.).
5. **DIP (Inversión de Dependencias)**: Los servicios (`src/services/academico_services.py`) dependen exclusivamente de abstracciones (`I*Repositorio`), recibidas por inyección de dependencias en su constructor.

## 4. Endpoints de la API REST (Python puro)

| Módulo | Método | Ruta | Descripción | Códigos HTTP |
|---|---|---|---|---|
| Salud | `GET` | `/api/health` | Verifica estado de la API y conexión SQLite | `200` |
| Modalidades | `GET` | `/api/modalidades` | Lista modalidades | `200` |
| Modalidades | `POST` | `/api/modalidades` | Crea modalidad | `201`, `400`, `409` |
| Profesores | `GET` | `/api/profesores` | Lista profesores (soporta `?q=texto`) | `200` |
| Profesores | `GET` | `/api/profesores/{id}` | Consulta un profesor por ID | `200`, `404` |
| Profesores | `POST` | `/api/profesores` | Registra un profesor | `201`, `400`, `409`, `422` |
| Aprendices | `GET` | `/api/aprendices` | Lista aprendices (soporta `?q=texto`) | `200` |
| Aprendices | `GET` | `/api/aprendices/{id}` | Consulta un aprendiz por ID | `200`, `404` |
| Aprendices | `POST` | `/api/aprendices` | Registra un aprendiz | `201`, `400`, `409`, `422` |
| Cursos | `GET` | `/api/cursos` | Lista cursos | `200` |
| Cursos | `GET` | `/api/cursos/{id}` | Consulta información de un curso | `200`, `404` |
| Cursos | `POST` | `/api/cursos` | Crea un curso | `201`, `400`, `404`, `409`, `422` |
| Cursos | `PATCH` | `/api/cursos/{id}/profesor` | Asigna profesor responsable a un curso | `200`, `400`, `404`, `422` |
| Inscripciones | `GET` | `/api/inscripciones` | Lista inscripciones (`?aprendiz_id=`, `?curso_id=`) | `200` |
| Inscripciones | `GET` | `/api/inscripciones/{id}` | Consulta inscripción por ID | `200`, `404` |
| Inscripciones | `POST` | `/api/inscripciones` | Inscribe un aprendiz en un curso | `201`, `400`, `404`, `409`, `422` |
| Inscripciones | `PATCH` | `/api/inscripciones/{id}/estado` | Cambia estado (`ACTIVA`, `FINALIZADA`, `RETIRADA`, `ANULADA`) | `200`, `400`, `404`, `422` |
| Calificaciones | `GET` | `/api/inscripciones/{id}/calificaciones` | Consulta notas de una inscripción | `200`, `404` |
| Calificaciones | `POST` | `/api/calificaciones` | Registra una nota para una inscripción | `201`, `400`, `404`, `409`, `422` |
| Calificaciones | `PUT` | `/api/calificaciones/{id}` | Modifica una nota existente | `200`, `400`, `404`, `422` |
| Rendimiento | `GET` | `/api/rendimiento/inscripciones/{id}` | Promedio y estado de aprobación de una inscripción | `200`, `404` |
| Rendimiento | `GET` | `/api/rendimiento/aprendices/{id}` | Informe de rendimiento académico por aprendiz | `200`, `404` |
| Rendimiento | `GET` | `/api/rendimiento/cursos/{id}` | Informe de rendimiento académico por curso | `200`, `404` |
