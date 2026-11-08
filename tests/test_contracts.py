import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from validate_contracts import REQUIRED, load_contracts


def test_every_contract_has_owner_and_retention():
    contracts = load_contracts()
    assert len(contracts) >= 2
    for _, c in contracts:
        for key in REQUIRED:
            assert key in c
        assert c["owner"]
        assert c["contains_pii"] in (True, False)