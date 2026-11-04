select code_insee_region, measured_at_utc, count(*) as n
from {{ ref('stg_eco2mix_regional') }}
group by 1, 2
having count(*) > 1