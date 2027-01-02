"""Setup, sensors, config flow and diagnostics, with the service mocked."""

import json

import pytest
from homeassistant.config_entries import SOURCE_USER, ConfigEntryState
from homeassistant.const import CONF_LATITUDE, CONF_LOCATION, CONF_LONGITUDE, CONF_NAME, CONF_RADIUS
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.dvf_france.client import fetch_sales
from custom_components.dvf_france.const import API_URL, DOMAIN, MAX_RADIUS_M
from custom_components.dvf_france.diagnostics import async_get_config_entry_diagnostics

LAT, LON = 45.0, 3.0
AREA = {CONF_LATITUDE: LAT, CONF_LONGITUDE: LON, CONF_RADIUS: 500}


def _sale(price, surface, day, lat=LAT, lon=LON):
    ring = [[[lon, lat], [lon + 0.0001, lat], [lon, lat + 0.0001]]]
    return {
        "type": "Feature",
        "geometry": {"type": "MultiPolygon", "coordinates": [ring]},
        "properties": {"valeurfonc": price, "sbati": surface, "datemut": day},
    }


ANSWER = {
    "json": {
        "next": None,
        "features": [
            _sale("300000.00", "100.00", "2025-06-01"),
            _sale("200000.00", "50.00", "2025-09-01"),
            # No building, then a corner of the square that is out of the circle.
            _sale("90000.00", "0", "2025-10-01"),
            _sale("999999.00", "10.00", "2025-11-01", LAT + 0.0044, LON + 0.0062),
        ],
    }
}


async def _setup(hass, state=ConfigEntryState.LOADED) -> MockConfigEntry:
    entry = MockConfigEntry(domain=DOMAIN, title="Property sales", data=AREA)
    entry.add_to_hass(hass)
    await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    assert entry.state is state
    return entry


async def test_sensors(hass, aioclient_mock) -> None:
    aioclient_mock.get(API_URL, **ANSWER)
    await _setup(hass)
    assert hass.states.get("sensor.property_sales_sales").state == "2"
    assert hass.states.get("sensor.property_sales_median_price_per_m2").state == "3500"
    assert hass.states.get("sensor.property_sales_average_surface").state == "75.0"
    latest = hass.states.get("sensor.property_sales_latest_sale_price")
    assert (latest.state, latest.attributes["date"]) == ("200000", "2025-09-01")
    box = [float(v) for v in aioclient_mock.mock_calls[0][1].query["in_bbox"].split(",")]
    # 0.004496 degrees north is just inside the 500 m circle.
    assert box[3] >= LAT + 0.004496
    assert max(box[2] - box[0], box[3] - box[1]) <= 0.02


async def test_the_next_page_is_asked_to_the_same_service(hass, aioclient_mock) -> None:
    aioclient_mock.get(API_URL, json=ANSWER["json"] | {"next": "https://elsewhere.test/"})
    await _setup(hass)
    assert aioclient_mock.call_count == 1


async def test_flow(hass, aioclient_mock) -> None:
    aioclient_mock.get(API_URL, status=500)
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
    aioclient_mock.get(API_URL, **ANSWER)
    created = await submit(AREA)
    assert created["type"] is FlowResultType.CREATE_ENTRY
    assert (created["title"], created["data"]) == ("Home", AREA)

    again = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    again = await hass.config_entries.flow.async_configure(again["flow_id"], {CONF_NAME: "Again", CONF_LOCATION: AREA})
    assert again["reason"] == "already_configured"


@pytest.mark.parametrize("answer", [{"status": 503}, {"text": "<html>"}, {"json": ["?"]}])
async def test_a_bad_answer_is_retried(hass, aioclient_mock, answer) -> None:
    aioclient_mock.get(API_URL, **answer)
    await _setup(hass, ConfigEntryState.SETUP_RETRY)


async def test_diagnostics_do_not_tell_the_place(hass, aioclient_mock) -> None:
    aioclient_mock.get(API_URL, **ANSWER)
    entry = await _setup(hass)
    found = json.dumps(await async_get_config_entry_diagnostics(hass, entry))
    assert '"last_update_success": true' in found
    for secret in ("latitude", "longitude", str(LAT), "2025-06-01"[:0] or "Property sales"):
        assert secret not in found


async def test_areas_are_told_apart(hass) -> None:
    MockConfigEntry(domain=DOMAIN, title="Property sales").add_to_hass(hass)
    result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    assert result["data_schema"]({})[CONF_NAME] == "Property sales 2"


@pytest.mark.parametrize("lat", [42.33, 50.95, 51.035, 51.09])
async def test_the_largest_area_fits_in_the_square_of_the_service(hass, aioclient_mock, lat) -> None:
    aioclient_mock.get(API_URL, json=ANSWER["json"])
    await fetch_sales(hass, async_get_clientsession(hass), lat, 2.377, MAX_RADIUS_M)
    box = [float(v) for v in aioclient_mock.mock_calls[0][1].query["in_bbox"].split(",")]
    assert max(box[2] - box[0], box[3] - box[1]) <= 0.02
