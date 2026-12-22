-- 1. Conteo total y rango de fechas
SELECT
    COUNT(*) AS total_viajes,
    MIN(tpep_pickup_datetime) AS primer_viaje,
    MAX(tpep_pickup_datetime) AS ultimo_viaje
FROM yellow_taxi_data;

-- 2. JOIN: Top 10 zonas de origen con más viajes
SELECT
    z."Borough",
    z."Zone",
    COUNT(*) AS cantidad_viajes,
    ROUND(AVG(t.total_amount)::numeric, 2) AS tarifa_promedio
FROM yellow_taxi_data t
JOIN taxi_zones z
    ON t."PULocationID" = z."LocationID"
GROUP BY z."Borough", z."Zone"
ORDER BY cantidad_viajes DESC
LIMIT 10;

-- 3. DATE_TRUNC: Viajes y facturación por día
SELECT
    DATE_TRUNC('day', tpep_pickup_datetime)::date AS dia,
    COUNT(*) AS viajes,
    ROUND(SUM(total_amount)::numeric, 2) AS facturacion_total
FROM yellow_taxi_data
WHERE tpep_pickup_datetime >= '2021-01-01'
  AND tpep_pickup_datetime < '2021-02-01'
GROUP BY dia
ORDER BY dia;

-- 4. CTE + LAG (Window Function): Variación de facturación día a día
WITH facturacion_diaria AS (
    SELECT
        DATE_TRUNC('day', tpep_pickup_datetime)::date AS dia,
        ROUND(SUM(total_amount)::numeric, 2) AS total_dia
    FROM yellow_taxi_data
    WHERE tpep_pickup_datetime >= '2021-01-01'
      AND tpep_pickup_datetime < '2021-02-01'
    GROUP BY dia
)
SELECT
    dia,
    total_dia,
    LAG(total_dia) OVER (ORDER BY dia) AS total_dia_anterior,
    ROUND((total_dia - LAG(total_dia) OVER (ORDER BY dia))::numeric, 2) AS diferencia
FROM facturacion_diaria
ORDER BY dia;

-- 5. ROW_NUMBER (Window Function): Top 3 rutas más frecuentes por cada Borough de origen
WITH rutas AS (
    SELECT
        zpu."Borough" AS borough_origen,
        zpu."Zone" AS zona_origen,
        zdo."Zone" AS zona_destino,
        COUNT(*) AS viajes
    FROM yellow_taxi_data t
    JOIN taxi_zones zpu ON t."PULocationID" = zpu."LocationID"
    JOIN taxi_zones zdo ON t."DOLocationID" = zdo."LocationID"
    GROUP BY zpu."Borough", zpu."Zone", zdo."Zone"
),
ranking AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY borough_origen ORDER BY viajes DESC) AS puesto
    FROM rutas
)
SELECT
    borough_origen,
    zona_origen,
    zona_destino,
    viajes,
    puesto
FROM ranking
WHERE puesto <= 3
ORDER BY borough_origen, puesto;