# ADR 002 : UTC comme seule référence temporelle

## Contexte
eCO2mix fournit `date_heure` en UTC mais `date` et `heure` en heure locale.
À l'heure d'automne, la source n'a qu'un passage de 02:00-02:59 (24 lignes
absentes chaque mois d'octobre pour 12 régions).

## Décision
Toutes les jointures et agrégations utilisent `date_heure` (UTC). Open-Meteo est
appelé avec `timezone=UTC`.

## Alternatives écartées
Heure locale : ambiguë deux fois par an, jointure météo fragile.

## Conséquences
Le jour 2012-12-31 n'a qu'une heure de données (décalage UTC de la source).
Aucun test ne doit exiger 48 relevés par jour et par région.