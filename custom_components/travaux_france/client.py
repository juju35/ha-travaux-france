"""Roadworks France open-data client and event summarizer."""

from __future__ import annotations

from math import asin, cos, radians, sin, sqrt
from typing import Any

from .const import TRAVAUX_API_URL


def distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometers."""
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * 6371.0 * asin(sqrt(a))


def summarize_roadworks(events: list[dict[str, Any]], lat: float, lon: float, radius_km: float) -> dict[str, Any]:
    """Filter roadwork events within radius and summarize closures & nearest event."""
    nearby: list[tuple[float, dict[str, Any]]] = []
    for ev in events:
        ev_lat = ev.get("latitude")
        ev_lon = ev.get("longitude")
        if ev_lat is None or ev_lon is None:
            continue
        dist = distance_km(lat, lon, float(ev_lat), float(ev_lon))
        if dist <= radius_km:
            nearby.append((dist, ev))
    if not nearby:
        return {"roadworks_count": 0, "closures_count": 0, "nearest_km": None, "latest_event": "none"}
    nearby.sort(key=lambda item: item[0])
    closures = sum(1 for _, ev in nearby if ev.get("closed") or str(ev.get("severity", "")).lower() == "high")
    return {
        "roadworks_count": len(nearby),
        "closures_count": closures,
        "nearest_km": round(nearby[0][0], 1),
        "latest_event": str(nearby[0][1].get("title") or nearby[0][1].get("road") or "roadwork"),
    }


async def fetch_roadworks(session: Any, lat: float, lon: float, radius_km: float = 20.0) -> dict[str, Any]:
    """Fetch roadworks events from open-data endpoint."""
    import aiohttp

    async with session.get(TRAVAUX_API_URL, timeout=aiohttp.ClientTimeout(total=15)) as resp:
        resp.raise_for_status()
        payload = await resp.json()
    return summarize_roadworks(payload.get("events", []), lat, lon, radius_km)
