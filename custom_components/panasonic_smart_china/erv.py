from __future__ import annotations

import asyncio
from datetime import timedelta
import logging
import re
from urllib.parse import quote

import async_timeout
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator

from .account import PanasonicAccountSession
from .const import (
    AUTH_ERROR_CODES,
    CONF_DEVICE_ID,
    CONF_DEVICE_NAME,
    CONF_DEVICE_SUBTYPE,
    CONF_DEV_SUB_TYPE_ID,
    CONF_DEVICES,
    CONF_TOKEN,
    CONF_USR_ID,
    DEFAULT_LD6C_PARAMS,
    DEVICE_SUBTYPE_SMALL_ERV,
    DOMAIN,
    LD6C_SAFE_CONTROL_KEYS,
    SUPPORTED_ERV_SUBTYPES,
)
from .tls import psmartcloud_fingerprint

_LOGGER = logging.getLogger(__name__)

POLLING_INTERVAL = timedelta(seconds=30)
COMMAND_REFRESH_DELAY = 5

URL_GET_DEV = "https://app.psmartcloud.com/App/UsrGetBindDevInfo"


class PanasonicERVCoordinator(DataUpdateCoordinator[dict]):
    """Per-device ERV API client sharing the parent account session."""

    def __init__(
        self,
        hass,
        entry: ConfigEntry,
        account: PanasonicAccountSession,
        device_id: str,
        device_config: dict,
    ) -> None:
        self._hass = hass
        self._entry = entry
        self._account = account
        self._device_id = device_id
        self._token = device_config[CONF_TOKEN]
        self._device_name = device_config.get(CONF_DEVICE_NAME) or device_id
        self._device_subtype = device_config.get(
            CONF_DEVICE_SUBTYPE, DEVICE_SUBTYPE_SMALL_ERV
        )
        # Vendor devSubTypeId (e.g. "LD7C") stored since v1.7.7; lets the
        # runtime probe build dynamic endpoints for models not yet in
        # SUPPORTED_ERV_SUBTYPES instead of waiting for a release.
        self._dev_sub_type_id = device_config.get(CONF_DEV_SUB_TYPE_ID)
        # Models pinned by devSubTypeId start on their own protocol even when
        # an older release persisted a probed subtype, so entities are built
        # for the right protocol before the first successful fetch.
        self._apply_protocol(self._pinned_subtype() or self._device_subtype)
        self._last_params = self._default_params.copy()
        self._last_status_all_raw: dict = {}
        self._last_status_raw: dict = {}
        # Last non-sleep run mode / air volume seen, so leaving sleep can
        # restore them (ERV-01 sleep forces the lowest air volume).
        self._pre_sleep_run_mode: int | None = None
        self._pre_sleep_air_volume: int | None = None
        super().__init__(
            hass,
            _LOGGER,
            name=f"panasonic_erv_{self._device_id}",
            update_interval=POLLING_INTERVAL,
        )

    def _apply_protocol(self, device_subtype: str, protocol: dict | None = None) -> None:
        """Load endpoint and payload rules for the selected ERV subtype.

        When ``protocol`` is passed (dynamic endpoint discovery for models not
        yet in SUPPORTED_ERV_SUBTYPES), it is used verbatim; otherwise the
        subtype is looked up in the registry with the AUTO fallback to
        SmallERV rules so the runtime probe loop can converge on the real
        protocol on the first fetch.
        """
        if protocol is None:
            # AUTO devices have not been pinned to a protocol yet; start with
            # the SmallERV rules and let the runtime probe loop converge on
            # the real subtype on the first fetch.
            if device_subtype not in SUPPORTED_ERV_SUBTYPES:
                device_subtype = DEVICE_SUBTYPE_SMALL_ERV
            protocol = SUPPORTED_ERV_SUBTYPES[device_subtype]
        self._device_subtype = device_subtype
        self._default_params = protocol["default_params"]
        self._control_params = protocol["control_params"]
        self._merge_current_status_for_control = protocol[
            "merge_current_status_for_control"
        ]
        self._single_field_commands = protocol["single_field_commands"]
        self._safe_control_keys = protocol["safe_control_keys"]
        self._preset_to_air_volume = protocol["preset_to_air_volume"]
        self._air_volume_to_preset = protocol["air_volume_to_preset"]
        self._air_volume_steps = protocol.get("air_volume_steps", [])
        self._run_mode_to_option = protocol.get("run_mode_to_option", {})
        self._option_to_run_mode = protocol.get("option_to_run_mode", {})
        self._run_mode_linked_changes = protocol.get("run_mode_linked_changes", {})
        self._sleep_run_mode = protocol.get("sleep_run_mode")
        self._sleep_exit_default_run_mode = protocol.get("sleep_exit_default_run_mode")
        self._extra_selects = tuple(protocol.get("extra_selects", ()))
        self._status_request_id = protocol.get("status_request_id", 2)
        self._status_ui_version = protocol.get("status_ui_version")
        self._set_request_id = protocol.get("set_request_id", 0)
        self._uses_status_all = protocol.get("uses_status_all", False)
        self._status_all_field_map = protocol.get("status_all_field_map", {})
        self._aux_get_url = protocol.get("aux_get_url")
        self._aux_sensor_keys = set(protocol.get("aux_sensor_keys", ()))
        self._set_field_name_map = protocol.get("set_field_name_map", {})
        self._set_identity_top_level = protocol.get("set_identity_top_level", False)
        self._use_xtoken_header = protocol.get("use_xtoken_header", False)
        self._referer_template = protocol.get("referer_template", "")
        self._supports_holiday_switch = protocol.get("supports_holiday_switch", True)
        self._url_get = protocol["get_url"]
        self._url_set = protocol["set_url"]

    def _dynamic_protocol(self) -> dict | None:
        """Build a probe protocol for an unrecognized vendor devSubTypeId.

        New models not yet in SUPPORTED_ERV_SUBTYPES get their own vendor
        endpoints probed (ADevGetStatus{ID} / ADevSetStatus{ID}). The GET
        probe scores by response field count, so the device's own endpoint
        (richest payload) wins automatically - status/sensor reads work
        without a code release. Control reuses the LD6C bean (the richest
        old-protocol schema) as a best-effort default until the real SET
        schema is confirmed for the model.
        """
        if self._device_subtype in SUPPORTED_ERV_SUBTYPES:
            return None
        sub_type = str(self._dev_sub_type_id or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9_]+", sub_type):
            return None
        dynamic_subtype = f"DYNAMIC-{sub_type}"
        return {
            "label": dynamic_subtype,
            "get_url": f"https://app.psmartcloud.com/App/ADevGetStatus{sub_type}",
            "set_url": f"https://app.psmartcloud.com/App/ADevSetStatus{sub_type}",
            "default_params": DEFAULT_LD6C_PARAMS,
            "control_params": DEFAULT_LD6C_PARAMS,
            "merge_current_status_for_control": True,
            "single_field_commands": False,
            "safe_control_keys": LD6C_SAFE_CONTROL_KEYS,
            "preset_to_air_volume": {},
            "air_volume_to_preset": {},
            "air_volume_steps": [],
            "run_mode_to_option": {},
            "option_to_run_mode": {},
            "signature_keys": frozenset(),
            "extra_selects": (),
            "status_request_id": 1,
            "status_ui_version": 4.0,
            "set_request_id": 1,
        }

    @property
    def device_id(self) -> str:
        return self._device_id

    @property
    def device_name(self) -> str:
        return self._device_name

    @property
    def ha_device_info(self) -> dict:
        from homeassistant.const import CONF_USERNAME

        from .account_data import account_unique_id

        return {
            "identifiers": {(DOMAIN, self._device_id)},
            "manufacturer": "Panasonic",
            "model": self._device_subtype,
            "name": self._device_name,
            "via_device": (
                DOMAIN,
                account_unique_id(
                    self._entry.data.get(CONF_USERNAME),
                    self._account.usr_id,
                ),
            ),
        }

    @property
    def device_subtype(self) -> str:
        return self._device_subtype

    @property
    def is_on(self) -> bool:
        return self._int_param("runSta") == 1

    @property
    def preset_modes(self) -> list[str]:
        return list(self._option_to_run_mode.keys())

    @property
    def preset_mode(self) -> str | None:
        return self.current_run_mode

    @property
    def percentage_step(self) -> int | None:
        if not self._air_volume_steps:
            return None
        return max(1, 100 // len(self._air_volume_steps))

    @property
    def percentage(self) -> int | None:
        if not self._air_volume_steps:
            return None
        if not self.is_on:
            return 0

        current_air_volume = self._int_param("airVo")
        try:
            current_index = self._air_volume_steps.index(current_air_volume)
        except ValueError:
            current_index = 0

        return ((current_index + 1) * 100) // len(self._air_volume_steps)

    @property
    def run_mode_options(self) -> list[str]:
        return list(self._option_to_run_mode.keys())

    @property
    def current_run_mode(self) -> str | None:
        return self._run_mode_to_option.get(self._int_param("runM"))

    @property
    def supports_run_mode_select(self) -> bool:
        return bool(self._option_to_run_mode)

    @property
    def extra_selects(self) -> tuple[dict, ...]:
        return self._extra_selects

    def supports_control_field(self, field: str) -> bool:
        # Auxiliary entities use internal names (holM/windPath/...), while
        # Info-family safe_control_keys hold the wire names. Translate first,
        # otherwise holiday/wind entities are permanently unavailable.
        wire_field = self._set_field_name_map.get(field, field)
        return wire_field in self._safe_control_keys

    @property
    def supports_holiday_switch(self) -> bool:
        """Whether the holiday-mode switch entity should be exposed."""
        return self._supports_holiday_switch

    def field_value(self, field: str):
        return self._last_params.get(field)

    def _int_param(self, field: str) -> int | None:
        raw = self._last_params.get(field)
        try:
            return int(raw)
        except (TypeError, ValueError):
            return None

    @property
    def extra_state_attributes(self) -> dict:
        attrs = {
            "device_id": self._device_id,
            "device_subtype": self._device_subtype,
            "offline": self._last_params.get("offline"),
            "runSta": self._last_params.get("runSta"),
            "airVo": self._last_params.get("airVo"),
            "runM": self._last_params.get("runM"),
            "dehumid": self._last_params.get("dehumid"),
            "filSet": self._last_params.get("filSet"),
            "oaFilExPM": self._last_params.get("oaFilExPM"),
            "saFilEx": self._last_params.get("saFilEx"),
            "raFilEx": self._last_params.get("raFilEx"),
        }
        for key in (
            "holM",
            "preSet",
            "preM",
            "pmSen",
            "coSen",
            "tvSen",
            "userSupWind",
            "userExhWind",
            "oaFilEx",
            "saFilCl",
            "raFilCl",
            "oaPMC",
            "saPMC",
            "raPMC",
            "oaHumC",
            "raHumC",
            "oaTeC",
            "saTeC",
            "raTeC",
            "raCO2C",
            "raTVC",
            "oaFilExTL",
            "saFilExTL",
            "raFilExTL",
        ):
            if key in self._last_params:
                attrs[key] = self._last_params.get(key)
        if self.current_run_mode is not None:
            attrs["run_mode"] = self.current_run_mode
        return attrs

    async def _async_update_data(self) -> dict:
        """Fetch the latest ERV status."""
        data = await self._fetch_status()
        if data is None:
            raise RuntimeError(
                f"Could not fetch ERV status for {self._device_id} using any known subtype"
            )
        return data

    async def async_turn_on(
        self,
        percentage: int | None = None,
        preset_mode: str | None = None,
    ) -> None:
        """Turn the ERV on, optionally selecting speed and run mode."""
        if self._single_field_commands:
            commands = [{"runSta": 1}]
            if percentage is not None:
                air_volume = self._percentage_to_air_volume(percentage)
                if air_volume is not None:
                    commands.append({"airVo": air_volume})
            if preset_mode in self._option_to_run_mode:
                commands.append(
                    self._run_mode_changes(self._option_to_run_mode[preset_mode])
                )
            await self._async_send_command_sequence(commands)
            return

        changes = {"runSta": 1}
        if percentage is not None:
            air_volume = self._percentage_to_air_volume(percentage)
            if air_volume is not None:
                changes["airVo"] = air_volume
        if preset_mode in self._option_to_run_mode:
            changes["runM"] = self._option_to_run_mode[preset_mode]
        await self.async_send_command(changes)

    async def async_turn_off(self) -> None:
        """Turn the ERV off."""
        await self.async_send_command({"runSta": 0})

    async def async_set_percentage(self, percentage: int) -> None:
        """Set ERV air volume using HA percentage semantics."""
        air_volume = self._percentage_to_air_volume(percentage)
        if air_volume is None:
            await self.async_turn_off()
            return

        if self._single_field_commands:
            commands = []
            if not self.is_on:
                commands.append({"runSta": 1})
            if self._in_sleep_mode():
                # Sleep locks the lowest air volume on ERV-01: leave sleep
                # (back to the pre-sleep mode) and apply the speed together.
                commands.append(
                    {"runM": self._sleep_exit_run_mode(), "airVo": air_volume}
                )
            else:
                commands.append({"airVo": air_volume})
            await self._async_send_command_sequence(commands)
            return

        await self.async_send_command({"runSta": 1, "airVo": air_volume})

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Set ERV run mode using HA preset modes."""
        if preset_mode not in self._option_to_run_mode:
            _LOGGER.warning("Unsupported ERV run mode requested: %s", preset_mode)
            return

        if self._single_field_commands:
            commands = []
            if not self.is_on:
                commands.append({"runSta": 1})
            commands.append(
                self._run_mode_changes(self._option_to_run_mode[preset_mode])
            )
            await self._async_send_command_sequence(commands)
            return

        await self.async_send_command(
            {"runSta": 1, **self._run_mode_changes(self._option_to_run_mode[preset_mode])}
        )

    async def async_set_run_mode(self, option: str) -> None:
        """Set the MidERV run mode."""
        run_mode = self._option_to_run_mode.get(option)
        if run_mode is None:
            _LOGGER.warning("Unsupported ERV run mode requested: %s", option)
            return

        if self._single_field_commands:
            commands = []
            if not self.is_on:
                commands.append({"runSta": 1})
            commands.append(self._run_mode_changes(run_mode))
            await self._async_send_command_sequence(commands)
            return

        await self.async_send_command({"runSta": 1, **self._run_mode_changes(run_mode)})

    def _run_mode_changes(self, run_mode: int) -> dict:
        """Return the run-mode change plus any protocol-linked field changes.

        ERV-01: the official page sends airVolume=1 together with sleep mode.
        """
        changes = {"runM": run_mode}
        changes.update(self._run_mode_linked_changes.get(run_mode, {}))
        if (
            self._in_sleep_mode()
            and run_mode != self._sleep_run_mode
            and self._pre_sleep_air_volume is not None
        ):
            # Official page: leaving sleep restores the pre-sleep air volume.
            changes.setdefault("airVo", self._pre_sleep_air_volume)
        return changes

    def _in_sleep_mode(self) -> bool:
        return (
            self._sleep_run_mode is not None
            and self._int_param("runM") == self._sleep_run_mode
        )

    def _sleep_exit_run_mode(self) -> int:
        if self._pre_sleep_run_mode is not None:
            return self._pre_sleep_run_mode
        return self._sleep_exit_default_run_mode

    def _remember_pre_sleep_state(self, params: dict) -> None:
        """Track the last non-sleep run mode and air volume."""
        if self._sleep_run_mode is None:
            return
        try:
            run_mode = int(params.get("runM"))
            air_volume = int(params.get("airVo"))
        except (TypeError, ValueError):
            return
        if run_mode == self._sleep_run_mode or run_mode not in self._run_mode_to_option:
            return
        self._pre_sleep_run_mode = run_mode
        if air_volume in self._air_volume_steps:
            self._pre_sleep_air_volume = air_volume

    def _protocol_allowed_for_device(self, protocol: dict) -> bool:
        """Gate protocols that must only be probed for matching devSubTypeId."""
        prefixes = protocol.get("dev_sub_type_prefixes")
        if not prefixes:
            return True
        sub_type = str(self._dev_sub_type_id or "").upper()
        return any(sub_type.startswith(prefix) for prefix in prefixes)

    def _pinned_subtype(self) -> str | None:
        """Return the protocol pinned to this device's devSubTypeId, if any.

        Some models answer on another model's endpoints with that model's full
        bean (smallErvSec on DCERV), so a score-based probe can never pick
        them. Their protocol is chosen by devSubTypeId alone.
        """
        for subtype, protocol in SUPPORTED_ERV_SUBTYPES.items():
            if protocol.get("pin_by_dev_sub_type") and protocol.get(
                "dev_sub_type_prefixes"
            ) and self._protocol_allowed_for_device(protocol):
                return subtype
        return None

    async def async_set_field(self, field: str, value: int) -> None:
        """Set a protocol field exposed through an auxiliary entity."""
        if not self.supports_control_field(field):
            _LOGGER.warning("Unsupported ERV control field requested: %s", field)
            return
        await self.async_send_command({field: value})

    async def _async_send_command_sequence(self, commands: list[dict]) -> None:
        """Send protocol-safe commands in order and refresh after the final one."""
        for index, changes in enumerate(commands):
            await self.async_send_command(
                changes,
                refresh=index == len(commands) - 1,
            )

    def _percentage_to_air_volume(self, percentage: int) -> int | None:
        """Map a HA percentage to the nearest supported ERV air volume."""
        if not self._air_volume_steps:
            return None
        if percentage <= 0:
            return None

        level_count = len(self._air_volume_steps)
        level = min(level_count, max(1, (percentage * level_count + 99) // 100))
        return self._air_volume_steps[level - 1]

    async def _fetch_status(self, *, _retried: bool = False):
        """Fetch the current ERV status."""
        seen_generation = self._account.generation
        pinned_subtype = self._pinned_subtype()
        if pinned_subtype:
            # Pinned models never take part in the score-based probe.
            probe_order = [pinned_subtype]
        else:
            probe_order = [
                subtype
                for subtype in (self._device_subtype,)
                if subtype in SUPPORTED_ERV_SUBTYPES
            ]
            for subtype in SUPPORTED_ERV_SUBTYPES:
                if subtype not in probe_order:
                    probe_order.append(subtype)
            probe_order = [
                subtype
                for subtype in probe_order
                if subtype == self._device_subtype
                or self._protocol_allowed_for_device(
                    SUPPORTED_ERV_SUBTYPES[subtype]
                )
            ]

        # Unrecognized models (AUTO or unknown subtype with a vendor
        # devSubTypeId) get their own vendor endpoints probed last so status
        # reads work before a release adds the model (v1.7.7).
        dynamic_protocol = None if pinned_subtype else self._dynamic_protocol()
        dynamic_subtype = dynamic_protocol["label"] if dynamic_protocol else None
        if dynamic_subtype:
            probe_order.append(dynamic_subtype)

        candidates: list[tuple[int, int, int, int, str, dict]] = []
        probe_errors = []

        for subtype in probe_order:
            if subtype == dynamic_subtype and dynamic_protocol is not None:
                protocol = dynamic_protocol
            else:
                protocol = SUPPORTED_ERV_SUBTYPES[subtype]
            try:
                json_data = await self._request_status(protocol)
            except Exception as err:
                _LOGGER.debug("Fetch ERV status failed via %s: %s", subtype, err)
                continue

            error = json_data.get("error")
            if isinstance(error, dict) and "token" in str(error.get("message", "")):
                raise RuntimeError(
                    f"Panasonic device token rejected for {self._device_id}: {error}"
                )

            error_code = self._response_error_code(json_data)
            if error_code in AUTH_ERROR_CODES:
                probe_errors.append((subtype, json_data))
                _LOGGER.debug(
                    "ERV status probe returned auth error for %s via %s: %s",
                    self._device_id,
                    subtype,
                    json_data,
                )
                break
            if error_code and error_code != "0":
                probe_errors.append((subtype, json_data))
                _LOGGER.debug(
                    "ERV status probe returned error for %s via %s: %s",
                    self._device_id,
                    subtype,
                    json_data,
                )
                continue

            results = json_data.get("results")
            if not isinstance(results, dict):
                _LOGGER.debug(
                    "ERV status probe failed for %s via %s: %s",
                    self._device_id,
                    subtype,
                    json_data,
                )
                continue

            if not results:
                _LOGGER.debug(
                    "ERV status probe returned empty state for %s via %s: %s",
                    self._device_id,
                    subtype,
                    json_data,
                )
                continue

            merged = protocol["default_params"].copy()
            merged.update(results)
            if protocol.get("uses_status_all"):
                # LD5C legacy: signature judged on the RAW statusAll payload
                # keys (runningStatus/runningMode/airVolume...). The mapped
                # names (runSta/runM/airVo) collide with common fields that
                # the live MidERV endpoint returns for EVERY device, which
                # would misclassify SmallERV/MidERV devices as LD5C.
                raw_status_all = self._last_status_all_raw or {}
                raw_keys = set(protocol.get("status_all_field_map", {}).keys())
                signature_score = sum(
                    1 for key in raw_keys if key in raw_status_all
                )
            elif protocol.get("status_all_field_map"):
                # Info-family protocols (LD5C): the live Info GET returns the
                # device's own long camelCase names; score against the raw
                # pre-mapping response for the same collision reason.
                raw_status = self._last_status_raw or {}
                raw_keys = set(protocol.get("status_all_field_map", {}).keys())
                signature_score = sum(
                    1 for key in raw_keys if key in raw_status
                )
            else:
                signature_score = sum(
                    1 for key in protocol.get("signature_keys", set()) if key in results
                )
            if subtype == dynamic_subtype:
                # Dynamic candidates (unrecognized devSubTypeId) win by
                # response field count: the device's own vendor endpoint
                # returns the richest payload by definition. known_run_mode
                # is also forced to the top: the device's own endpoint must
                # beat known-protocol guesses (whose runM hit may be a
                # generic-field coincidence, e.g. LD6C runM=1 in DCERV map).
                signature_score = len(results)
                known_run_mode = 1
            else:
                known_run_mode = self._known_run_mode_score(protocol, results)
            # Probe all known protocols and prefer the richest signature match.
            # This avoids pinning MidERV-capable devices to SmallERV just because
            # the generic SmallERV endpoint returned a partial response first.
            candidates.append(
                (
                    known_run_mode,
                    signature_score,
                    len(results),
                    -probe_order.index(subtype),
                    subtype,
                    merged,
                )
            )

        if not candidates:
            if probe_errors:
                # Auth-related failures (e.g. 4102 认证错误 / 3003 / 3004)
                # mean the shared account session went stale. Refresh once
                # and retry this fetch so every device picks up the new SSID.
                last_error = probe_errors[-1][1]
                last_code = self._response_error_code(last_error)
                if last_code in AUTH_ERROR_CODES and not _retried:
                    refreshed = await self._account.async_refresh_session(
                        seen_generation=seen_generation
                    )
                    if refreshed:
                        return await self._fetch_status(_retried=True)
                raise RuntimeError(
                    f"Could not fetch ERV status for {self._device_id}: {last_error}"
                )
            return None

        _, _, _, _, detected_subtype, merged = max(candidates)

        if detected_subtype != self._device_subtype:
            if detected_subtype == dynamic_subtype:
                # Unrecognized model: use its own endpoints but keep the
                # configured subtype (AUTO) so discovery re-runs on restart.
                _LOGGER.info(
                    "Using dynamic vendor endpoints for device %s (devSubTypeId=%s)",
                    self._device_id,
                    self._dev_sub_type_id,
                )
                self._apply_protocol(detected_subtype, dynamic_protocol)
            else:
                _LOGGER.info(
                    "Detected ERV subtype %s for device %s",
                    detected_subtype,
                    self._device_id,
                )
                self._apply_protocol(detected_subtype)
                self._persist_detected_subtype(detected_subtype)
        elif pinned_subtype:
            # Entries probed as another subtype by an older release self-heal
            # (no-op once the stored subtype matches).
            self._persist_detected_subtype(pinned_subtype)

        self._last_params = merged
        self._remember_pre_sleep_state(merged)
        self.data = merged
        return merged

    def _persist_detected_subtype(self, detected_subtype: str) -> None:
        """Persist runtime subtype upgrades so old config entries self-heal."""
        devices = dict(self._entry.data.get(CONF_DEVICES) or {})
        current = dict(devices.get(self._device_id) or {})
        if current.get(CONF_DEVICE_SUBTYPE) == detected_subtype:
            return
        current[CONF_DEVICE_SUBTYPE] = detected_subtype
        devices[self._device_id] = current
        self._hass.config_entries.async_update_entry(
            self._entry,
            data={**self._entry.data, CONF_DEVICES: devices},
        )

    def _known_run_mode_score(self, protocol: dict, results: dict) -> int:
        """Return 1 only when runM is meaningful for the candidate protocol."""
        run_mode_map = protocol.get("run_mode_to_option", {})
        if "runM" not in results:
            return 0
        try:
            return 1 if int(results["runM"]) in run_mode_map else 0
        except (TypeError, ValueError):
            return 0

    async def _request_status(self, protocol: dict):
        """Send a raw ERV status request to a specific endpoint."""
        if protocol.get("uses_status_all"):
            # LD5C legacy: control fields (runningStatus/runningMode/airVolume)
            # only exist in the device-list statusAll payload; sensors come
            # from the live MidERV endpoint. Merge both into one result dict.
            json_data = await self._request_status_endpoint(protocol)
            if json_data is None:
                return None
            status_all = await self._request_status_all()
            # Keep the raw payload around so the probe loop can score the
            # LD5C signature against its own field names instead of the
            # mapped runSta/runM/airVo (which every endpoint returns).
            self._last_status_all_raw = status_all or {}
            if status_all:
                # Map with the probed protocol's own field map, not the
                # currently applied one, so a probe candidate's result is
                # complete on the poll where it wins.
                field_map = protocol.get("status_all_field_map", {})
                mapped = {
                    internal: status_all[external]
                    for external, internal in field_map.items()
                    if external in status_all
                }
                results = json_data.get("results")
                if isinstance(results, dict):
                    results.update(mapped)
                    json_data["results"] = results
                else:
                    json_data["results"] = mapped
            return json_data

        json_data = await self._request_status_endpoint(protocol)
        if json_data is None:
            return None

        # Protocols with a response field map (LD5C Info endpoints) return
        # their own long camelCase names; map them to the internal names the
        # entity code consumes and keep the raw response for signature scoring.
        field_map = protocol.get("status_all_field_map")
        if field_map:
            results = json_data.get("results")
            if isinstance(results, dict):
                self._last_status_raw = results
                mapped = {
                    internal: results[external]
                    for external, internal in field_map.items()
                    if external in results
                }
                new_results = {
                    key: value
                    for key, value in results.items()
                    if key not in field_map
                }
                new_results.update(mapped)
                json_data["results"] = new_results

        # Supplementary sensor source (LD5C): the live Info GET returns
        # real-time control state but its sensor fields are invalid sentinels
        # on this model; real readings come from the MidERV GET endpoint.
        # Merge only the whitelisted sensor keys so control fields are never
        # overwritten by the auxiliary endpoint's generic values.
        if self._aux_get_url and self._aux_sensor_keys:
            aux = await self._request_status_aux()
            if aux:
                results = json_data.get("results")
                if isinstance(results, dict):
                    results.update(aux)
        return json_data

    async def _request_status_aux(self) -> dict | None:
        """Fetch supplementary sensor values (LD5C: MidERV GET endpoint)."""
        payload = {
            "id": self._status_request_id,
            "params": {
                "token": self._token,
                "deviceId": self._device_id,
                "usrId": self._account.usr_id,
            },
        }
        session = async_get_clientsession(self._hass)
        try:
            async with async_timeout.timeout(10):
                response = await session.post(
                    self._aux_get_url,
                    json=payload,
                    headers=self._get_headers(),
                    ssl=psmartcloud_fingerprint(),
                )
                data = await response.json()
        except Exception as err:  # noqa: BLE001
            _LOGGER.debug("ERV aux sensor fetch failed for %s: %s", self._device_id, err)
            return None
        results = data.get("results")
        if not isinstance(results, dict):
            return None
        return {
            key: value
            for key, value in results.items()
            if key in self._aux_sensor_keys
        }

    async def _request_status_all(self) -> dict | None:
        """Fetch the device-list statusAll payload used by LD5C control state.

        familyId/realFamilyId are optional: some accounts never receive them
        in UsrLogin, yet UsrGetBindDevInfo still answers without them.
        Auth failures are handled by the shared account session in
        ``_fetch_status`` — this method must not re-login on its own.
        """
        payload = {
            "id": 3,
            "uiVersion": 4.0,
            "params": {
                "realFamilyId": self._account.real_family_id,
                "familyId": self._account.family_id,
                "usrId": self._account.usr_id,
            },
        }
        session = async_get_clientsession(self._hass)
        try:
            async with async_timeout.timeout(10):
                response = await session.post(
                    URL_GET_DEV,
                    json=payload,
                    headers=self._get_headers(),
                    ssl=psmartcloud_fingerprint(),
                )
                dev_res = await response.json()
        except Exception as err:
            _LOGGER.debug("LD5C statusAll fetch failed for %s: %s", self._device_id, err)
            return None

        for dev in dev_res.get("results", {}).get("devList", []):
            if dev.get("deviceId") == self._device_id:
                status_all = dev.get("params", {}).get("statusAll") or {}
                # Panasonic returns statusAll values as strings; normalize to
                # int so control payloads and attribute display stay clean.
                return self._normalize_status_all(status_all)
        return None

    @staticmethod
    def _normalize_status_all(status_all: dict) -> dict:
        """Convert statusAll string values to int where possible."""
        normalized = {}
        for key, value in status_all.items():
            try:
                normalized[key] = int(value)
            except (TypeError, ValueError):
                normalized[key] = value
        return normalized

    async def _request_status_endpoint(self, protocol: dict):
        """Send a raw ERV status request to the configured status endpoint."""
        payload = {
            "id": protocol.get("status_request_id", 2),
            "params": {
                "token": self._token,
                "deviceId": self._device_id,
                "usrId": self._account.usr_id,
            },
        }
        if protocol.get("status_identity_top_level"):
            # Info-family endpoints expect usrId/deviceId/token at the top
            # level of the request body (official web page request shape).
            payload = {
                "id": protocol.get("status_request_id", 2),
                CONF_USR_ID: self._account.usr_id,
                CONF_DEVICE_ID: self._device_id,
                CONF_TOKEN: self._token,
            }
        if protocol.get("status_ui_version") is not None:
            payload["uiVersion"] = protocol["status_ui_version"]
        session = async_get_clientsession(self._hass)
        async with async_timeout.timeout(10):
            response = await session.post(
                protocol["get_url"],
                json=payload,
                headers=self._get_headers(),
                ssl=psmartcloud_fingerprint(),
            )
            return await response.json()

    async def async_send_command(
        self,
        changes: dict,
        *,
        refresh: bool = True,
        _retried: bool = False,
    ) -> None:
        """Send a control request using the selected ERV protocol rules."""
        seen_generation = self._account.generation
        # Keep the internal-name changes for the optimistic state update below;
        # the wire-name copy is only for the request body. Without this, a
        # mapped protocol (CABINET/LD5C) stores "airVolume" in _last_params
        # while the entity reads "airVo", so HA shows the old speed until the
        # next poll.
        internal_changes = dict(changes)
        # Protocols with a set field map (LD5C) speak their own wire field
        # names (runningStatus/runningMode/airVolume) and send the full bean
        # with only the target field changed - exactly like the official
        # Panasonic web control page - so no live status merge is performed.
        if self._set_field_name_map:
            changes = {
                self._set_field_name_map.get(key, key): value
                for key, value in changes.items()
            }

        latest_params = None
        if self._merge_current_status_for_control:
            latest_params = await self._fetch_status()

        current_params = self._control_params.copy()
        if self._merge_current_status_for_control:
            current_params.update(self._last_params)
            if latest_params:
                current_params.update(latest_params)

        current_params.update(changes)
        if not self._set_identity_top_level:
            current_params[CONF_DEVICE_ID] = self._device_id
            current_params[CONF_TOKEN] = self._token
            current_params[CONF_USR_ID] = self._account.usr_id

        params = {
            key: current_params[key]
            for key in self._safe_control_keys
            if key in current_params
        }

        body = {"id": self._set_request_id, "params": params}
        if self._set_identity_top_level:
            # Info-family endpoints expect usrId/deviceId/token at the top
            # level of the request body (official web page request shape).
            body = {
                "id": self._set_request_id,
                CONF_USR_ID: self._account.usr_id,
                CONF_DEVICE_ID: self._device_id,
                CONF_TOKEN: self._token,
                "params": params,
            }

        log_body = {
            key: ("***" if key == CONF_TOKEN else value)
            for key, value in body.items()
        }
        log_body["params"] = {
            key: ("***" if key in (CONF_TOKEN, "token") else value)
            for key, value in params.items()
        }
        _LOGGER.debug(
            "ERV set %s -> %s body=%s",
            self._device_id,
            self._url_set,
            log_body,
        )

        session = async_get_clientsession(self._hass)
        async with async_timeout.timeout(10):
            response = await session.post(
                self._url_set,
                json=body,
                headers=self._get_headers(for_set=True),
                ssl=psmartcloud_fingerprint(),
            )
            response_json = await response.json()

        _LOGGER.debug("ERV set response %s: %s", self._device_id, response_json)

        error_code = self._response_error_code(response_json)
        if error_code in AUTH_ERROR_CODES and not _retried:
            refreshed = await self._account.async_refresh_session(
                seen_generation=seen_generation
            )
            if refreshed:
                await self.async_send_command(
                    changes, refresh=refresh, _retried=True
                )
                return
        if error_code and error_code != "0":
            raise RuntimeError(
                f"Panasonic ERV set command failed for {self._device_id}: {response_json}"
            )

        optimistic_params = self._default_params.copy()
        optimistic_params.update(self._last_params)
        optimistic_params.update(internal_changes)
        self._last_params = optimistic_params
        self.async_set_updated_data(self._last_params)
        if refresh:
            await asyncio.sleep(COMMAND_REFRESH_DELAY)
            await self.async_request_refresh()

    def _response_error_code(self, response_json: dict) -> str:
        """Return either Panasonic errorCode or JSON-RPC style error.code."""
        error_code = response_json.get("errorCode")
        if error_code not in (None, ""):
            return str(error_code)

        error = response_json.get("error")
        if isinstance(error, dict):
            nested_code = error.get("code")
            if nested_code not in (None, ""):
                return str(nested_code)
        return ""

    def _get_headers(self, *, for_set: bool = False) -> dict:
        headers = self._account.request_headers(use_xtoken=self._use_xtoken_header)
        if for_set and self._referer_template:
            # The cloud validates the Referer against the official control
            # page. Without it, SET requests return HTTP 200 + todoId but the
            # command is silently dropped (issue #10, HAR-confirmed). Quote
            # every query value so a non-ASCII device name cannot break
            # aiohttp's latin-1 header encoding.
            dev_type = str(self._dev_sub_type_id or "CABINET").upper()
            headers["Referer"] = self._referer_template.format(
                dev_type=dev_type,
                device_id=quote(str(self._device_id or ""), safe=""),
                usr_id=quote(str(self._account.usr_id or ""), safe=""),
                ssid=quote(str(self._account.ssid or ""), safe=""),
                device_name=quote(str(self._device_name or ""), safe=""),
            )
        return headers
