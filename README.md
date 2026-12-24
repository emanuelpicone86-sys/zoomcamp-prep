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

## Local End-to-End Pipeline (S3Mock + Prefect + PostgreSQL + dbt)

Pipeline de datos local sin costos de nube que simula un flujo productivo completo:

1. **Data Lake local (`adobe/s3mock`)**: almacena `raw/yellow_tripdata_2021-01.parquet` en el bucket `zoomcamp-taxis` (`[http://127.0.0.1:9090](http://127.0.0.1:9090)`).
2. **Orquestación (Prefect)**: `orchestration_lab/flujo_taxis.py` (`Pipeline Taxis NY (S3 a PostgreSQL y dbt)`) ejecuta 4 tareas:
   - Descarga del Parquet desde `s3mock` con `boto3`.
   - Lectura en lotes con `PyArrow`.
   - Carga en PostgreSQL (`ny_taxi`, tabla `yellow_taxi_data`, 1.369.765 filas).
   - Ejecución de `dbt run` y `dbt test` sobre `dbt_lab/ny_taxi_dbt`.
3. **Transformación (dbt)**: modelos y tests sobre las tablas cargadas en PostgreSQL.

### Ejecución rápida
```bash
# Terminal 1: levantar servidor Prefect
prefect server start

# Terminal 2: registrar y servir el flujo
export PREFECT_API_URL=http://127.0.0.1:4200/api
python orchestration_lab/flujo_taxis.py
```

Luego disparar el deployment **`pipeline-taxis-diario`** desde `[http://127.0.0.1:4200](http://127.0.0.1:4200)`.