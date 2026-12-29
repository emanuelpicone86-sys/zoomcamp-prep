from pathlib import Path
import boto3
from botocore.config import Config

ENDPOINT = "http://localhost:9090"
BUCKET = "zoomcamp-taxis"
DATA_DIR = Path("postgres_docker")
FILES = [
    "yellow_tripdata_2021-01.parquet",
    "yellow_tripdata_2021-02.parquet",
]

s3 = boto3.client(
    "s3",
    endpoint_url=ENDPOINT,
    aws_access_key_id="test",
    aws_secret_access_key="test",
    region_name="us-east-1",
    config=Config(
        request_checksum_calculation="when_required",
        response_checksum_validation="when_required",
    ),
)

# Crear el bucket si no existe
existing_buckets = [b["Name"] for b in s3.list_buckets().get("Buckets", [])]
if BUCKET not in existing_buckets:
    s3.create_bucket(Bucket=BUCKET)
    print(f"Bucket creado: {BUCKET}")
else:
    print(f"Bucket ya existe: {BUCKET}")

# Subir archivos Parquet locales
for filename in FILES:
    local_path = DATA_DIR / filename
    s3_key = f"raw/{filename}"
    if not local_path.exists():
        print(f"[AVISO] No se encontró {local_path}, se omite.")
        continue
    with open(local_path, "rb") as f:
        s3.put_object(Bucket=BUCKET, Key=s3_key, Body=f)
    print(f"Subido: s3://{BUCKET}/{s3_key}")

objects = [o["Key"] for o in s3.list_objects_v2(Bucket=BUCKET).get("Contents", [])]
print("Objetos en S3Mock:", objects)
