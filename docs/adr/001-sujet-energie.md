# ADR 001 : Sujet énergie (eCO2mix + Open-Meteo)

## Contexte
Il fallait un sujet avec au moins deux sources, dont une API, plus d'un million
de lignes, et un risque technique faible.

## Décision
Données régionales eCO2mix (RTE, open data) croisées avec la météo Open-Meteo.
Aucune clé nécessaire, historique profond (4,3 millions de lignes brutes),
questions métier claires (part de renouvelable, lien consommation/température).

## Alternatives écartées
- Vélos en libre-service : pas d'historique à rejouer, le volume dépend du temps de collecte.
- Commerce en ligne : données synthétiques, moins de contraintes réelles.

## Conséquences
La source consolidée a environ 2 mois de retard : la fraîcheur se mesure en jours.
Une source temps réel (eco2mix-regional-tr) reste possible pour le niveau 3.