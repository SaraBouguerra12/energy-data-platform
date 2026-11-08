"""Ingestion Open-Meteo (archive horaire) -> DuckDB (schéma raw).

Une requête par région et par période. Idempotent : merge sur (code_insee_region, time_utc).

Usage :
  python ingestion/openmeteo_pipeline.py --start 2024-01-01 --end 2024-01-07
  python ingestion/openmeteo_pipeline.py --backfill-from 2013-01 --backfill-to 2026-08
"""
import argparse
import csv
import os
import time
from datetime import date, timedelta
from pathlib import Path

import dlt
import requests

API_URL = "https://archive-api.open-meteo.com/v1/archive"
ROOT = Path(__file__).resolve().parents[1]
REGIONS_CSV = ROOT / "data" / "ref" / "regions.csv"
DB_PATH = os.getenv("DUCKDB_PATH") or str(ROOT / "data" / "dev.duckdb")
HOURLY_VARS = ["temperature_2m", "wind_speed_10m", "precipitation", "cloud_cover"]


def load_regions() -> list[dict]:
    with REGIONS_CSV.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fetch_region(region: dict, start: str, end: str, retries: int = 4) -> list[dict]:
    params = {
        "latitude": region["latitude"],
        "longitude": region["longitude"],
        "start_date": start,
        "end_date": end,
        "hourly": ",".join(HOURLY_VARS),
        "timezone": "UTC",  # une seule référence temporelle, comme eCO2mix
    }
    for attempt in range(1, retries + 1):
        response = requests.get(API_URL, params=params, timeout=120)
        if response.status_code == 429 or response.status_code >= 500:
            wait = 30 * attempt
            print(f"  HTTP {response.status_code}, nouvelle tentative dans {wait}s")
            time.sleep(wait)
            continue
        break
    if not response.ok:
        raise RuntimeError(f"API {response.status_code}: {response.text[:300]}")

    hourly = response.json()["hourly"]
    rows = []
    for i, t in enumerate(hourly["time"]):
        row = {
            "code_insee_region": region["code_insee_region"],
            "time_utc": t,  # ex. 2024-01-01T00:00 (UTC grâce à timezone=UTC)
        }
        for var in HOURLY_VARS:
            row[var] = hourly[var][i]  # None si la mesure manque
        rows.append(row)
    return rows


@dlt.resource(
    name="openmeteo_hourly",
    write_disposition="merge",
    primary_key=["code_insee_region", "time_utc"],
)
def openmeteo_hourly(rows: list[dict]):
    yield from rows


def make_pipeline() -> dlt.Pipeline:
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    return dlt.pipeline(
        pipeline_name="openmeteo",
        pipelines_dir=str(ROOT / ".dlt_pipelines"),
        destination=dlt.destinations.duckdb(DB_PATH),
        dataset_name="raw",
    )


def run_period(pipeline: dlt.Pipeline, start: str, end: str) -> int:
    all_rows = []
    for region in load_regions():
        all_rows.extend(fetch_region(region, start, end))
        time.sleep(1)  # politesse envers l'API gratuite
    pipeline.run(openmeteo_hourly(all_rows))
    return len(all_rows)


def year_ranges(start_year: int, end_month: str):
    """(début, fin) par année, la dernière année s'arrêtant à end_month (AAAA-MM)."""
    end_y, end_m = map(int, end_month.split("-"))
    for y in range(start_year, end_y + 1):
        last = date(end_y + (end_m == 12), end_m % 12 + 1, 1) - timedelta(days=1) if y == end_y else date(y, 12, 31)
        yield date(y, 1, 1).isoformat(), last.isoformat()


def backfill(start_month: str, end_month: str) -> None:
    pipeline = make_pipeline()
    start_year = int(start_month.split("-")[0])
    failed, total = [], 0
    for start, end in year_ranges(start_year, end_month):
        try:
            n = run_period(pipeline, start, end)
            total += n
            print(f"{start[:4]} : {n} lignes")
        except Exception as exc: # noqa: BLE001
            print(f"{start[:4]} : ÉCHEC ({exc})")
            failed.append(start[:4])
    print(f"\nTerminé : {total} lignes. Années en échec : {failed or 'aucune'}")
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start")
    parser.add_argument("--end")
    parser.add_argument("--backfill-from", help="AAAA-MM")
    parser.add_argument("--backfill-to", help="AAAA-MM")
    args = parser.parse_args()

    if args.backfill_from and args.backfill_to:
        backfill(args.backfill_from, args.backfill_to)
    elif args.start and args.end:
        print(f"{run_period(make_pipeline(), args.start, args.end)} lignes chargées")
    else:
        parser.error("Donnez --start et --end, ou --backfill-from et --backfill-to")