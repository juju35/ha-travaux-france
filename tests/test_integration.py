"""Setup, sensors, config flow and diagnostics, with the service mocked."""

import json

import pytest
from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.const import CONF_LATITUDE, CONF_LOCATION, CONF_LONGITUDE, CONF_NAME, CONF_RADIUS
from homeassistant.data_entry_flow import FlowResultType
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.travaux_france.client import summarize
from custom_components.travaux_france.const import DOMAIN, EVENTS_URL, MAX_RADIUS_M
from custom_components.travaux_france.diagnostics import async_get_config_entry_diagnostics

LAT, LON = 45.0, 3.0
AREA = {CONF_LATITUDE: LAT, CONF_LONGITUDE: LON, CONF_RADIUS: 20_000}


def _situation(kind, lat, start="2020-01-01T00:00:00+01:00", end="", extra=""):
    return f"""<situation><situationRecord xsi:type="ns2:{kind}">
      <validity><validityStatus>definedByValidityTimeSpec</validityStatus><validityTimeSpecification>
        <overallStartTime>{start}</overallStartTime>{end and f"<overallEndTime>{end}</overallEndTime>"}
      </validityTimeSpecification></validity>
      <generalPublicComment><comment><values><value lang="fr">Near the town</value></values></comment>
        <commentType>locationDescriptor</commentType></generalPublicComment>
      <generalPublicComment><comment><values><value lang="fr">Bridge repair</value></values></comment>
        <commentType>description</commentType></generalPublicComment>
      <groupOfLocations><locationForDisplay><latitude>{lat}</latitude><longitude>3.0</longitude></locationForDisplay>
        <roadNumber>N0020</roadNumber></groupOfLocations>{extra}
    </situationRecord></situation>"""


def _kind(value):
    return f"<roadOrCarriagewayOrLaneManagementType>{value}</roadOrCarriagewayOrLaneManagementType>"


LANES = "RoadOrCarriagewayOrLaneManagement"
EVENTS = [
    _situation("MaintenanceWorks", 45.05),
    _situation(LANES, 45.1, extra=_kind("roadClosed")),
    # A weight limit, works that are over, works to come, and works far away.
    _situation(LANES, 45.0, extra=_kind("weightRestrictionInOperation")),
    _situation("ConstructionWorks", 45.0, end="2021-01-01T00:00:00+01:00"),
    _situation("ConstructionWorks", 45.0, start="2999-01-01T00:00:00+01:00"),
    _situation("ConstructionWorks", 47.0),
]
ANSWER = {
    "text": '<soap:Envelope xmlns:soap="http://www.w3.org/2003/05/soap-envelope"><soap:Body>'
    '<d2LogicalModel xmlns="http://datex2.eu/schema/2/2_0" xmlns:ns2="http://datex2.eu/schema/2/2_0" '
    'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><payloadPublication>'
    + "".join(EVENTS)
    + "</payloadPublication></d2LogicalModel></soap:Body></soap:Envelope>"
}


async def _setup(hass, state=ConfigEntryState.LOADED) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, title="Roadworks", data=AREA)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is state
    return entry


async def test_sensors(hass, aioclient_mock) -> None:
    aioclient_mock.get(EVENTS_URL, **ANSWER)
    await _setup(hass)
    assert hass.states.get("sensor.roadworks_active_roadworks").state == "1"
    assert hass.states.get("sensor.roadworks_closed_roads").state == "1"
    assert hass.states.get("sensor.roadworks_nearest_event_distance").state == "5.6"
    assert hass.states.get("sensor.roadworks_nearest_event").state == "N20 · Bridge repair"


async def test_nothing_around(hass, aioclient_mock) -> None:
    aioclient_mock.get(EVENTS_URL, text="<d2LogicalModel/>")
    await _setup(hass)
    assert hass.states.get("sensor.roadworks_active_roadworks").state == "0"
    assert hass.states.get("sensor.roadworks_nearest_event").state == "unknown"


