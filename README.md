# zoomcamp-prep

Práctica local de Ingeniería de Datos integrando **Docker**, **S3Mock**, **PostgreSQL**, **Prefect**, **dbt**, **Terraform** y **Ansible** sobre WSL2 (Ubuntu).

## Estructura del proyecto

- orchestration_lab/: Flujo de Prefect (flujo_taxis.py) y script de inicialización de S3Mock (setup_s3mock.py).
- dbt_lab/ny_taxi_dbt/: Modelos de transformación (stg_yellow_taxis, stg_zones, dm_resumen_diario, dm_rutas_por_borough) y 16 tests de calidad.
- postgres_docker/: Configuración de PostgreSQL y pgAdmin, más archivos .parquet locales (ignorados por Git).
- cloud_lab/: Práctica de infraestructura con Terraform.
- ansible_lab/: Playbooks locales y remotos por SSH (playbook_remote.yml).

## Puesta en marcha

1. **Verificar contenedores base:**
   docker ps --format "table {{.Names}}	{{.Status}}	{{.Ports}}"
   Servicios principales: zoomcamp-s3mock (9090), postgres_docker-pgdatabase-1 (5432), postgres_docker-pgadmin-1 (8080), ubuntu-ssh-lab (2222) y portainer (9000).

2. **Inicializar S3Mock (si se reinició el contenedor):**
   python orchestration_lab/setup_s3mock.py
   Crea el bucket zoomcamp-taxis y sube raw/yellow_tripdata_2021-01.parquet y raw/yellow_tripdata_2021-02.parquet desactivando el checksum automático CRC32 incompatible con S3Mock.

3. **Levantar el worker de Prefect (FLUJO TAXIS):**
   python orchestration_lab/flujo_taxis.py
   Una vez activo, el deployment pipeline-taxis-diario pasa a estado Ready en [http://127.0.0.1:4200](http://127.0.0.1:4200).

4. **Validar modelos y tests en dbt:**
   cd dbt_lab/ny_taxi_dbt && dbt test
