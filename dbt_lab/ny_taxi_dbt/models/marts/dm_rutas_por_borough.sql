{{ config(materialized='table') }}

select
    pz.borough as borough_origen,
    pz.zone as zona_origen,
    dz.zone as zona_destino,
    count(*) as total_viajes,
    round(avg(t.trip_distance)::numeric, 2) as distancia_promedio,
    round(sum(t.total_amount)::numeric, 2) as ingresos_totales
from {{ ref('stg_yellow_taxis') }} t
join {{ ref('stg_zones') }} pz on t.pickup_location_id = pz.location_id
join {{ ref('stg_zones') }} dz on t.dropoff_location_id = dz.location_id
group by 1, 2, 3
order by total_viajes desc
