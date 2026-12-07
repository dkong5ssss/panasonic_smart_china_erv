"""smallErvSec (FV-25ZM2C) regression tests; cloud I/O is mocked.

Run with Python 3.13 and homeassistant==2025.3.4 installed:
    python -m unittest discover -s tests -v
"""

import unittest
from unittest.mock import AsyncMock, MagicMock, patch

from tests.test_account_data import _load_package_module

const = _load_package_module("const", "const.py")
erv = _load_package_module("erv", "erv.py")
config_flow = _load_package_module("config_flow", "config_flow.py")

SUB_TYPE_ID = "smallErvSec"

# ADevGetStatusDCERV response from a real FV-25ZM2C (devSubTypeId smallErvSec),
# running on 低 (airVo 1). The unit has no ADevGetStatusSmallErvSec endpoint.
# Outdoor/supply/return AQ fields are 127/255/65535 sentinels on this model.
SMALL_ERV_SEC_RESULTS = {
    "airVo": 1, "alSta": 0, "clockDisplayFlag": 0, "coldF": 0, "hVer": 255,
    "holHL": 2, "holM": 0, "holMinL": 7, "oaFilClTL": 0, "oaFilEx": 2,
    "oaFilExTL": 1816, "oaHumC": 255, "oaHumM": 255, "oaPMC": 65535,
    "oaPML": 255, "oaPMM": 65535, "oaTeC": 127, "oaTeM": 255, "offline": 0,
    "pmSen": 2, "preM": 0, "preSet": 0, "raFilExTL": 7696, "raHumC": 255,
    "raHumM": 255, "raPMC": 65535, "raPML": 255, "raPMM": 65535, "raTeC": 17,
    "raTeM": 255, "remAirVo": 2, "runM": 0, "runSta": 1, "sVer": 255,
    "saFilClTL": 0, "saFilExTL": 376, "saPMC": 65535, "saPML": 255,
    "saPMM": 65535, "saTeC": 255, "saTeM": 255, "serverTime": 1796660305,
    "tvSen": 0,
}

# ADevGetStatusSmallERV answers too, with a partial bean (no filters/temperature).
SMALL_ERV_RESULTS = {
    "airVo": 1, "alSta": 0, "holHL": 2, "holM": 0, "holMinL": 7, "oaHumC": 43,
    "oaPMC": 6, "oaTeC": 0, "offline": 0, "runM": 0, "runSta": 1, "saFilEx": 1,
}


class FakeAccount:
    usr_id = "user"
    generation = 0

    def request_headers(self, use_xtoken=False):
        return {"xtoken": "SSID=x"} if use_xtoken else {}


def make_coordinator(subtype, dev_sub_type_id):
    coordinator = erv.PanasonicERVCoordinator.__new__(erv.PanasonicERVCoordinator)
    coordinator._hass = MagicMock()
    coordinator._entry = MagicMock()
    coordinator._account = FakeAccount()
    coordinator._device_id = "AABBCCDDEEFF_0800_Aircle-26-02"
    coordinator._token = "device-token"
    coordinator._device_name = "ERV"
    coordinator._dev_sub_type_id = dev_sub_type_id
    coordinator._apply_protocol(subtype)
    coordinator._last_params = coordinator._default_params.copy()
    coordinator._last_status_all_raw = {}
    coordinator._last_status_raw = {}
    coordinator._pre_sleep_run_mode = None
    coordinator._pre_sleep_air_volume = None
    coordinator._persist_detected_subtype = MagicMock()
    return coordinator


def mock_cloud(coordinator, dcerv_results):
    """Every status endpoint answers, as it does for the real unit."""
    requested = []

    async def endpoint(protocol):
        requested.append(protocol["label"])
        url = protocol["get_url"]
        if url.endswith("ADevGetStatusDCERV"):
            return {"results": dict(dcerv_results)}
        if url.endswith("ADevGetStatusSmallERV"):
            return {"results": dict(SMALL_ERV_RESULTS)}
        return {"results": {"runSta": 1, "airVo": 1, "runM": 0}}

    async def request_all():
        return {}

    coordinator._request_status_endpoint = endpoint
    coordinator._request_status_all = request_all
    return requested


class SmallErvSecDetectionTests(unittest.TestCase):
    def test_dev_sub_type_id_maps_to_small_erv_sec(self):
        mixin = config_flow.PanasonicDiscoveryMixin()
        self.assertEqual(
            mixin._get_device_subtype("x", {"devSubTypeId": SUB_TYPE_ID}),
            const.DEVICE_SUBTYPE_SMALL_ERV_SEC,
        )

    def test_small_erv_prefix_unchanged(self):
        mixin = config_flow.PanasonicDiscoveryMixin()
        self.assertEqual(
            mixin._get_device_subtype("x", {"devSubTypeId": "SMALLERV03"}),
            const.DEVICE_SUBTYPE_SMALL_ERV,
        )

    def test_pinned_only_for_its_own_dev_sub_type_id(self):
        for raw, expected in (
            (SUB_TYPE_ID, const.DEVICE_SUBTYPE_SMALL_ERV_SEC),
            ("SMALLERVSEC", const.DEVICE_SUBTYPE_SMALL_ERV_SEC),
            ("SMALLERV03", None),
            ("DCERV-03", None),
            ("ERV-01", None),
            (None, None),
        ):
            with self.subTest(raw=raw):
                coordinator = make_coordinator(const.DEVICE_SUBTYPE_DC_ERV, raw)
                self.assertEqual(coordinator._pinned_subtype(), expected)


