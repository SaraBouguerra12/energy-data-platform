select
    count(*) filter (where temperature_c is null) * 1.0 / count(*) as missing_rate
from {{ ref('fct_energy_hourly') }}
having count(*) filter (where temperature_c is null) * 1.0 / count(*) > 0.0001