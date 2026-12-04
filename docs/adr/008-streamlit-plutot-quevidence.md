# ADR 008 : Streamlit pour le tableau de bord

## Contexte
Le tableau de bord doit répondre aux 3 questions métier, en lisant uniquement les marts.
Evidence (version npm) était prévu. Pendant l'installation, le template officiel s'est
révélé déprécié : son package.json ne déclare plus de dépendances, et le nouveau CLI
passe par Evidence Studio (compte requis, CLI en alpha).

## Décision
Streamlit, en Python, lisant DuckDB en lecture seule (connexion éphémère, sans verrou
durable). Une page unique avec trois sections et un bandeau de santé des données.

## Alternatives écartées
- Evidence : dépend d'un compte cloud, contraire à la contrainte « aucun compte payant »
  et fragile pour une démonstration.
- Metabase : environ 1 à 2 Go de mémoire, trop lourd avec 3,7 Go alloués à Docker.

## Conséquences
- Aucun outil Node à installer : Python suffit.
- DuckDB n'accepte qu'un écrivain : le tableau de bord ne doit pas tourner pendant
  le flow quotidien (lecture seule, mais verrou d'écriture exclusif).
- Le bandeau « santé des données » (lignes, dernière heure, quarantaine) répond à une
  exigence avancée de l'énoncé.