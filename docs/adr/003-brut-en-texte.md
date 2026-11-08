# ADR 003 : Brut chargé en texte, typage en staging

## Contexte
La colonne `eolien` est de type texte dans la source : 120 lignes contiennent
`-` ou `ND` à la place d'un nombre.

## Décision
dlt charge tout en texte (couche raw fidèle à la source). Le typage se fait en
staging avec `try_cast` : les valeurs invalides deviennent NULL et sont listées
dans `stg_eco2mix_quarantine`.

## Alternatives écartées
Typer à l'ingestion : le chargement planterait ou perdrait silencieusement les lignes.

## Conséquences
Une ligne n'est rejetée que si `consommation` est nulle. Une valeur `eolien`
invalide reste visible dans la quarantaine sans bloquer la ligne.