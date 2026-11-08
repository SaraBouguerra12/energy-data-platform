"""Ingestion eCO2mix régional consolidé -> DuckDB (couche raw).

Idempotent : write_disposition="merge" avec clé primaire (région + horodatage UTC).
Relancer la même période deux fois ne crée aucun doublon.

Usages :
  python ingestion/eco2mix_pipeline.py --start 2024-01-01 --end 2024-01-07
  python ingestion/eco2mix_pipeline.py --backfill-from 2013-01 --backfill-to 2026-10
"""
import argparse
import csv
import io
import os
import time
from datetime import date, timedelta
from pathlib import Path

import dlt
import requests

BASE_URL = (
    "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/"
    "eco2mix-regional-cons-def/exports/csv"
)
REQUIRED_COLUMNS = {"code_insee_region", "date_heure"}


ROOT = Path(__file__).resolve().parents[1]
DB_PATH = os.getenv("DUCKDB_PATH") or str(ROOT / "data" / "dev.duckdb")
class EmptyPeriodError(RuntimeError):
    """La source n'a renvoyé aucune ligne pour la période demandée."""


def fetch_rows(start_date: str, end_date: str, retries: int = 3) -> list[dict]:
    """Télécharge [start_date, end_date] (AAAA-MM-JJ, bornes incluses) et renvoie les lignes.

    Le filtre porte sur date_heure (datetime UTC), pas sur la colonne texte "date".
    """
    end_exclusive = (date.fromisoformat(end_date) + timedelta(days=1)).isoformat()
    params = {
        "delimiter": ";",
        "where": f"date_heure >= date'{start_date}' AND date_heure < date'{end_exclusive}'",
    }

    for attempt in range(1, retries + 1):
        try:
            response = requests.get(BASE_URL, params=params, timeout=300)
            if response.status_code >= 500:
                raise requests.HTTPError(f"{response.status_code}")
            break
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as exc:
            if attempt == retries:
                raise
            wait = 5 * attempt
            print(f"  tentative {attempt} échouée ({exc}), nouvelle tentative dans {wait}s")
            time.sleep(wait)

    if not response.ok:
        raise RuntimeError(f"API {response.status_code}: {response.text[:500]}")

    # utf-8-sig supprime le BOM éventuel qui renomme la 1re colonne
    content = response.content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content), delimiter=";")

    missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
    if missing:
        raise RuntimeError(f"Colonnes manquantes {missing}. En-tête reçu : {reader.fieldnames}")

    rows = []
    for row in reader:
        row.pop("column_30", None)  # artefact d'export : colonne vide
        rows.append(row)  # tout reste en texte : le typage se fait en staging (dbt)

    if not rows:
        raise EmptyPeriodError(f"Aucune ligne reçue pour {start_date} -> {end_date}")
    return rows


@dlt.resource(
    name="eco2mix_regional",
    write_disposition="merge",
    primary_key=["code_insee_region", "date_heure"],
)
def eco2mix_regional(rows: list[dict]):
    yield from rows


def make_pipeline() -> dlt.Pipeline:
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    return dlt.pipeline(
        pipeline_name="eco2mix",
        pipelines_dir=str(ROOT / ".dlt_pipelines"),
        destination=dlt.destinations.duckdb(DB_PATH),
        dataset_name="raw",
    )


def run_period(pipeline: dlt.Pipeline, start_date: str, end_date: str) -> int:
    rows = fetch_rows(start_date, end_date)
    pipeline.run(eco2mix_regional(rows))
    return len(rows)


def month_ranges(start_month: str, end_month: str):
    """Génère (premier jour, dernier jour) de chaque mois, de AAAA-MM à AAAA-MM inclus."""
    y, m = map(int, start_month.split("-"))
    end_y, end_m = map(int, end_month.split("-"))
    while (y, m) <= (end_y, end_m):
        first = date(y, m, 1)
        nxt = date(y + (m == 12), m % 12 + 1, 1)
        yield first.isoformat(), (nxt - timedelta(days=1)).isoformat()
        y, m = nxt.year, nxt.month


def backfill(start_month: str, end_month: str) -> None:
    pipeline = make_pipeline()
    total, failed = 0, []
    for start, end in month_ranges(start_month, end_month):
        try:
            n = run_period(pipeline, start, end)
            total += n
            print(f"{start[:7]} : {n} lignes")
        except EmptyPeriodError:
            print(f"{start[:7]} : aucune donnée (ignoré)")
        except Exception as exc:  # noqa: BLE001  (un mois en échec n'arrête pas les autres)
            print(f"{start[:7]} : ÉCHEC ({exc})")
            failed.append(start[:7])
    print(f"\nTerminé : {total} lignes lues. Mois en échec : {failed or 'aucun'}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", help="AAAA-MM-JJ")
    parser.add_argument("--end", help="AAAA-MM-JJ")
    parser.add_argument("--backfill-from", help="AAAA-MM")
    parser.add_argument("--backfill-to", help="AAAA-MM")
    args = parser.parse_args()

    if args.backfill_from and args.backfill_to:
        backfill(args.backfill_from, args.backfill_to)
    elif args.start and args.end:
        print(f"{run_period(make_pipeline(), args.start, args.end)} lignes chargées")
    else:
        parser.error("Donnez --start et --end, ou --backfill-from et --backfill-to")