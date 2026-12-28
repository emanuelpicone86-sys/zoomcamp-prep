import os
import subprocess
import boto3
from botocore.config import Config
import pyarrow.parquet as pq
import pandas as pd
from sqlalchemy import create_engine, text
from prefect import flow, task, get_run_logger


@task(name="Descargar Parquet desde S3Mock")
def descargar_desde_s3(bucket: str, key: str, destino_local: str) -> str:
    logger = get_run_logger()
    s3 = boto3.client(
        "s3",
        endpoint_url=os.getenv("S3_ENDPOINT_URL", "http://127.0.0.1:9090"),
        aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "test"),
        aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "test"),
        region_name="us-east-1",
        config=Config(
            request_checksum_calculation="when_required",
            response_checksum_validation="when_required",
        ),
    )
    logger.info(f"Descargando s3://{bucket}/{key} -> {destino_local}")
    s3.download_file(bucket, key, destino_local)
    return destino_local


@task(name="Leer archivo Parquet")
def leer_parquet(ruta_parquet: str):
    logger = get_run_logger()
    logger.info(f"Leyendo archivo Parquet: {ruta_parquet}")
    return pq.ParquetFile(ruta_parquet)


@task(name="Insertar lotes en PostgreSQL (incremental)")
def cargar_a_postgres(parquet_file, table_name: str, db_url: str, anio: int, mes: int):
    logger = get_run_logger()
    engine = create_engine(db_url)

    # Si la tabla ya existe, borra solo los datos del mes que vamos a recargar
    with engine.begin() as conn:
        existe = conn.execute(
            text(
                "SELECT EXISTS (SELECT FROM information_schema.tables WHERE table_name = :t)"
            ),
            {"t": table_name},
        ).scalar()

        if existe:
            logger.info(f"Limpiando registros previos de {anio}-{mes:02d} en {table_name}")
            conn.execute(
                text(f"""
                    DELETE FROM {table_name}
                    WHERE EXTRACT(YEAR FROM tpep_pickup_datetime::timestamp) = :anio
                      AND EXTRACT(MONTH FROM tpep_pickup_datetime::timestamp) = :mes
                """),
                {"anio": anio, "mes": mes},
            )

    total_filas = 0
    for i, batch in enumerate(parquet_file.iter_batches(batch_size=100_000)):
        df = batch.to_pandas()
        df.to_sql(name=table_name, con=engine, if_exists="append", index=False)
        total_filas += len(df)
        logger.info(f"Lote {i + 1} insertado ({total_filas:,} filas acumuladas)")

    logger.info(f"Carga incremental completa para {anio}-{mes:02d}: {total_filas:,} filas")


@task(name="Ejecutar transformaciones y tests en dbt")
def ejecutar_dbt():
    logger = get_run_logger()
    dbt_dir = os.path.join(os.getcwd(), "dbt_lab", "ny_taxi_dbt")

    for comando in [["dbt", "run"], ["dbt", "test"]]:
        logger.info(f"Ejecutando: {' '.join(comando)}")
        resultado = subprocess.run(comando, cwd=dbt_dir, capture_output=True, text=True)
        if resultado.returncode != 0:
            logger.error(resultado.stdout)
            logger.error(resultado.stderr)
            raise RuntimeError(f"Falló {' '.join(comando)}")
        logger.info(f"OK: {' '.join(comando)}")


@flow(name="Pipeline Taxis NY (S3 a PostgreSQL y dbt)")
def flujo_ingesta_taxis(anio: int = 2021, mes: int = 1):
    logger = get_run_logger()
    mes_str = f"{mes:02d}"
    nombre_archivo = f"yellow_tripdata_{anio}-{mes_str}.parquet"
    s3_key = f"raw/{nombre_archivo}"
    destino_local = f"/tmp/{nombre_archivo}"

    logger.info(f"Iniciando ingesta parametrizada para {anio}-{mes_str} ({s3_key})")

    db_user = os.getenv("POSTGRES_USER", "root")
    db_password = os.getenv("POSTGRES_PASSWORD", "root")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("POSTGRES_DB", "ny_taxi")

    db_url = f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

    ruta_parquet = descargar_desde_s3(
        bucket="zoomcamp-taxis",
        key=s3_key,
        destino_local=destino_local,
    )

    parquet_file = leer_parquet(ruta_parquet)
    cargar_a_postgres(parquet_file, "yellow_taxi_data", db_url, anio, mes)
    ejecutar_dbt()


@flow(name="Backfill Taxis NY (múltiples meses)")
def flujo_backfill_taxis(anio: int = 2021, meses: list[int] = [1, 2]):
    for mes in meses:
        flujo_ingesta_taxis(anio=anio, mes=mes)


if __name__ == "__main__":
    flujo_ingesta_taxis.serve(
        name="pipeline-taxis-diario",
        cron="0 6 * * *",
    )