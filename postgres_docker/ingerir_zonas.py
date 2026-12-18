import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg2://root:root@localhost:5432/ny_taxi")
df = pd.read_csv("postgres_docker/taxi_zone_lookup.csv")
df.to_sql(name="taxi_zones", con=engine, if_exists="replace", index=False)
print(f"¡Tabla 'taxi_zones' cargada con {len(df)} zonas!")