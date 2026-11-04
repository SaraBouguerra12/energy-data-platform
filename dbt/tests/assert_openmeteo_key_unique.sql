select code_insee_region, observed_at_utc, count(*) as n
from {{ ref('stg_openmeteo_hourly') }}
group by 1, 2
having count(*) > 1