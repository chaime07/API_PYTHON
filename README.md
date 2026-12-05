# Sistema de Gestión Académica (`sistema-gestion-academica`)

Migración progresiva de un aplicativo de consola en Python con persistencia temporal hacia una arquitectura desacoplada basada en **POO**, principios **SOLID**, base de datos relacional (**PostgreSQL** / **SQLite 3**) y **API REST en Python puro** (sin frameworks que resuelvan automáticamente la API).

## Entregables de Fase 1 y Arquitectura
- [01_analisis_aplicativo_consola.md](docs/01_analisis_aplicativo_consola.md): Análisis de clases, atributos, métodos, almacenamiento temporal y limitaciones.
- [02_modelo_entidad_relacion.md](docs/02_modelo_entidad_relacion.md): Entidades, cardinalidades (1:1, 1:N, N:M mediante `Inscripcion`) y diagrama MER en Mermaid.
- [03_modelo_relacional_y_normalizacion.md](docs/03_modelo_relacional_y_normalizacion.md): Modelo relacional, normalización **1FN, 2FN y 3FN** y justificación de BD relacional.
- [04_diccionario_de_datos.md](docs/04_diccionario_de_datos.md): Diccionario de datos completo con tipos, tamaños, nulidad, restricciones y claves PK/FK.
- [05_arquitectura_y_api.md](docs/05_arquitectura_y_api.md): 4 pilares de POO, 5 principios SOLID y especificación de endpoints REST.
- [sql/schema_postgres.sql](sql/schema_postgres.sql), [sql/schema.sql](sql/schema.sql), [sql/seed_postgres.sql](sql/seed_postgres.sql), [sql/seed.sql](sql/seed.sql), [sql/crud_pruebas_postgres.sql](sql/crud_pruebas_postgres.sql), [sql/crud_pruebas.sql](sql/crud_pruebas.sql): DDL, datos semilla y pruebas CRUD SQL.

## Estructura del proyecto
```text
├── docs/                  # Documentación Fase 1 (MER, Relacional, 1FN-3FN, Diccionario, API)
├── legacy_console/        # Referencia del sistema original en memoria RAM
├── sql/                   # Scripts SQL (PostgreSQL, SQLite, seed y pruebas CRUD)
├── src/
│   ├── api/               # Servidor API REST en Python puro (http.server + json)
│   ├── console/           # Aplicativo de consola conectado a BD (PostgreSQL o SQLite)
│   ├── domain/            # Entidades POO y excepciones de dominio
│   ├── repositories/      # Interfaces (DIP/ISP) e implementaciones PostgreSQL, SQLite y Memoria
│   ├── services/          # Lógica de negocio por módulo
│   └── container.py       # Inyección de dependencias (lee DB_ENGINE desde .env)
├── tests/                 # Pruebas de BD CRUD, servicios y endpoints REST
└── docker-compose.yml     # Servicio PostgreSQL 16 en Docker
```

## Instalación y configuración

1. Activar entorno virtual e instalar dependencias (`psycopg` y `python-dotenv`):
   ```powershell
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Configurar variables de entorno en `.env` (puedes usar [.env.example](.env.example) como base):
   - **Con PostgreSQL en Docker:** abre Docker Desktop, ajusta `DB_PORT` si el puerto `5432` está ocupado en tu máquina (por defecto `docker-compose.yml` usa `5433:5432`), y levanta el contenedor:
     ```powershell
     docker compose up -d
     ```
     > Las tablas se crean automáticamente al iniciar la API o la consola mediante `sql/schema_postgres.sql`.
   - **Con SQLite (sin servidor externo):** establece `DB_ENGINE=sqlite` y `DB_PATH=data/academico.db` en `.env`.

## Ejecución

1. **Iniciar la API REST** (Python puro en `http://127.0.0.1:8000`):
   ```powershell
   .\.venv\Scripts\python.exe -m src.api.server
   ```
   - Raíz (lista de endpoints): `http://127.0.0.1:8000/`
   - Estado de la API: `http://127.0.0.1:8000/api/health`

2. **Iniciar el aplicativo de consola** (conectado a la BD configurada en `.env`):
   ```powershell
   .\.venv\Scripts\python.exe -m src.console.app
   ```

3. **Ejecutar todas las pruebas automatizadas:**
   ```powershell
   .\.venv\Scripts\python.exe -m unittest discover -s tests -v
   ```
