# Energy Data Platform

Plateforme de données de bout en bout : ingestion automatique (eCO2mix RTE + météo Open-Meteo), transformations dbt testées, contrats de données, orchestration Prefect, CI/CD GitHub Actions et observabilité Prometheus/Grafana.

## Les quatre promesses

| Promesse | Comment |
|---|---|
| Automatique | Flow Prefect quotidien (fenêtre glissante J-60), relances, alerte Discord |
| Fiable | Tests dbt, quarantaine, contrats de données validés en CI, PR bloquée si rouge |
| Reproductible | `git clone`, `docker compose up -d`, voir « Démarrage » |
| Observable | Fraîcheur, durées, lignes et rejets dans Grafana, SLO dans `docs/slo.md` |

## Architecture

```
eCO2mix (API ODRE) --\                                  /--> Grafana <-- Prometheus <-- Pushgateway
                      >-- dlt --> DuckDB (raw) --> dbt (stg, int, marts) --> tableau de bord
Open-Meteo (API) ----/                 ^
                                       |
                       Prefect (flow quotidien, relances, alerte Discord)
```

Niveau 1 (entrepôt ELT). Lignage : `docs/img/lineage.png`. Décisions : `docs/adr/`.

## Démarrage

Prérequis : Docker Desktop, Python 3.11, Git.

```bash
git clone https://github.com/SaraBouguerra12/energy-data-platform.git
cd energy-data-platform
cp .env.example .env          # puis renseigner les valeurs
python -m venv .venv && source .venv/bin/activate   # Windows : .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
docker compose up -d          # Prefect, Pushgateway, Prometheus, Grafana
```

Charger l'historique (une seule fois, environ 15 minutes) :

```bash
python ingestion/eco2mix_pipeline.py --backfill-from 2012-12 --backfill-to 2026-10
python ingestion/openmeteo_pipeline.py --backfill-from 2013-01 --backfill-to 2026-08
cd dbt && dbt build --profiles-dir . && cd ..
mkdir -p data
```

Lancer le pipeline quotidien : `python orchestration/daily_flow.py` (ou `--serve` pour la planification à 06:00).

| Interface | Adresse |
|---|---|
| Prefect | http://localhost:4200 |
| Grafana | http://localhost:3000 |
| Prometheus | http://localhost:9090 |

## Tests

```bash
ruff check ingestion tests orchestration
pytest tests -q
python tests/make_sample_db.py data/ci.duckdb
python tests/validate_contracts.py data/ci.duckdb
cd dbt && dbt build --profiles-dir . --target ci
```

## Documentation

`docs/sources.md`, `docs/governance.md`, `docs/slo.md`, `docs/runbook.md`, `docs/adr/`.

## Limites connues

- eCO2mix consolidé a environ 2 mois de retard (voir ADR 005).
- La planification `--serve` dépend d'un processus local.
- MinIO et le niveau 2 (Iceberg) sont reportés (ADR 007).