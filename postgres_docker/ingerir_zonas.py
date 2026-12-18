import os
import pandas as pd
from sqlalchemy import create_engine

# Leemos las credenciales desde variables de entorno (con valores por defecto si faltan)
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "root")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "ny_taxi")
CSV_PATH = os.getenv("CSV_PATH", "taxi_zone_lookup.csv")

connection_string = (
    f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)
engine = create_engine(connection_string)

df = pd.read_csv(CSV_PATH)
df.to_sql(name="taxi_zones", con=engine, if_exists="replace", index=False)

print(f"¡Tabla 'taxi_zones' cargada con {len(df)} zonas desde {CSV_PATH}!")