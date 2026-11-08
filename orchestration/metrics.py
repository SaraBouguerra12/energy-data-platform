"""Publie les métriques du dernier run vers le Pushgateway (Prometheus)."""
import os
import time
from pathlib import Path

import duckdb
from prometheus_client import CollectorRegistry, Gauge, pushadd_to_gateway

ROOT = Path(__file__).resolve().parents[1]
GATEWAY = os.getenv("PUSHGATEWAY_URL", "localhost:9091")


def collect_data_metrics() -> dict:
    """Lit les marts et le staging en lecture seule (après la fin de dbt)."""
    db = (ROOT / os.getenv("DUCKDB_PATH", "data/dev.duckdb")).resolve()
    con = duckdb.connect(str(db), read_only=True)
    try:
        def one(sql):
            return float(con.execute(sql).fetchone()[0])

        return {
            "eco_max": one("select epoch(max(measured_at_utc)) from main.stg_eco2mix_valid"),
            "meteo_max": one("select epoch(max(observed_at_utc)) from main.stg_openmeteo_hourly"),
            "quarantine": one("select count(*) from main.stg_eco2mix_quarantine"),
            "fact_rows": one("select count(*) from main.fct_energy_hourly"),
        }
    finally:
        con.close()


def push_run_metrics(success: bool, durations: dict, rows: dict) -> None:
    reg = CollectorRegistry()
    now = time.time()
    Gauge("energy_pipeline_last_run_timestamp_seconds", "Dernier run (epoch)", registry=reg).set(now)
    Gauge("energy_pipeline_last_run_success", "1 si le dernier run a réussi", registry=reg).set(
        1 if success else 0
    )
    g_dur = Gauge("energy_pipeline_duration_seconds", "Durée par étape", ["step"], registry=reg)
    for step, seconds in durations.items():
        g_dur.labels(step).set(seconds)
    g_rows = Gauge("energy_rows_loaded", "Lignes lues par source au dernier run", ["source"], registry=reg)
    for source, n in rows.items():
        g_rows.labels(source).set(n)

    if success:
        Gauge("energy_pipeline_last_success_timestamp_seconds", "Dernier run réussi (epoch)", registry=reg).set(now)
        data = collect_data_metrics()
        g_max = Gauge("energy_data_max_timestamp_seconds", "Dernière donnée disponible", ["source"], registry=reg)
        g_max.labels("eco2mix").set(data["eco_max"])
        g_max.labels("openmeteo").set(data["meteo_max"])
        Gauge("energy_quarantine_rows", "Lignes en quarantaine", registry=reg).set(data["quarantine"])
        Gauge("energy_fact_rows", "Lignes de fct_energy_hourly", registry=reg).set(data["fact_rows"])

    # pushadd : une panne n'efface pas la date du dernier succès
    pushadd_to_gateway(GATEWAY, job="daily_pipeline", registry=reg)