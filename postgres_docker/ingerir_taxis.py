import os
import time
import pandas as pd
from sqlalchemy import create_engine

# Lee variables de entorno (en Docker toma DB_HOST=pgdatabase; en local usa los defaults)
db_user = os.getenv("DB_USER", "root")
db_password = os.getenv("DB_PASSWORD", "root")
db_host = os.getenv("DB_HOST", "localhost")
db_port = os.getenv("DB_PORT", "5432")
db_name = os.getenv("DB_NAME", "ny_taxi")

engine = create_engine(f"postgresql+psycopg2://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}")

archivo = os.getenv("ARCHIVO_CSV", "yellow_tripdata_2021-01.csv.gz")
nombre_tabla = "yellow_taxi_data"
print(f"Iniciando lectura por lotes de {archivo}...")

# 2. Creamos un iterador que lee de a 250.000 filas (Pandas descomprime el .gz solo)
df_iter = pd.read_csv(
    archivo,
    iterator=True,
    chunksize=250000,
    low_memory=False
)
# 3. Tomamos el primer lote para crear la tabla vacía con los nombres de columnas correctos
df = next(df_iter)

# Convertimos las columnas de fecha a formato datetime real
df.tpep_pickup_datetime = pd.to_datetime(df.tpep_pickup_datetime)
df.tpep_dropoff_datetime = pd.to_datetime(df.tpep_dropoff_datetime)

# head(n=0) crea solo el esqueleto/esquema de la tabla; replace borra si ya existía
df.head(n=0).to_sql(name=nombre_tabla, con=engine, if_exists="replace", index=False)

# Insertamos el primer lote
t_inicio = time.time()
df.to_sql(name=nombre_tabla, con=engine, if_exists="append", index=False)
print(f"Lote 1 insertado ({len(df)} filas) en {time.time() - t_inicio:.2f} segundos.")

# 4. Recorremos el resto de los lotes hasta terminar el archivo
lote = 2
for df in df_iter:
    t_inicio = time.time()
    
    df.tpep_pickup_datetime = pd.to_datetime(df.tpep_pickup_datetime)
    df.tpep_dropoff_datetime = pd.to_datetime(df.tpep_dropoff_datetime)
    
    df.to_sql(name=nombre_tabla, con=engine, if_exists="append", index=False)
    print(f"Lote {lote} insertado ({len(df)} filas) en {time.time() - t_inicio:.2f} segundos.")
    lote += 1

print("\n¡Ingesta completa! Todos los registros están en PostgreSQL.")