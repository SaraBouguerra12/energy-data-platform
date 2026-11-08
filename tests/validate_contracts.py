"""Vérifie les contrats de données : champs obligatoires, et conformité à la base d'échantillon."""
import sys
from pathlib import Path

import duckdb
import yaml

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = ["source", "owner", "retention_days", "contains_pii", "table", "primary_key", "columns"]


def load_contracts():
    return [(p, yaml.safe_load(p.read_text(encoding="utf-8"))) for p in sorted((ROOT / "contracts").glob("*.yml"))]


def check_structure(path, contract):
    return [f"{path.name}: champ manquant '{k}'" for k in REQUIRED if k not in contract]


def check_against_db(contract, con):
    schema, table = contract["table"].split(".")
    actual = {r[0] for r in con.execute(
        "select column_name from information_schema.columns where table_schema=? and table_name=?",
        [schema, table]).fetchall()}
    errors = [f"{contract['source']}: colonne '{c}' absente de la base" for c in contract["columns"] if c not in actual]
    for k in contract["primary_key"]:
        if k not in actual:
            errors.append(f"{contract['source']}: clé '{k}' absente de la base")
    return errors


def main(db_path=None):
    errors = []
    contracts = load_contracts()
    if not contracts:
        errors.append("aucun contrat trouvé")
    for path, c in contracts:
        errors += check_structure(path, c)
    if db_path:
        con = duckdb.connect(db_path, read_only=True)
        for _, c in contracts:
            errors += check_against_db(c, con)
    for e in errors:
        print("ERREUR", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else None))