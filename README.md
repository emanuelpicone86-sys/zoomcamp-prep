# zoomcamp-prep

Pipeline de ingeniería de datos end-to-end construido como preparación para el Data Engineering Zoomcamp.

## Arquitectura

```text
Parquet (yellow_tripdata_2021-01)
   │
   ▼
Prefect (orchestration_lab/flujo_taxis.py)
   ├── 1. Lectura del Parquet con PyArrow
   ├── 2. Carga por lotes en PostgreSQL (TRUNCATE + append para no romper vistas)
   ├── 3. dbt run (staging + marts)
   └── 4. dbt test (validación de calidad de datos)
```

## Estructura principal

- `postgres_docker/`: `docker-compose.yaml` con PostgreSQL (`ny_taxi`), pgAdmin y scripts de ingesta.
- `dbt_lab/ny_taxi_dbt/`: proyecto dbt con `sources.yml`, modelos de staging (`stg_yellow_taxis`, `stg_zones`), mart (`dm_rutas_por_borough`) y tests (`schema.yml`).
- `orchestration_lab/`: flujo de Prefect (`flujo_taxis.py`) que encadena ingesta, transformación y tests.
- `sql_lab/`, `terraform_lab/`, `ansible_lab/`, `cloud_lab/`: laboratorios de SQL e infraestructura.

## Cómo ejecutarlo

1. Levantar PostgreSQL:
   ```bash
   docker compose -f postgres_docker/docker-compose.yaml up -d pgdatabase
   ```

2. Correr el pipeline completo (ingesta + dbt run + dbt test):
   ```bash
   python orchestration_lab/flujo_taxis.py
   ```

3. Apagar los contenedores al finalizar:
   ```bash
   docker compose -f postgres_docker/docker-compose.yaml stop
   ```