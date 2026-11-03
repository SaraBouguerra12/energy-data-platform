"""Ingestion eCO2mix régional consolidé -> DuckDB (couche raw).

Idempotent : write_disposition="merge" avec clé primaire (région + horodatage UTC).
Relancer la même période deux fois ne crée aucun doublon.
"""
import argparse
import csv
import io
import os
from datetime import date, timedelta

import dlt
import requests

BASE_URL = (
    "https://odre.opendatasoft.com/api/explore/v2.1/catalog/datasets/"
    "eco2mix-regional-cons-def/exports/csv"
)
REQUIRED_COLUMNS = {"code_insee_region", "date_heure"}


@dlt.resource(
    name="eco2mix_regional",
    write_disposition="merge",
    primary_key=["code_insee_region", "date_heure"],
)
def eco2mix_regional(start_date: str, end_date: str):
    """Télécharge l'export CSV de la période [start_date, end_date] (AAAA-MM-JJ, bornes incluses).

    Le filtre porte sur date_heure (datetime UTC), pas sur la colonne texte "date".
    """
    end_exclusive = (date.fromisoformat(end_date) + timedelta(days=1)).isoformat()
    params = {
        "delimiter": ";",
        "where": f"date_heure >= date'{start_date}' AND date_heure < date'{end_exclusive}'",
    }
    response = requests.get(BASE_URL, params=params, timeout=300)
    if not response.ok:
        raise RuntimeError(f"API {response.status_code}: {response.text[:500]}")

    # utf-8-sig supprime le BOM éventuel qui renomme la 1re colonne
    content = response.content.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content), delimiter=";")

    # Contrôle du contrat minimal : les colonnes clés doivent exister
    missing = REQUIRED_COLUMNS - set(reader.fieldnames or [])
    if missing:
        raise RuntimeError(
            f"Colonnes manquantes {missing}. En-tête reçu : {reader.fieldnames}"
        )

    nb_rows = 0
    for row in reader:
        row.pop("column_30", None)  # artefact d'export : colonne vide
        nb_rows += 1
        yield row  # tout reste en texte : le typage se fait en staging (dbt)

    if nb_rows == 0:
        raise RuntimeError(f"Aucune ligne reçue pour la période {start_date} -> {end_date}")


def run(start_date: str, end_date: str) -> None:
    pipeline = dlt.pipeline(
        pipeline_name="eco2mix",
        destination=dlt.destinations.duckdb(os.getenv("DUCKDB_PATH", "data/dev.duckdb")),
        dataset_name="raw",
    )
    info = pipeline.run(eco2mix_regional(start_date, end_date))
    print(info)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", required=True, help="AAAA-MM-JJ")
    parser.add_argument("--end", required=True, help="AAAA-MM-JJ")
    args = parser.parse_args()
    run(args.start, args.end)