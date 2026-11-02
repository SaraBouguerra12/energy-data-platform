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
