"""Construit une mini-base DuckDB (schema raw) pour la CI. Usage : python tests/make_sample_db.py data/ci.duckdb"""
import sys
from datetime import UTC, datetime, timedelta

import dlt

REGIONS = [("11", "Île-de-France"), ("24", "Centre-Val de Loire"), ("76", "Occitanie")]
START = datetime(2024, 1, 1, tzinfo=UTC)
DAYS = 3


def eco2mix_rows():
    for code, name in REGIONS:
        for i in range(DAYS * 48):
            t = START + timedelta(minutes=30 * i)
            yield {
                "code_insee_region": code,
                "libelle_region": name,
                "nature": "Données consolidées",
                "date_heure": t.strftime("%Y-%m-%dT%H:%M:%S+00:00"),
                "consommation": str(3000 + i),
                "thermique": "10",
                "nucleaire": "1000",
                "eolien": "ND" if (code == "76" and i == 5) else "200",
                "solaire": "50",
                "hydraulique": "100",
                "pompage": "0",
                "bioenergies": "40",
                "ech_physiques": "-100",
            }


def weather_rows():
    for code, _ in REGIONS:
        for i in range(DAYS * 24):
            t = START + timedelta(hours=i)
            yield {
                "code_insee_region": code,
                "time_utc": t.strftime("%Y-%m-%dT%H:%M"),
                "temperature_2m": 5.0,
                "wind_speed_10m": 10.0,
                "precipitation": 0.0,
                "cloud_cover": 50.0,
            }


if __name__ == "__main__":
    path = sys.argv[1]
    pipeline = dlt.pipeline(
        pipeline_name="ci_sample",
        destination=dlt.destinations.duckdb(path),
        dataset_name="raw",
    )
    pipeline.run(eco2mix_rows(), table_name="eco2mix_regional", write_disposition="replace")
    pipeline.run(weather_rows(), table_name="openmeteo_hourly", write_disposition="replace")
    print("mini-base créée :", path)