class SmallErvSecProbeTests(unittest.IsolatedAsyncioTestCase):
    async def _assert_migrates(self, stored_subtype):
        coordinator = make_coordinator(stored_subtype, SUB_TYPE_ID)
        requested = mock_cloud(coordinator, SMALL_ERV_SEC_RESULTS)
        data = await coordinator._fetch_status()
        # Only the pinned protocol is queried; no score-based probe.
        self.assertEqual(requested, ["SmallERV-Sec (FV-25ZM2C)"])
        self.assertEqual(
            coordinator.device_subtype, const.DEVICE_SUBTYPE_SMALL_ERV_SEC
        )
        coordinator._persist_detected_subtype.assert_called_once_with(
            const.DEVICE_SUBTYPE_SMALL_ERV_SEC
        )
        self.assertTrue(coordinator._url_set.endswith("ADevSetStatusDCERV"))
        self.assertEqual(data["raTeC"], 17)
        self.assertEqual(data["saFilExTL"], 376)

    async def test_entry_probed_as_dcerv_migrates(self):
        await self._assert_migrates(const.DEVICE_SUBTYPE_DC_ERV)

    async def test_entry_configured_as_small_erv_migrates(self):
        # Older releases matched "SMALLERVSEC" by the SMALLERV prefix.
        await self._assert_migrates(const.DEVICE_SUBTYPE_SMALL_ERV)

    async def test_pinned_entry_stays(self):
        coordinator = make_coordinator(
            const.DEVICE_SUBTYPE_SMALL_ERV_SEC, SUB_TYPE_ID
        )
        requested = mock_cloud(coordinator, SMALL_ERV_SEC_RESULTS)
        await coordinator._fetch_status()
        self.assertEqual(len(requested), 1)
        self.assertEqual(
            coordinator.device_subtype, const.DEVICE_SUBTYPE_SMALL_ERV_SEC
        )

    async def test_dcerv_unit_never_probes_small_erv_sec(self):
        coordinator = make_coordinator(const.DEVICE_SUBTYPE_DC_ERV, "DCERV-03")
        requested = mock_cloud(coordinator, SMALL_ERV_SEC_RESULTS)
        await coordinator._fetch_status()
        self.assertNotIn("SmallERV-Sec (FV-25ZM2C)", requested)
        self.assertEqual(coordinator.device_subtype, const.DEVICE_SUBTYPE_DC_ERV)
        coordinator._persist_detected_subtype.assert_not_called()


class SmallErvSecStateTests(unittest.IsolatedAsyncioTestCase):
    async def _state(self, air_volume):
        coordinator = make_coordinator(
            const.DEVICE_SUBTYPE_SMALL_ERV_SEC, SUB_TYPE_ID
        )
        mock_cloud(coordinator, {**SMALL_ERV_SEC_RESULTS, "airVo": air_volume})
        await coordinator._fetch_status()
        return coordinator

    async def test_low_reads_as_low(self):
        coordinator = await self._state(1)
        self.assertEqual(coordinator.percentage_step, 50)
        self.assertEqual(coordinator.percentage, 50)

    async def test_high_reads_as_high(self):
        coordinator = await self._state(3)
        self.assertEqual(coordinator.percentage, 100)

    async def test_no_run_modes_or_dcerv_selects(self):
        coordinator = await self._state(1)
        self.assertEqual(coordinator.preset_modes, [])
        self.assertFalse(coordinator.supports_run_mode_select)
        self.assertEqual(coordinator.extra_selects, ())
        self.assertTrue(coordinator.supports_holiday_switch)

    def test_sensor_whitelist(self):
        self.assertEqual(
            const.SENSOR_KEYS_BY_SUBTYPE[const.DEVICE_SUBTYPE_SMALL_ERV_SEC],
            ("raTeC", "oaFilExTL", "saFilExTL", "raFilExTL"),
        )


class SmallErvSecCommandTests(unittest.IsolatedAsyncioTestCase):
    async def _send(self, coordinator, action):
        posted = []

        class Response:
            async def json(self):
                return {"results": {}}

        class Session:
            async def post(self, url, json, headers, ssl):
                posted.append((url, json, headers))
                return Response()

        coordinator.async_set_updated_data = MagicMock()
        coordinator.async_request_refresh = AsyncMock()
        with patch.object(erv, "async_get_clientsession", lambda hass: Session()), \
                patch.object(erv.asyncio, "sleep", AsyncMock()):
            await action()
        return posted

    async def _set(self, percentage):
        coordinator = make_coordinator(
            const.DEVICE_SUBTYPE_SMALL_ERV_SEC, SUB_TYPE_ID
        )
        # The DCERV bean merges the live status before every SET.
        mock_cloud(coordinator, {**SMALL_ERV_SEC_RESULTS, "airVo": 3})
        posted = await self._send(
            coordinator, lambda: coordinator.async_set_percentage(percentage)
        )
        self.assertEqual(len(posted), 1)
        url, body, _ = posted[0]
        self.assertTrue(url.endswith("/App/ADevSetStatusDCERV"))
        return body["params"]

    async def test_low_sends_air_volume_1(self):
        self.assertEqual((await self._set(50))["airVo"], 1)

    async def test_high_sends_air_volume_3(self):
        self.assertEqual((await self._set(100))["airVo"], 3)


if __name__ == "__main__":
    unittest.main()
