import os
import time
import pandas as pd
import pyarrow.parquet as pq
from sqlalchemy import create_engine

db_user = os.getenv("DB_USER", "root")
db_password = os.getenv("DB_PASSWORD", "root")
db_host = os.getenv("DB_HOST", "localhost")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME", "ny_taxi")

engine = create_engine(f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}")

archivo = os.getenv("ARCHIVO_PARQUET", "yellow_tripdata_2021-01.parquet")
nombre_tabla = "yellow_taxi_data"

print(f"Iniciando lectura por lotes de {archivo} (Parquet)...")

t_inicio = time.time()
parquet_file = pq.ParquetFile(archivo)

# Crea el esquema vacío primero
primero = True
total_filas = 0

for batch in parquet_file.iter_batches(batch_size=250000):
    t0 = time.time()
    df = batch.to_pandas()
    if primero:
        df.head(0).to_sql(name=nombre_tabla, con=engine, if_exists="replace", index=False)
        primero = False
    df.to_sql(name=nombre_tabla, con=engine, if_exists="append", index=False)
    total_filas += len(df)
    print(f"Lote insertado ({len(df)} filas) en {time.time() - t0:.2f} s | Acumulado: {total_filas}")

print(f"¡Ingesta completa desde Parquet! Total: {total_filas} filas en {time.time() - t_inicio:.2f} s")