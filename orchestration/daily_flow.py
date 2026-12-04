"""Flow quotidien : ingestion eCO2mix + météo sur fenêtre glissante, puis dbt build.

Usage :
  python orchestration/daily_flow.py                    # fenêtre J-60 -> J-1
  python orchestration/daily_flow.py --date 2024-05-10  # un jour précis (backfill)
  python orchestration/daily_flow.py --serve            # planifié chaque jour à 06:00
"""
import argparse
import os
import subprocess
import sys
import time
from datetime import date, timedelta
from pathlib import Path

import requests
from prefect import flow, task

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "ingestion"))

from eco2mix_pipeline import EmptyPeriodError
from eco2mix_pipeline import make_pipeline as eco_pipeline
from eco2mix_pipeline import run_period as eco_run
from metrics import push_run_metrics
from openmeteo_pipeline import make_pipeline as meteo_pipeline
from openmeteo_pipeline import run_period as meteo_run

WINDOW_DAYS = 60


def notify_discord(message: str) -> None:
    url = os.getenv("DISCORD_WEBHOOK_URL")
    if not url:
        print("DISCORD_WEBHOOK_URL absent : alerte non envoyée")
        return
    try:
        requests.post(url, json={"content": message}, timeout=10)
    except requests.RequestException as exc:
        print(f"Alerte Discord impossible : {exc}")


def alert_on_failure(flow_, flow_run, state):
    notify_discord(
        f"ECHEC du flow `{flow_.name}` (run `{flow_run.name}`) : {state.message}\n"
        f"Détail : http://localhost:4200/runs/flow-run/{flow_run.id}"
    )


@task(retries=3, retry_delay_seconds=60)
def ingest_eco2mix(start: str, end: str) -> int:
    try:
        return eco_run(eco_pipeline(), start, end)
    except EmptyPeriodError:
        print(f"eCO2mix : aucune donnée publiée sur {start} -> {end}")
        return 0


@task(retries=3, retry_delay_seconds=60)
def ingest_weather(start: str, end: str) -> int:
    return meteo_run(meteo_pipeline(), start, end)


@task(retries=1, retry_delay_seconds=30)
def dbt_build() -> None:
    subprocess.run(
        [sys.executable, "-m", "dbt.cli.main", "build", "--profiles-dir", "."],
        cwd=ROOT / "dbt",
        check=True,
    )

def publish_metrics(success: bool, durations: dict, rows: dict) -> None:
    try:
        push_run_metrics(success, durations, rows)
    except Exception as exc:  # noqa: BLE001  (la télémétrie ne doit jamais casser le pipeline)
        print(f"Métriques non publiées : {exc}")


@flow(name="daily-energy-pipeline", log_prints=True, on_failure=[alert_on_failure])
def daily_pipeline(start: str | None = None, end: str | None = None) -> None:
    end = end or (date.today() - timedelta(days=1)).isoformat()
    start = start or (date.fromisoformat(end) - timedelta(days=WINDOW_DAYS)).isoformat()
    print(f"Fenêtre traitée : {start} -> {end}")
    durations: dict = {}
    rows: dict = {}
    try:
        t = time.perf_counter()
        rows["eco2mix"] = ingest_eco2mix(start, end)
        durations["ingest_eco2mix"] = time.perf_counter() - t

        t = time.perf_counter()
        rows["openmeteo"] = ingest_weather(start, end)
        durations["ingest_weather"] = time.perf_counter() - t

        t = time.perf_counter()
        dbt_build()
        durations["dbt_build"] = time.perf_counter() - t
    except Exception:
        publish_metrics(False, durations, rows)
        raise
    publish_metrics(True, durations, rows)
    print(f"Lignes lues : {rows} ; durées (s) : { {k: round(v) for k, v in durations.items()} }")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="AAAA-MM-JJ : traite ce seul jour (backfill)")
    parser.add_argument("--serve", action="store_true", help="planifie le flow chaque jour à 06:00")
    args = parser.parse_args()
    os.environ.setdefault("PREFECT_API_URL", "http://localhost:4200/api")

    if args.serve:
        daily_pipeline.serve(name="daily-06h", cron="0 6 * * *")
    elif args.date:
        daily_pipeline(args.date, args.date)
    else:
        daily_pipeline()