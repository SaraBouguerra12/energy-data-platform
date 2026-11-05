{{
    config(
        materialized='incremental',
        unique_key=['region_key', 'hour_utc'],
        incremental_strategy='delete+insert'
    )
}}

select
    code_insee_region as region_key,
    cast(hour_utc as date) as date_day,
    hour_utc,
    consommation_mw, nucleaire_mw, eolien_mw, solaire_mw,
    hydraulique_mw, thermique_mw, bioenergies_mw, ech_physiques_mw,
    coalesce(nucleaire_mw,0) + coalesce(eolien_mw,0) + coalesce(solaire_mw,0)
        + coalesce(hydraulique_mw,0) + coalesce(thermique_mw,0) + coalesce(bioenergies_mw,0) as production_mw,
    coalesce(eolien_mw,0) + coalesce(solaire_mw,0) + coalesce(hydraulique_mw,0) + coalesce(bioenergies_mw,0) as renouvelable_mw,
    temperature_c, wind_speed_kmh, precipitation_mm,
    nb_releves
from {{ ref('int_energy_hourly') }}

{% if is_incremental() %}
where hour_utc >= (select max(hour_utc) - interval 3 day from {{ this }})
{% endif %}