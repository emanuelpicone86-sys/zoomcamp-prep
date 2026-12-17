import pandas as pd

# Creamos una tabla simple simulando movimientos de stock
datos = {
    "producto": ["Harina 000", "Levadura", "Sal fina", "Aceite"],
    "cantidad_kg": [150, 25, 40, 60],
    "deposito": ["Norte", "Norte", "Sur", "Norte"]
}

df = pd.DataFrame(datos)

print("--- Tabla completa ---")
print(df)

print("\n--- Total de kilos por depósito ---")
print(df.groupby("deposito")["cantidad_kg"].sum())