select *
from {{ ref('stg_eco2mix_regional') }}
where consommation_mw is not null