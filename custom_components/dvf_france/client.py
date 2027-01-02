"""Client of the open data of property sales (DVF+, published by the Cerema)."""

from __future__ import annotations

import json
from collections.abc import Iterator
from datetime import date
from math import asin, cos, degrees, radians, sin, sqrt
from statistics import median
from typing import Any

import aiohttp
from homeassistant.core import HomeAssistant

from .const import API_URL, HOMES, MAX_BYTES, MAX_HALF_BOX, MAX_PAGES, TIMEOUT, YEARS


class ApiError(Exception):
    """The service did not answer, or not with what was expected."""


async def _read(session: aiohttp.ClientSession, url: str, params: Any = None) -> bytes:
    """Read an answer, up to MAX_BYTES."""
    try:
        async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=TIMEOUT)) as resp:
            resp.raise_for_status()
            body = bytearray()
            async for chunk in resp.content.iter_chunked(65536):
                body += chunk
                if len(body) > MAX_BYTES:
                    raise ApiError("The answer is too large")
            return bytes(body)
    except (aiohttp.ClientError, TimeoutError) as err:
        raise ApiError(f"{type(err).__name__} from the service") from err


async def _read_json(
    hass: HomeAssistant, session: aiohttp.ClientSession, url: str, params: Any = None
) -> dict[str, Any]:
    """An answer weighs several MB: it is read outside the event loop."""
    try:
        payload = await hass.async_add_executor_job(json.loads, await _read(session, url, params))
    except ValueError as err:
        raise ApiError("The answer is not JSON") from err
    if not isinstance(payload, dict):
        raise ApiError("Unexpected answer")
    return payload


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in metres."""
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * 6371000.0 * asin(sqrt(a))


def _points(coordinates: Any) -> Iterator[tuple[float, float]]:
    """Every longitude and latitude of a GeoJSON geometry, however deep."""
    if isinstance(coordinates, list):
        if len(coordinates) >= 2 and all(isinstance(c, (int, float)) for c in coordinates[:2]):
            yield coordinates[0], coordinates[1]
        else:
            for part in coordinates:
                yield from _points(part)


def _number(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def sales_within(features: list[dict[str, Any]], lat: float, lon: float, radius: float) -> list[dict[str, Any]]:
    """The sales whose land is within the radius: the service only knows rectangles."""
    kept = []
    for feature in features:
        points = list(_points((feature.get("geometry") or {}).get("coordinates")))
        if not points:
            continue
        center_lon = sum(p[0] for p in points) / len(points)
        center_lat = sum(p[1] for p in points) / len(points)
        if distance_m(lat, lon, center_lat, center_lon) <= radius:
            kept.append(feature.get("properties") or {})
    return kept


def summarize(sales: list[dict[str, Any]]) -> dict[str, Any]:
    """One line per sale: its price, and the built surface of all it holds."""
    homes = [s for s in sales if _number(s.get("valeurfonc")) > 0 and _number(s.get("sbati")) > 0]
    if not homes:
        return {"transactions_count": 0}
    surfaces = [_number(s["sbati"]) for s in homes]
    latest = max(homes, key=lambda s: str(s.get("datemut") or ""))
    return {
        "transactions_count": len(homes),
        "median_price_m2": round(median(_number(s["valeurfonc"]) / _number(s["sbati"]) for s in homes)),
        "avg_surface": round(sum(surfaces) / len(surfaces), 1),
        "latest_sale_price": round(_number(latest["valeurfonc"])),
        "latest_sale_date": latest.get("datemut"),
    }


async def fetch_sales(
    hass: HomeAssistant, session: aiohttp.ClientSession, lat: float, lon: float, radius: float
) -> dict[str, Any]:
    """The sales of houses and flats of the last years within a radius."""
    # Enclose the same spherical cap used by distance_m, including its boundary.
    angle = radius / 6371000.0
    dlat = min(MAX_HALF_BOX, degrees(angle) + 0.00001)
    dlon = min(MAX_HALF_BOX, degrees(asin(min(1.0, sin(angle) / cos(radians(lat))))) + 0.00001)
    url: str | None = API_URL
    params: dict[str, Any] | None = {
        "in_bbox": f"{lon - dlon:.5f},{lat - dlat:.5f},{lon + dlon:.5f},{lat + dlat:.5f}",
        "anneemut_min": date.today().year - YEARS,
        "codtypbien": HOMES,
        "page_size": 500,
    }
    features: list[dict[str, Any]] = []
    for _ in range(MAX_PAGES):
        payload = await _read_json(hass, session, url, params)
        found = payload.get("features")
        if not isinstance(found, list):
            raise ApiError("Unexpected answer")
        features += found
        url, params = payload.get("next"), None
        # The next page is asked to the same service only.
        if not isinstance(url, str) or not url.startswith(API_URL):
            break
    return await hass.async_add_executor_job(lambda: summarize(sales_within(features, lat, lon, radius)))
