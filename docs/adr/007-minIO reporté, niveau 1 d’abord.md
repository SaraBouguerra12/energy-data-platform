# ADR 007 : MinIO reporté, niveau 1 (DuckDB) d'abord

## Contexte
Le niveau 2 (lakehouse) prévoit MinIO comme stockage objet compatible S3.
Le téléchargement de l'image a échoué : `minio/minio` sur Docker Hub répond
« pull access denied », et `quay.io/minio/minio` répond 401. Les autres images
(Prefect, Prometheus, Grafana) se téléchargent normalement.

## Décision
Rester au niveau 1 : le brut est chargé par dlt dans DuckDB, transformé par dbt.
MinIO est retiré du `docker-compose.yml` et ses variables sont commentées dans
`.env.example`.

## Alternatives écartées
- Insister sur MinIO : temps perdu sur un point sans valeur pour le niveau 1.
- Alternative S3 compatible (par exemple Garage ou SeaweedFS) : à évaluer au moment
  du passage au niveau 2, non testée à ce jour.

## Conséquences
- Pas de Parquet ni d'Iceberg pour l'instant : les données vivent dans un fichier
  `warehouse` DuckDB local.
- Le passage au niveau 2 ne demande pas de tout réécrire : les modèles dbt restent,
  seules les sources de lecture et la destination dlt changeraient.
- À réévaluer si l'image MinIO redevient accessible.