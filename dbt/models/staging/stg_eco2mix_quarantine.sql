select
    code_insee_region,
    measured_at_utc,
    case
        when eolien_mw is null then 'eolien_non_numerique'
        when consommation_mw is null then 'consommation_nulle'
    end as rejection_reason,
    eolien_raw
from {{ ref('stg_eco2mix_regional') }}
where eolien_mw is null
   or consommation_mw is null