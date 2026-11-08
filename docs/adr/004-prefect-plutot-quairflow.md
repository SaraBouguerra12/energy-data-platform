# ADR 004 : Prefect plutôt qu'Airflow

## Contexte
L'orchestration doit lancer chaque jour l'ingestion puis `dbt build`, avec relances,
alerte en cas d'échec et backfill par date. La machine de développement a 8 Go de
RAM, dont 3,7 Go alloués à Docker.

## Décision
Prefect 3.9.2 (serveur en Docker, flows en Python). Le serveur consomme environ
207 Mo. Le flow est planifié avec `serve` (cron `0 6 * * *`).

## Alternatives écartées
- Airflow 3 : scheduler, serveur web, processeur de DAG et base Postgres demandent
  en pratique 4 Go ou plus, au-delà de la mémoire disponible.
- Dagster : non testé, aucun besoin supplémentaire identifié.

## Conséquences
- Moins de connecteurs prêts à l'emploi qu'Airflow, sans impact ici.
- `serve` ne tourne que tant que le processus et le PC sont actifs. Pour une vraie
  production, il faudrait un worker Docker ou un serveur toujours allumé.
- Un passage à Airflow reste possible : la logique métier est dans `ingestion/`,
  pas dans Prefect.