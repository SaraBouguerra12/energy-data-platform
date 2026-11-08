# ADR 005 : Fenêtre glissante J-60 pour l'ingestion quotidienne

## Contexte
Le jeu eCO2mix consolidé est publié avec environ deux mois de retard (68 jours au
07/11/2026). Traiter « hier » renverrait zéro ligne chaque jour.

## Décision
Chaque run traite la fenêtre J-60 à J-1, en une requête par source. Une fenêtre
vide pour eCO2mix est tolérée (`EmptyPeriodError` capturée dans le flow). Les
données arrivent dès leur publication, sans intervention.

## Alternatives écartées
- Traiter uniquement hier : échec quotidien garanti.
- Source temps réel `eco2mix-regional-tr` (retard H-2) : nouveau pipeline et nouvelle
  table, réservé au niveau 3.

## Conséquences
- Idempotence indispensable : `write_disposition="merge"` sur (région, `date_heure`)
  évite tout doublon quand les mêmes jours sont relus.
- Chaque run relit jusqu'à 60 jours, coût acceptable (quelques secondes pour eCO2mix,
  environ 24 s pour la météo).
- « 0 ligne eCO2mix lue » est un état normal, à ne pas confondre avec une panne.
  Le SLO de fraîcheur (90 jours) le surveille.