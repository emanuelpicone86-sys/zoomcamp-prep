import os
import time
import pandas as pd

csv_path = "postgres_docker/yellow_tripdata_2021-01.csv.gz"
parquet_path = "postgres_docker/yellow_tripdata_2021-01.parquet"

# 1. Medir lectura del CSV.gz
t0 = time.time()
df = pd.read_csv(csv_path, low_memory=False)
df["tpep_pickup_datetime"] = pd.to_datetime(df["tpep_pickup_datetime"])
df["tpep_dropoff_datetime"] = pd.to_datetime(df["tpep_dropoff_datetime"])
t_csv = time.time() - t0

# 2. Guardar como Parquet
df.to_parquet(parquet_path, index=False)

# 3. Medir lectura del Parquet
t0 = time.time()
_ = pd.read_parquet(parquet_path)
t_parquet = time.time() - t0

# 4. Comparar resultados
mb_csv = os.path.getsize(csv_path) / (1024 * 1024)
mb_parquet = os.path.getsize(parquet_path) / (1024 * 1024)

print(f"CSV.gz  -> Tamaño: {mb_csv:.2f} MB | Lectura: {t_csv:.2f} s")
print(f"Parquet -> Tamaño: {mb_parquet:.2f} MB | Lectura: {t_parquet:.2f} s")