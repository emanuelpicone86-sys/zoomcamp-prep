import pandas as pd
from sqlalchemy import create_engine

# 1. Creamos los datos de ejemplo con Pandas
datos = {
    "producto": ["Harina 000", "Levadura", "Sal fina", "Aceite", "Azucar"],
    "cantidad_kg": [150, 25, 40, 60, 80],
    "deposito": ["Norte", "Norte", "Sur", "Norte", "Sur"]
}
df = pd.DataFrame(datos)

# 2. Configuramos la conexión a PostgreSQL
# Usamos 'localhost' porque este script corre en tu PC/WSL, fuera del contenedor de Docker
engine = create_engine("postgresql+psycopg2://root:root@localhost:5432/ny_taxi")

# 3. Subimos la tabla a PostgreSQL
# if_exists="replace" reemplaza la tabla si ya existe; index=False evita crear una columna extra para el índice
df.to_sql(name="movimientos_stock", con=engine, if_exists="replace", index=False)

print("¡Tabla 'movimientos_stock' cargada con éxito en PostgreSQL!")

# 4. Verificamos leyendo la tabla de vuelta desde la base de datos
df_leido = pd.read_sql("SELECT * FROM movimientos_stock;", con=engine)
print("\n--- Datos leídos desde PostgreSQL ---")
print(df_leido)