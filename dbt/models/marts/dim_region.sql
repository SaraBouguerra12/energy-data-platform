select
    cast(code_insee_region as varchar) as region_key,
    libelle_region as region_name,
    ville_reference as reference_city,
    latitude,
    longitude
from {{ ref('regions') }}
