# 1. Imagen base: Linux liviano con Python 3.11 ya instalado
FROM python:3.11-slim

# 2. Carpeta de trabajo dentro del contenedor
WORKDIR /app

# 3. Instalamos las librerías necesarias para leer el CSV y hablar con PostgreSQL
RUN pip install --no-cache-dir pandas sqlalchemy psycopg2-binary

# 4. Copiamos el script y el CSV desde tu PC hacia /app dentro del contenedor
COPY ingerir_zonas.py .
COPY taxi_zone_lookup.csv .

# 5. Comando que se ejecutará automáticamente cuando arranque el contenedor
CMD ["python", "ingerir_zonas.py"]