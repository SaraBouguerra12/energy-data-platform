# Sources de données

| | eCO2mix régional consolidé | eCO2mix national consolidé | Open-Meteo archive |
|---|---|---|---|
| URL | odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/eco2mix-regional-cons-def | ...eco2mix-national-cons-def | archive-api.open-meteo.com/v1/archive |
| Format | JSON (API) et CSV (export, séparateur ;) | idem | JSON |
| Clé nécessaire | Non | Non | Non (à confirmer) |
| Volume | 2 874 816 lignes (vérifié) | à vérifier | 1 appel par région |
| Pas de temps | 30 min | 30 min | 1 heure |
| Mise à jour | quotidienne, retard d'environ 2 mois | idem | quotidienne |
| Limite d'appels | 10 000 000 par jour (vérifié) | idem | à compléter |

## Pièges relevés
- date_heure est en UTC, heure et date sont en heure locale
- colonne eolien de type texte (valeurs non numériques probables)
- colonne vide column_30 à ignorer
- ech_physiques négatif = export, positif = import
- Heure d'automne : la source ne contient qu'un passage de 02:00-02:59 locale
  (24 lignes absentes chaque mois d'octobre pour 12 régions). Les modèles dbt
  ne doivent donc pas exiger 48 relevés par jour et par région : le test de
  complétude tolère 46 relevés le jour du changement d'heure d'automne.
- Les 24 premières lignes de l'historique sont datées du 2012-12-31 en UTC.
- Les données s'arrêtent le 31/08/2026 à 21:30 UTC (retard d'environ 2 mois).