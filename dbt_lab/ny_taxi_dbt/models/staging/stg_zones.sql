{{ config(materialized='view') }}

select
    "LocationID" as location_id,
    "Borough" as borough,
    "Zone" as zone,
    service_zone
from {{ source('raw_ny_taxi', 'taxi_zones') }}
where "LocationID" is not null
