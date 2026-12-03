# Sistema de Gestión Académica (`sistema-gestion-academica`)

Migración progresiva de un aplicativo de consola en Python con persistencia temporal hacia una arquitectura desacoplada basada en **POO**, principios **SOLID**, base de datos relacional (**SQLite 3**) y **API REST en Python puro** (sin frameworks que resuelvan automáticamente la API).

## Entregables de Fase 1 y Arquitectura
- [01_analisis_aplicativo_consola.md](docs/01_analisis_aplicativo_consola.md): Análisis de clases, atributos, métodos, almacenamiento temporal y limitaciones.
- [02_modelo_entidad_relacion.md](docs/02_modelo_entidad_relacion.md): Entidades, cardinalidades (1:1, 1:N, N:M mediante `Inscripcion`) y diagrama MER en Mermaid.
- [03_modelo_relacional_y_normalizacion.md](docs/03_modelo_relacional_y_normalizacion.md): Modelo relacional, normalización **1FN, 2FN y 3FN** y justificación de **SQLite 3**.
- [04_diccionario_de_datos.md](docs/04_diccionario_de_datos.md): Diccionario de datos completo con tipos, tamaños, nulidad, restricciones y claves PK/FK.
- [05_arquitectura_y_api.md](docs/05_arquitectura_y_api.md): 4 pilares de POO, 5 principios SOLID y especificación de endpoints REST.
- [sql/schema.sql](sql/schema.sql), [sql/seed.sql](sql/seed.sql), [sql/crud_pruebas.sql](sql/crud_pruebas.sql): DDL, datos semilla y pruebas CRUD SQL.

## Estructura del proyecto
```text
├── docs/                  # Documentación Fase 1 (MER, Relacional, 1FN-3FN, Diccionario, API)
├── legacy_console/        # Referencia del sistema original en memoria RAM
├── sql/                   # Scripts SQL (esquema, seed y pruebas CRUD)
├── src/
│   ├── api/               # Servidor REST en Python puro (http.server + json)
│   ├── console/           # Aplicativo de consola conectado a SQLite
│   ├── domain/            # Entidades POO y excepciones de dominio
│   ├── repositories/      # Interfaces (DIP/ISP) e implementaciones SQLite y Memoria
│   ├── services/          # Lógica de negocio por módulo
│   └── container.py       # Inyección de dependencias
└── tests/                 # Pruebas de BD CRUD, servicios y endpoints REST
```

## Instalación y ejecución
1. Activar entorno virtual e instalar dependencias mínimas (`python-dotenv`):
   ```powershell
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
2. Ejecutar todas las pruebas automatizadas:
   ```powershell
   .\.venv\Scripts\python.exe -m unittest discover -s tests -v
   ```
3. Iniciar la API REST (Python puro en `http://127.0.0.1:8000`):
   ```powershell
   .\.venv\Scripts\python.exe -m src.api.server
   ```
4. Iniciar el aplicativo de consola con persistencia SQLite:
   ```powershell
   .\.venv\Scripts\python.exe -m src.console.app
   ```
