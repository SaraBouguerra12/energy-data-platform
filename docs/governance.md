# Gouvernance des données

## Propriétaires

| Objet | Type | Propriétaire |
|---|---|---|
| eco2mix_regional | Source | SaraBouguerra12 |
| openmeteo_hourly | Source | SaraBouguerra12 |
| dim_region, dim_date, fct_energy_hourly | Marts | SaraBouguerra12 |

## Données personnelles

Aucune : eCO2mix (consommation et production par région) et Open-Meteo (météo)
ne contiennent aucune donnée sur des personnes. Déclaré `contains_pii: false`
dans chaque contrat. Si une source personnelle est ajoutée, son contrat devra
lister les colonnes concernées et leur masquage.

## Conservation

Historique complet conservé (15 ans), voir `retention_days` dans `contracts/`.

## Secrets

`.env` ignoré par Git, `.env.example` versionné, gitleaks dans la CI.

## Lignage

`raw` (dlt) -> `stg_` -> `int_energy_hourly` -> `fct_energy_hourly`.
Graphe généré par `dbt docs generate` (capture à ajouter).

![Lignage dbt](img/lineage.png)