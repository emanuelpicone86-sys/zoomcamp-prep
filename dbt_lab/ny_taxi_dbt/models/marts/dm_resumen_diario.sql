{{ config(materialized='table') }}

select
    cast(t.pickup_datetime as date) as fecha,
    pz.borough as borough_origen,
    count(*) as total_viajes,
    round(avg(t.trip_distance)::numeric, 2) as distancia_promedio,
    round(sum(t.total_amount)::numeric, 2) as ingresos_totales,
    round(avg(t.total_amount)::numeric, 2) as ticket_promedio,
    round(avg(t.tip_amount)::numeric, 2) as propina_promedio
from {{ ref('stg_yellow_taxis') }} t
join {{ ref('stg_zones') }} pz
    on t.pickup_location_id = pz.location_id
group by 1, 2
order by 1, 2