async def test_entities_are_not_expanded(hass, aioclient_mock) -> None:
    aioclient_mock.get(EVENTS_URL, text='<!DOCTYPE a [<!ENTITY b "c">]><a>&b;</a>')
    await _setup(hass, ConfigEntryState.SETUP_RETRY)


async def test_flow(hass, aioclient_mock) -> None:
    aioclient_mock.get(EVENTS_URL, status=500)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["type"] is FlowResultType.FORM
    default = result["data_schema"]({})[CONF_LOCATION]
    assert (default[CONF_LATITUDE], default[CONF_LONGITUDE]) == (hass.config.latitude, hass.config.longitude)

    async def submit(area):
        return await hass.config_entries.flow.async_configure(
            result["flow_id"], {CONF_NAME: "Home", CONF_LOCATION: area}
        )

    assert (await submit(AREA))["errors"] == {"base": "cannot_connect"}
    assert (await submit(AREA | {CONF_RADIUS: MAX_RADIUS_M + 1}))["errors"] == {"base": "radius_too_large"}
    aioclient_mock.clear_requests()
    aioclient_mock.get(EVENTS_URL, **ANSWER)
    created = await submit(AREA)
    assert created["type"] is FlowResultType.CREATE_ENTRY
    assert (created["title"], created["data"]) == ("Home", AREA)

    again = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    again = await hass.config_entries.flow.async_configure(again["flow_id"], {CONF_NAME: "Again", CONF_LOCATION: AREA})
    assert again["reason"] == "already_configured"


@pytest.mark.parametrize("answer", [{"status": 503}, {"text": "<html>"}, {"json": ["?"]}])
async def test_a_bad_answer_is_retried(hass, aioclient_mock, answer) -> None:
    aioclient_mock.get(EVENTS_URL, **answer)
    await _setup(hass, ConfigEntryState.SETUP_RETRY)


async def test_diagnostics_do_not_tell_the_place(hass, aioclient_mock) -> None:
    aioclient_mock.get(EVENTS_URL, **ANSWER)
    entry = await _setup(hass)
    found = json.dumps(await async_get_config_entry_diagnostics(hass, entry))
    assert '"last_update_success": true' in found
    for secret in ("latitude", "longitude", str(LAT), "Bridge"):
        assert secret not in found


async def test_areas_are_told_apart(hass) -> None:
    MockConfigEntry(domain=DOMAIN, title="Roadworks").add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["data_schema"]({})[CONF_NAME] == "Roadworks 2"


async def test_the_file_is_read_once_for_all_the_areas(hass, aioclient_mock) -> None:
    aioclient_mock.get(EVENTS_URL, **ANSWER)
    await _setup(hass)
    other = MockConfigEntry(domain=DOMAIN, title="Elsewhere", data=AREA | {CONF_LATITUDE: 47.0})
    other.add_to_hass(hass)
    await hass.config_entries.async_setup(other.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get("sensor.elsewhere_active_roadworks").state == "1"
    assert aioclient_mock.call_count == 1


async def test_only_local_records_of_one_situation_count(hass, aioclient_mock) -> None:
    far = _situation(LANES, 47.0, extra=_kind("roadClosed")).replace("Bridge repair", "Far closure")
    combined = (far + EVENTS[0] + EVENTS[0]).replace("</situation><situation>", "")
    aioclient_mock.get(EVENTS_URL, text=ANSWER["text"].replace("".join(EVENTS), combined))
    await _setup(hass)
    assert hass.states.get("sensor.roadworks_closed_roads").state == "0"
    assert hass.states.get("sensor.roadworks_active_roadworks").state == "1"
    assert hass.states.get("sensor.roadworks_nearest_event").state == "N20 · Bridge repair"


def test_a_record_without_a_title_or_a_place_is_told_by_the_others() -> None:
    def record(**more):
        return {"works": True, "closed": False, "title": "", "places": [(LAT, LON)]} | more

    near = record(title="N20 · Bridge repair", places=[(LAT + 0.01, LON)])
    found = summarize([{"records": [record(), near]}], LAT, LON, 20000)
    assert (found["nearest_km"], found["nearest_event"]) == (0.0, "N20 · Bridge repair")
