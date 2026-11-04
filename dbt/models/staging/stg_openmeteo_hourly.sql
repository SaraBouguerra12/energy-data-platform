select
    code_insee_region,
    cast(time_utc as timestamp) as observed_at_utc,
    cast(temperature_2m as double) as temperature_c,
    cast(wind_speed_10m as double) as wind_speed_kmh,
    cast(precipitation as double) as precipitation_mm,
    cast(cloud_cover as double) as cloud_cover_pct
from {{ source('raw', 'openmeteo_hourly') }}