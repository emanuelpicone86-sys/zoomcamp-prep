import os
import subprocess
import time
import boto3
import pyarrow.parquet as pq
from botocore.config import Config
from prefect import flow, get_run_logger, task
from prefect.cache_policies import NO_CACHE
from sqlalchemy import create_engine, inspect, text


@task(name="Descargar Parquet desde S3 (s3mock)", retries=3, retry_delay_seconds=5, cache_policy=NO_CACHE)
def descargar_desde_s3(bucket: str, key: str, destino_local: str) -> str:
    logger = get_run_logger()
    s3 = boto3.client(
        "s3",
        endpoint_url="http://127.0.0.1:9090",
        aws_access_key_id="test",
        aws_secret_access_key="test",
        region_name="us-east-1",
        config=Config(
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        ),
    )
    logger.info(f"Descargando s3://{bucket}/{key} -> {destino_local}")
    s3.download_file(bucket, key, destino_local)
    return destino_local


@task(name="Leer archivo Parquet", retries=2, retry_delay_seconds=5, cache_policy=NO_CACHE)
def leer_parquet(ruta_parquet: str):
    logger = get_run_logger()
    logger.info(f"Abriendo Parquet: {ruta_parquet}")
    return pq.ParquetFile(ruta_parquet)


@task(name="Insertar lotes en PostgreSQL", retries=3, retry_delay_seconds=10, cache_policy=NO_CACHE)
def cargar_a_postgres(parquet_file, nombre_tabla: str, db_url: str, batch_size: int = 250000):
    logger = get_run_logger()
    engine = create_engine(db_url)

    t_inicio = time.time()
    primero = True
    total_filas = 0
    tabla_existe = inspect(engine).has_table(nombre_tabla)

    for batch in parquet_file.iter_batches(batch_size=batch_size):
        t0 = time.time()
        df = batch.to_pandas()
        if primero:
            if tabla_existe:
                with engine.begin() as conn:
                    conn.execute(text(f'TRUNCATE TABLE "{nombre_tabla}"'))
                logger.info(f"Tabla '{nombre_tabla}' vaciada con TRUNCATE (sin romper vistas de dbt)")
            else:
                df.head(0).to_sql(name=nombre_tabla, con=engine, if_exists="replace", index=False)
            primero = False
        df.to_sql(name=nombre_tabla, con=engine, if_exists="append", index=False)
        total_filas += len(df)
        logger.info(f"Lote insertado ({len(df)} filas) en {time.time() - t0:.2f} s | Acumulado: {total_filas}")

    logger.info(f"Ingesta completa: {total_filas} filas en {time.time() - t_inicio:.2f} s")
    return total_filas


@task(name="Ejecutar transformaciones y tests en dbt", cache_policy=NO_CACHE)
def ejecutar_dbt():
    logger = get_run_logger()
    for comando in [["dbt", "run"], ["dbt", "test"]]:
        logger.info(f"Ejecutando: {' '.join(comando)}")
        resultado = subprocess.run(
            comando,
            cwd="dbt_lab/ny_taxi_dbt",
            capture_output=True,
            text=True,
        )
        if resultado.returncode != 0:
            logger.error(resultado.stdout)
            logger.error(resultado.stderr)
            raise RuntimeError(f"Falló {' '.join(comando)}")
        logger.info(f"OK: {' '.join(comando)}")


@flow(name="Pipeline Taxis NY (S3 a PostgreSQL y dbt)")
def flujo_ingesta_taxis():
    db_user = os.getenv("POSTGRES_USER", "root")
    db_password = os.getenv("POSTGRES_PASSWORD", "root")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("POSTGRES_DB", "ny_taxi")

    db_url = f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

    ruta_parquet = descargar_desde_s3(
        bucket="zoomcamp-taxis",
        key="raw/yellow_tripdata_2021-01.parquet",
        destino_local="/tmp/yellow_tripdata_2021-01.parquet",
    )

    parquet_file = leer_parquet(ruta_parquet)
    cargar_a_postgres(parquet_file, "yellow_taxi_data", db_url)
    ejecutar_dbt()


if __name__ == "__main__":
    flujo_ingesta_taxis.serve(
        name="pipeline-taxis-diario",
        cron="0 6 * * *",  # Todos los días a las 06:00 AM
    )