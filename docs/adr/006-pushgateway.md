# ADR 006 : Pushgateway pour les métriques du pipeline

## Contexte
Le flow quotidien dure moins d'une minute puis s'arrête. Prometheus collecte les
métriques par scrutation périodique (toutes les 15 s) et ne verrait pas un
processus déjà terminé.

## Décision
En fin de run, le flow dépose ses métriques (durée par étape, lignes lues, rejets,
fraîcheur des données) dans un Pushgateway. Prometheus lit le Pushgateway, Grafana
lit Prometheus. Les métriques sont envoyées avec `pushadd_to_gateway` : un échec ne
remplace pas la date du dernier succès.

## Alternatives écartées
- Scrape direct du flow : le processus n'existe plus au moment de la collecte.
- Exposer un serveur de métriques permanent : processus supplémentaire à maintenir
  pour un job quotidien.

## Conséquences
- Le Pushgateway garde la dernière valeur indéfiniment. Une valeur périmée ne
  disparaît pas : l'alerte `PipelineNotRunRecently` (plus de 26 h sans succès) la
  détecte.
- Les alertes Prometheus sont visibles dans son interface mais n'envoient rien sur
  Discord. Seul l'échec du flow déclenche une alerte Discord (via Prefect).
- Les métriques ne sont publiées que si le flow tourne sur la machine qui expose le
  port 9091.