with source as (
    select * from {{ source('raw', 'eco2mix_regional') }}
)

select
    code_insee_region,
    libelle_region,
    nature,
    cast(date_heure as timestamptz) as measured_at_utc,
    try_cast(consommation as integer) as consommation_mw,
    try_cast(thermique as integer) as thermique_mw,
    try_cast(nucleaire as integer) as nucleaire_mw,
    try_cast(eolien as integer) as eolien_mw,
    try_cast(solaire as integer) as solaire_mw,
    try_cast(hydraulique as integer) as hydraulique_mw,
    try_cast(pompage as integer) as pompage_mw,
    try_cast(bioenergies as integer) as bioenergies_mw,
    try_cast(ech_physiques as integer) as ech_physiques_mw,
    -- valeur brute conservée pour la quarantaine
    eolien as eolien_raw
from source