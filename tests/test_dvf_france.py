"""Tests for Property Sales France (DVF)."""

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLIENT_PATH = ROOT / "custom_components" / "dvf_france" / "client.py"

spec = importlib.util.spec_from_file_location("dvf_client", CLIENT_PATH)
assert spec and spec.loader
client = importlib.util.module_from_spec(spec)
# Load const first via relative package trick or direct exec
const_ns: dict = {}
exec((ROOT / "custom_components" / "dvf_france" / "const.py").read_text(), const_ns)
assert const_ns["DOMAIN"] == "dvf_france"
assert const_ns["VERSION"] == "1.0.0"


def _load_summarize():
    url = const_ns["DVF_API_URL"]
    src = CLIENT_PATH.read_text().replace("from .const import DVF_API_URL", f'DVF_API_URL = "{url}"')
    ns: dict = {}
    exec(src, ns)
    return ns["summarize_transactions"]


def test_summarize_transactions() -> None:
    summarize = _load_summarize()
    res = summarize(
        [
            {"valeur_fonciere": 300000, "surface_reelle_bati": 100, "date_mutation": "2025-10-01"},
            {"valeur_fonciere": 200000, "surface_reelle_bati": 50, "date_mutation": "2026-01-15"},
            {"valeur_fonciere": 0, "surface_reelle_bati": 40, "date_mutation": "2025-01-01"},
        ]
    )
    assert res["transactions_count"] == 2
    assert res["median_price_m2"] == 3500
    assert res["avg_surface"] == 75.0
    assert res["latest_sale_price"] == 200000


def test_translations_and_manifest() -> None:
    manifest = json.loads((ROOT / "custom_components" / "dvf_france" / "manifest.json").read_text())
    assert manifest["version"] == const_ns["VERSION"]
    tr_dir = ROOT / "custom_components" / "dvf_france" / "translations"
    assert len(list(tr_dir.glob("*.json"))) == 22
