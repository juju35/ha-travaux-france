"""Tests for Roadworks France."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLIENT_PATH = ROOT / "custom_components" / "travaux_france" / "client.py"


def _load_summarize():
    const_ns: dict = {}
    exec((ROOT / "custom_components" / "travaux_france" / "const.py").read_text(), const_ns)
    url = const_ns["TRAVAUX_API_URL"]
    src = CLIENT_PATH.read_text().replace("from .const import TRAVAUX_API_URL", f'TRAVAUX_API_URL = "{url}"')
    ns: dict = {}
    exec(src, ns)
    return ns["summarize_roadworks"], const_ns


def test_summarize_roadworks() -> None:
    summarize, const_ns = _load_summarize()
    assert const_ns["DOMAIN"] == "travaux_france"
    res = summarize(
        [
            {"latitude": 48.12, "longitude": -1.68, "closed": True, "title": "N136 Closure"},
            {"latitude": 48.20, "longitude": -1.70, "severity": "low", "road": "D177"},
            {"latitude": 49.50, "longitude": 0.10, "road": "A13"},
        ],
        48.1173,
        -1.6778,
        25.0,
    )
    assert res["roadworks_count"] == 2
    assert res["closures_count"] == 1
    assert res["latest_event"] == "N136 Closure"


def test_translations_and_manifest() -> None:
    manifest = json.loads((ROOT / "custom_components" / "travaux_france" / "manifest.json").read_text())
    assert manifest["domain"] == "travaux_france"
    assert len(list((ROOT / "custom_components" / "travaux_france" / "translations").glob("*.json"))) == 22
