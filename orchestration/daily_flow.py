"""Flow quotidien : ingestion eCO2mix + météo, puis dbt build.

Usage :
  python orchestration/daily_flow.py                       # veille (J-1)
  python orchestration/daily_flow.py --date 2024-05-10     # un jour précis (backfill)
"""
import argparse
import os
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

from prefect import flow, task

ROOT = Path(__file__).resolve().parents[1]


def run_cmd(cmd: list[str], cwd: Path = ROOT) -> None:
    subprocess.run(cmd, cwd=cwd, check=True)


@task(retries=3, retry_delay_seconds=60)
def ingest_eco2mix(day: str) -> None:
    run_cmd([sys.executable, "ingestion/eco2mix_pipeline.py", "--start", day, "--end", day])


@task(retries=3, retry_delay_seconds=60)
def ingest_weather(day: str) -> None:
    run_cmd([sys.executable, "ingestion/openmeteo_pipeline.py", "--start", day, "--end", day])


@task(retries=1, retry_delay_seconds=30)
def dbt_build() -> None:
    run_cmd(["dbt", "build", "--profiles-dir", "."], cwd=ROOT / "dbt")


@flow(name="daily-energy-pipeline", log_prints=True)
def daily_pipeline(day: str | None = None) -> None:
    day = day or (date.today() - timedelta(days=1)).isoformat()
    print(f"Traitement du jour {day}")
    ingest_eco2mix(day)
    ingest_weather(day)
    dbt_build()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="AAAA-MM-JJ (défaut : hier)")
    args = parser.parse_args()
    os.environ.setdefault("PREFECT_API_URL", "http://localhost:4200/api")
    daily_pipeline(args.date)