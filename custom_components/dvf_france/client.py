"""DVF open-data client and summary calculator."""

from __future__ import annotations

from statistics import median
from typing import Any

from .const import DVF_API_URL


def summarize_transactions(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute median €/m², transaction count, average surface, and latest sale price."""
    valid = [
        r
        for r in records
        if (r.get("valeur_fonciere") or 0) > 0 and (r.get("surface_reelle_bati") or 0) > 0
    ]
    if not valid:
        return {
            "transactions_count": 0,
            "median_price_m2": None,
            "avg_surface": None,
            "latest_sale_price": None,
            "latest_date": None,
        }
    prices_m2 = [float(r["valeur_fonciere"]) / float(r["surface_reelle_bati"]) for r in valid]
    surfaces = [float(r["surface_reelle_bati"]) for r in valid]
    ordered = sorted(valid, key=lambda r: str(r.get("date_mutation", "")), reverse=True)
    return {
        "transactions_count": len(valid),
        "median_price_m2": round(median(prices_m2)),
        "avg_surface": round(sum(surfaces) / len(surfaces), 1),
        "latest_sale_price": round(float(ordered[0]["valeur_fonciere"])),
        "latest_date": ordered[0].get("date_mutation"),
    }


async def fetch_dvf_summary(session: Any, commune_code: str, radius_m: int = 500) -> dict[str, Any]:
    """Fetch DVF transactions for a French commune INSEE code."""
    import aiohttp

    params = {"code_commune": commune_code, "dist": radius_m}
    async with session.get(DVF_API_URL, params=params, timeout=aiohttp.ClientTimeout(total=15)) as resp:
        resp.raise_for_status()
        payload = await resp.json()
    return summarize_transactions(payload.get("resultats", []))
