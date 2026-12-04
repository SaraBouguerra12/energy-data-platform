# Energy Data Platform

Plateforme de données de bout en bout : ingestion automatique de deux API (eCO2mix RTE et Open-Meteo), transformations dbt testées, contrats de données, orchestration Prefect, CI GitHub Actions, observabilité Prometheus et Grafana, tableau de bord Streamlit.

## Les quatre promesses

| Promesse | Comment |
|---|---|
| Automatique | Flow Prefect quotidien à 06:00 (fenêtre glissante J-60), relances, alerte Discord |
| Fiable | Tests dbt, quarantaine, contrats de données validés en CI, PR rouge non fusionnable |
| Reproductible | Chemins absolus, état dlt local au dépôt, test sur clone vierge (`dbt build` : 29 verts) |
| Observable | Fraîcheur, durées, lignes et rejets dans Grafana, objectifs écrits dans `docs/slo.md` |

## Architecture

```
eCO2mix (API ODRE) --\                                      /--> Streamlit
                      >-- dlt --> DuckDB (raw) --> dbt (staging, intermediate, marts)
Open-Meteo (API) ----/                 ^
                                       |
                    Prefect (flow quotidien, relances, alerte Discord)
                                       |
                    Pushgateway --> Prometheus --> Grafana
```

Niveau 1 (entrepôt ELT, architecture médaillon). Lignage : `docs/img/lineage.png`.

## Chiffres clés

- Plus de 4,3 millions de lignes brutes : 2 874 480 (eCO2mix) et plus de 1,4 million (météo).
- 8 modèles dbt, 18 tests de données, 2 tests unitaires : `dbt build` donne 29 éléments verts.
- 120 lignes en quarantaine (colonne `eolien` invalide à la source).
- 8 ADR, un runbook, un postmortem de game day.

## Démarrage

Prérequis : Docker Desktop, Python 3.11, Git.

```bash
git clone https://github.com/SaraBouguerra12/energy-data-platform.git
cd energy-data-platform
cp .env.example .env          # puis renseigner les valeurs (Grafana, webhook Discord)
python -m venv .venv
source .venv/bin/activate     # Windows : .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
docker compose up -d          # Prefect, Pushgateway, Prometheus, Grafana
```

`docker compose up` démarre l'infrastructure. Les données ne sont pas versionnées : chargez l'historique une fois (environ 15 minutes) :

```bash
python ingestion/eco2mix_pipeline.py --backfill-from 2012-12 --backfill-to 2026-10
python ingestion/openmeteo_pipeline.py --backfill-from 2013-01 --backfill-to 2026-08
cd dbt
python -m dbt.cli.main build --profiles-dir .
cd ..
```

Les commandes `dbt build` s'écrivent aussi `dbt build` si l'exécutable `dbt` n'est pas bloqué sur votre machine.

### Pipeline quotidien

```bash
python orchestration/daily_flow.py                    # fenêtre J-60 -> J-1
python orchestration/daily_flow.py --date 2024-05-10  # un jour précis (backfill)
python orchestration/daily_flow.py --serve            # planifié chaque jour à 06:00
```

### Tableau de bord

```bash
python -m pip install -r dashboard/requirements.txt
python -m streamlit run dashboard/app.py
```

Lancez-le quand aucun flow n'écrit dans la base : DuckDB n'accepte qu'un seul écrivain.

| Interface | Adresse |
|---|---|
| Prefect | http://localhost:4200 |
| Grafana | http://localhost:3000 |
| Prometheus | http://localhost:9090 |
| Tableau de bord | http://localhost:8501 |

## Tests et qualité

```bash
ruff check ingestion tests orchestration dashboard
pytest tests -q
python tests/check_duplicates.py
python tests/make_sample_db.py data/ci.duckdb
python tests/validate_contracts.py data/ci.duckdb
cd dbt && python -m dbt.cli.main build --profiles-dir . --target ci
```

La CI GitHub Actions rejoue le lint, pytest, la validation des contrats, `dbt build` sur un échantillon et gitleaks. Le ruleset de `main` exige ces vérifications : une pull request rouge ne peut pas être fusionnée.

## Documentation

| Page | Contenu |
|---|---|
| `docs/sources.md` | Sources et particularités (fuseaux, heure d'automne) |
| `docs/governance.md` | Propriétaires, données personnelles, conservation, lignage |
| `docs/slo.md` | Objectifs de fraîcheur |
| `docs/runbook.md` | Que faire quand une alerte sonne |
| `docs/adr/` | 8 décisions d'architecture |
| `docs/postmortems/` | Postmortem du game day |

## Limites connues

- eCO2mix consolidé a environ 2 mois de retard (ADR 005).
- `--serve` dépend d'un processus local et d'un PC allumé.
- Un incident survenu juste après le run de 06:00 peut rester non détecté jusqu'à 24 heures (voir le postmortem).
- Niveau 2 (Iceberg, MinIO), livraison continue (GHCR) et déploiement AWS non réalisés : l'image MinIO est inaccessible depuis ma machine (ADR 007).