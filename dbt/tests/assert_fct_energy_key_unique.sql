select region_key, hour_utc, count(*) as n
from {{ ref('fct_energy_hourly') }}
group by 1, 2
having count(*) >= 1