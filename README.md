# Zoomcamp Prep – Infraestructura local con Docker y PostgreSQL

Entorno local reproducible para ingesta y almacenamiento de datos usando **Docker Compose**, **PostgreSQL**, **pgAdmin** y **Python (Pandas/SQLAlchemy)**, con gestión segura de credenciales y red interna aislada.

## Arquitectura
- **Red interna:** `taxi-net` (`bridge`), para comunicación por DNS interno (`pgdatabase`) entre servicios sin exponer IPs dinámicas.
- **Servicios:**
  - `pgdatabase`: PostgreSQL 13 con persistencia en volumen local.
  - `pgadmin`: Interfaz web de administración en `http://localhost:8080`.
  - `ingesta-zonas`: Contenedor Python que carga `taxi_zone_lookup.csv` en la tabla `taxi_zones`.

## Configuración y ejecución
1. Ir a la carpeta de infraestructura:
   ```bash
   cd postgres_docker
   ```
2. Copiar la plantilla de variables de entorno y completar credenciales:
   ```bash
   cp .env.example .env
   ```
3. Levantar la base de datos y pgAdmin:
   ```bash
   docker compose up -d pgdatabase pgadmin
   ```
4. Ejecutar la ingesta de zonas:
   ```bash
   docker compose run --rm ingesta-zonas
   ```