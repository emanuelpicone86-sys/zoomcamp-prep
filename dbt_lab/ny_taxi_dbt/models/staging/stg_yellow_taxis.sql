{{ config(materialized='view') }}

select
    "VendorID" as vendor_id,
    tpep_pickup_datetime::timestamp as pickup_datetime,
    tpep_dropoff_datetime::timestamp as dropoff_datetime,
    passenger_count,
    trip_distance,
    "PULocationID" as pickup_location_id,
    "DOLocationID" as dropoff_location_id,
    tip_amount,
    total_amount
from {{ source('raw_ny_taxi', 'yellow_taxi_data') }}
where "PULocationID" is not null
  and "DOLocationID" is not null