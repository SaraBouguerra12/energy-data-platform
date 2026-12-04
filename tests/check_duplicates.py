"""Compte les clés dupliquées dans les tables raw. Usage : python tests/check_duplicates.py"""
import sys
from pathlib import Path

import duckdb

DB = Path(__file__).resolve().parents[1] / "data" / "dev.duckdb"
CHECKS = {
    "raw.eco2mix_regional": "code_insee_region, date_heure",
    "raw.openmeteo_hourly": "code_insee_region, time_utc",
}

con = duckdb.connect(str(DB), read_only=True)
total = 0
for table, key in CHECKS.items():
    n = con.execute(
        f"select count(*) from (select {key} from {table} group by {key} having count(*) > 1)"
    ).fetchone()[0]
    print(f"{table} : {n} clé(s) dupliquée(s)")
    total += n
sys.exit(1 if total else 0)