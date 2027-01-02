"""Client of the road events of Bison Futé (DATEX II), on the national roads that are not under concession."""

from __future__ import annotations

import asyncio
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from io import BytesIO
from math import asin, cos, radians, sin, sqrt
from typing import Any
from xml.etree import ElementTree

import aiohttp
from homeassistant.core import HomeAssistant
from homeassistant.util.hass_dict import HassKey

from .const import CLOSED, DOMAIN, EVENTS_URL, KEPT, MAX_BYTES, TIMEOUT, WORKS

XSI_TYPE = "{http://www.w3.org/2001/XMLSchema-instance}type"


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


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in metres."""
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * 6371000.0 * asin(sqrt(a))


def _named(element: ElementTree.Element, name: str) -> Iterator[ElementTree.Element]:
    """The elements of a name, whatever their namespace."""
    return (e for e in element.iter() if e.tag.rpartition("}")[2] == name)


def _text(element: ElementTree.Element, name: str) -> str:
    return next((e.text.strip() for e in _named(element, name) if e.text and e.text.strip()), "")


def _time(element: ElementTree.Element, name: str) -> datetime | None:
    try:
        value = datetime.fromisoformat(_text(element, name))
    except ValueError:
        return None
    return value if value.tzinfo else value.replace(tzinfo=UTC)


def _places(element: ElementTree.Element) -> Iterator[tuple[float, float]]:
    """Every point of an event, for the display or the location itself."""
    for parent in element.iter():
        found = {child.tag.rpartition("}")[2]: child.text for child in parent}
        try:
            yield float(found["latitude"]), float(found["longitude"])
        except (KeyError, TypeError, ValueError):
            continue


def _title(record: ElementTree.Element) -> str:
    """The road and what is said of the event: « N20 · … »."""
    road = _text(record, "roadNumber")
    road = road[:1] + road[1:].lstrip("0") if road[:1].isalpha() else road
    said = [(_text(c, "commentType"), _text(c, "value")) for c in _named(record, "generalPublicComment")]
    comment = next((value for kind, value in said if kind == "description" and value), "")
    comment = comment or next((value for _, value in said if value), "")
    return " · ".join(part for part in (road, comment) if part)[:255]


def parse_events(data: bytes, now: datetime) -> list[dict[str, Any]]:
    """The roadworks and the closed roads under way."""
    # The publication has no document type: one would only bring entities to expand.
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise ApiError("Unexpected answer")
    events = []
    try:
        for _, situation in ElementTree.iterparse(BytesIO(data)):
            if situation.tag.rpartition("}")[2] != "situation":
                continue
            records: list[dict[str, Any]] = []
            for record in _named(situation, "situationRecord"):
                start, end = _time(record, "overallStartTime"), _time(record, "overallEndTime")
                if (start and start > now) or (end and end < now) or _text(record, "validityStatus") == "suspended":
                    continue
                is_works = record.get(XSI_TYPE, "").rpartition(":")[2] in WORKS or any(
                    cause.text == "roadMaintenance" for cause in _named(record, "causeType")
                )
                is_closed = any(kind.text in CLOSED for kind in _named(record, "roadOrCarriagewayOrLaneManagementType"))
                if is_works or is_closed:
                    places = list(_places(record))
                    records.append({"works": is_works, "closed": is_closed, "title": _title(record), "places": places})
            # A record without a place of its own is where the others of its situation are.
            everywhere = [place for record in records for place in record["places"]]
            for record in records:
                record["places"] = record["places"] or everywhere
            if everywhere:
                events.append({"records": records})
            situation.clear()
    except ElementTree.ParseError as err:
        raise ApiError("The answer is not XML") from err
    return events


def summarize(events: list[dict[str, Any]], lat: float, lon: float, radius: float) -> dict[str, Any]:
    """What is within the radius, and the nearest of it."""
    near = []
    for event in events:
        local = []
        for record in event["records"]:
            distance = min(distance_m(lat, lon, *place) for place in record["places"])
            if distance <= radius:
                local.append((distance, record))
        if local:
            local.sort(key=lambda item: item[0])
            near.append(
                (
                    local[0][0],
                    {
                        "works": any(r["works"] for _, r in local),
                        "closed": any(r["closed"] for _, r in local),
                        "title": next((r["title"] for _, r in local if r["title"]), ""),
                    },
                )
            )
    near.sort(key=lambda item: item[0])
    return {
        "roadworks_count": sum(event["works"] for _, event in near),
        "closures_count": sum(event["closed"] for _, event in near),
        "nearest_km": round(near[0][0] / 1000, 1) if near else None,
        "nearest_event": near[0][1]["title"] or None if near else None,
    }


@dataclass
class _Country:
    """The events of the whole country, read once for all the areas."""

    lock: asyncio.Lock = field(default_factory=asyncio.Lock)
    read_at: float | None = None
    events: list[dict[str, Any]] = field(default_factory=list)


_COUNTRY: HassKey[_Country] = HassKey(DOMAIN)


async def fetch_roadworks(
    hass: HomeAssistant, session: aiohttp.ClientSession, lat: float, lon: float, radius: float
) -> dict[str, Any]:
    """What is around a point; the file is asked again after KEPT, and read outside the event loop."""
    country = hass.data.setdefault(_COUNTRY, _Country())
    async with country.lock:
        if country.read_at is None or hass.loop.time() - country.read_at >= KEPT:
            data = await _read(session, EVENTS_URL)
            country.events = await hass.async_add_executor_job(parse_events, data, datetime.now(UTC))
            country.read_at = hass.loop.time()
    return summarize(country.events, lat, lon, radius)
