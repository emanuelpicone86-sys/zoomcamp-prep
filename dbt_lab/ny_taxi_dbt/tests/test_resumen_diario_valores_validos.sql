select *
from {{ ref('dm_resumen_diario') }}
where ingresos_totales < 0
   or total_viajes <= 0