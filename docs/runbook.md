# Runbook : que faire quand l'alerte sonne

## Premier réflexe (2 minutes)

1. Ouvrir Prefect : http://localhost:4200/runs, repérer le run en échec, lire le journal de la tâche rouge.
2. Vérifier les services : `docker compose ps` (prefect-server, pushgateway, prometheus, grafana doivent être `Up`).
3. Ouvrir Grafana : http://localhost:3000, dossier Energy.

## Incidents

| Symptôme | Cause probable | Diagnostic | Correction |
|---|---|---|---|
| Discord : « ECHEC du flow », tâche `ingest_eco2mix` rouge | API ODRE lente ou indisponible | Journal de la tâche (code HTTP) | Les relances (3 x 60 s) couvrent les pannes courtes. Sinon relancer : `python orchestration/daily_flow.py` |
| Tâche `ingest_weather` rouge, HTTP 429 | Limite d'appels Open-Meteo | Journal de la tâche | Attendre quelques minutes, relancer. Le `merge` évite les doublons |
| Tâche `dbt_build` rouge | Un test dbt échoue | `cd dbt` puis `dbt build --profiles-dir .` : le nom du test et le fichier compilé sont affichés | Voir « Test dbt en échec » ci-dessous |
| `LastRunFailed` en firing (Prometheus) | Dernier run en échec | http://localhost:9090/alerts | Corriger la cause, relancer un run réussi : l'alerte repasse à inactive |
| `PipelineNotRunRecently` | Aucun run réussi depuis plus de 26 h | Le processus `--serve` tourne-t-il ? Le PC était-il éteint ? | Relancer `python orchestration/daily_flow.py --serve` |
| `WeatherTooOld` | Archive Open-Meteo en retard ou ingestion cassée | Âge météo dans Grafana | Vérifier la tâche `ingest_weather` |
| `Eco2mixTooOld` (plus de 90 jours) | Source ODRE ne publie plus | `curl` sur l'API, comparer la date max | Documenter l'incident, prévenir le propriétaire (voir governance.md) |
| « 0 ligne eCO2mix lue » | Normal : la source a environ 2 mois de retard | Rien à faire | Voir ADR 005 |
| Lignes en quarantaine qui augmentent | Valeurs invalides à la source | `select * from main.stg_eco2mix_quarantine` | Analyser la raison de rejet, mettre à jour le contrat si c'est un nouveau cas |
| Pas de métriques dans Grafana | Pushgateway arrêté ou flow lancé hors de cette machine | `docker compose ps`, http://localhost:9091 | `docker compose up -d`, relancer un run |
| `docker compose up` échoue | Image non téléchargeable ou port occupé | Message d'erreur Docker | Libérer le port ou fixer la version de l'image |
| Test `assert_*_key_unique` en échec (doublon dans raw) | Chargement sans merge ou injection | `python tests/check_duplicates.py` | Relancer l'ingestion de la période concernée : le merge supprime les doublons de même clé |

## Test dbt en échec

1. Identifier le test : `dbt build --profiles-dir .` dans `dbt/`.
2. Voir les lignes fautives : ouvrir le fichier SQL compilé indiqué dans `target/compiled/`.
3. Si la donnée source est fausse : la mettre en quarantaine, ne pas assouplir le test.
4. Si le test est trop strict : modifier le test dans une PR relue, avec une ADR si c'est une décision durable.

## Retour arrière

- Code : `git revert <commit>` puis PR (jamais de push direct sur `main`).
- Données : le `merge` est idempotent. Relancer le flow sur la fenêtre concernée reconstruit les lignes.
- Modèle incrémental à reconstruire entièrement : `dbt run --select fct_energy_hourly --full-refresh`.

## Après l'incident

Écrire un court postmortem dans `docs/postmortems/` : chronologie, cause, détection, correction, ce qui change.