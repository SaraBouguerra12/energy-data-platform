with energy as (
    select
        code_insee_region,
        date_trunc('hour', measured_at_utc) as hour_utc,
        avg(consommation_mw) as consommation_mw,
        avg(nucleaire_mw) as nucleaire_mw,
        avg(eolien_mw) as eolien_mw,
        avg(solaire_mw) as solaire_mw,
        avg(hydraulique_mw) as hydraulique_mw,
        avg(thermique_mw) as thermique_mw,
        avg(bioenergies_mw) as bioenergies_mw,
        avg(ech_physiques_mw) as ech_physiques_mw,
        count(*) as nb_releves
    from {{ ref('stg_eco2mix_valid') }}
    group by 1, 2
),
weather as (
    select
        code_insee_region,
        cast(observed_at_utc as timestamptz) as hour_utc,
        temperature_c, wind_speed_kmh, precipitation_mm
    from {{ ref('stg_openmeteo_hourly') }}
)
select e.*, w.temperature_c, w.wind_speed_kmh, w.precipitation_mm
from energy e
left join weather w using (code_insee_region, hour_utc)
