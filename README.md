cat << 'EOF' > README.md
# Zoomcamp Prep — Pipeline de Datos con Docker, PostgreSQL y Parquet

Repositorio de práctica para el **Data Engineering Zoomcamp**, con infraestructura local reproducible usando **Docker Compose**, **PostgreSQL**, **PyArrow/Parquet**, **SQL**, **Terraform** y **Ansible**.

## Estructura del proyecto
* `postgres_docker/`: Docker Compose (`pgdatabase`, `pgadmin`, `ingesta-zonas` e `ingesta-taxis`), Dockerfiles y scripts de ingesta y conversión a Parquet.
* `sql_lab/`: Consultas analíticas (`queries.sql`).
* `terraform_lab/` y `cloud_lab/`: Prácticas de infraestructura como código (IaC).
* `ansible_lab/`: Automatización de configuración con playbooks e inventarios.

## Benchmark: CSV.gz vs. Parquet
Prueba de lectura local sobre `yellow_tripdata_2021-01` (**1.369.765 filas**):

| Formato | Tamaño en disco | Tiempo de lectura |
| :--- | :---: | :---: |
| `.csv.gz` | 23.87 MB | 1.17 s |
| `.parquet` (Snappy) | 27.06 MB | **0.08 s** (~15x más rápido) |

La ingesta completa por lotes (250.000 filas por lote) desde Parquet hacia PostgreSQL dentro de Docker se completó en **45.63 s**.

## Configuración y ejecución

1. Ir a la carpeta de infraestructura:
   ```bash
   cd postgres_docker