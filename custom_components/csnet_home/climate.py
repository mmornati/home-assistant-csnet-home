"""Create a Climate Component for Home Assistant."""

import logging

from homeassistant.components.climate import FAN_AUTO, ClimateEntity, HVACAction, HVACMode
from homeassistant.components.climate.const import FAN_ON, ClimateEntityFeature
from homeassistant.const import UnitOfTemperature
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import (
    CONF_FAN_COIL_MODEL,
    CONF_MAX_TEMP_OVERRIDE,
    DEFAULT_FAN_COIL_MODEL,
    DOMAIN,
    FAN_COIL_MODEL_LEGACY,
    FAN_SPEED_MAP_LEGACY,
    FAN_SPEED_MAP_STANDARD,
    FAN_SPEED_REVERSE_MAP_LEGACY,
    FAN_SPEED_REVERSE_MAP_STANDARD,
    HEATING_MAX_TEMPERATURE,
    HEATING_MIN_TEMPERATURE,
    OPERATION_STATUS_MAP,
    OPST_COOL_T_ON,
    OPST_HEAT_T_ON,
    OTC_COOLING_TYPE_NAMES,
    OTC_HEATING_TYPE_NAMES,
    WATER_CIRCUIT_MAX_COOL,
    WATER_CIRCUIT_MAX_HEAT,
    WATER_CIRCUIT_MIN_COOL,
    WATER_CIRCUIT_MIN_HEAT,
)
from .helpers import extract_heating_status, firmware_version, zone_device_identifier, zone_key

_LOGGER = logging.getLogger(__name__)

# Orders to the unit go out one at a time; reads come from the coordinator
PARALLEL_UPDATES = 1


async def async_setup_entry(hass, entry, async_add_entities):
    """Set up the climate platform for CSNet Home."""
    _LOGGER.debug("Starting CSNet Home climate setup")

    coordinator = entry.runtime_data.coordinator
    # Add sensors based on the coordinator's data
    async_add_entities(
        [
            CSNetHomeClimate(
                coordinator,
                entry,
                sensor_data=sensor_data,
                common_data=coordinator.get_common_data()["device_status"].get(sensor_data["device_id"], {}),
            )
            for sensor_data in coordinator.get_sensors_data()
            if sensor_data.get("zone_id") not in [3, 4]  # Skip water heater (3) and swimming pool (4)
        ]
    )


class CSNetHomeClimate(CoordinatorEntity, ClimateEntity):
    """Representation of a thermostat (climate) entity."""

    _attr_native_temperature_unit = UnitOfTemperature.CELSIUS
    # Home Assistant < 2026.11 only reads the non-native name; providing both
    # names keeps newer releases from reporting the deprecated one.
    _attr_temperature_unit = UnitOfTemperature.CELSIUS

    def __init__(self, coordinator, entry, sensor_data, common_data):
        """Initialize the thermostat entity."""
        super().__init__(coordinator)
        self.hass = coordinator.hass
        self._sensor_data = sensor_data
        self._common_data = common_data
        self._attr_name = self._sensor_data.get("room_name", "Unknown")
        # Stable identity: CSNet room names can be renamed by the user
        self._zone_ids = (
            sensor_data.get("device_id"),
            sensor_data.get("room_id"),
            sensor_data.get("zone_id"),
        )
        self._zone_key = zone_key(sensor_data)
        self.entry = entry
        # Temperature limits will be computed dynamically based on mode
        # The modes, presets and fan modes offered are set from what the unit
        # reports, in _update_capabilities()
        self._silent_mode_available = True
        # Room setpoints move in half degrees, water setpoints in whole degrees
        self._attr_target_temperature_step = 1.0 if sensor_data.get("zone_id") in (5, 6) else 0.5
        self._attr_preset_modes = ["comfort", "eco"]
        if self._sensor_data.get("ecocomfort") == 0:
            self._attr_preset_mode = "eco"
        else:
            self._attr_preset_mode = "comfort"

        installation_devices_data = self.coordinator.get_installation_devices_data()
        cloud_api = self.entry.runtime_data.api

        # Determine Fan Coil type from config
        self._fan_model = self.entry.data.get(CONF_FAN_COIL_MODEL, DEFAULT_FAN_COIL_MODEL)

        # Set the correct maps
        if self._fan_model == FAN_COIL_MODEL_LEGACY:
            self._fan_speed_map = FAN_SPEED_MAP_LEGACY
            self._fan_speed_reverse_map = FAN_SPEED_REVERSE_MAP_LEGACY
        else:
            self._fan_speed_map = FAN_SPEED_MAP_STANDARD
            self._fan_speed_reverse_map = FAN_SPEED_REVERSE_MAP_STANDARD

        # If user selects Legacy control it's assumed that a fan coil is installed
        if self._fan_model == FAN_COIL_MODEL_LEGACY:
            self._is_fan_coil = True
        else:
            # If it's Standard, then API detection is used
            self._is_fan_coil = cloud_api.is_fan_coil_compatible(installation_devices_data, self._sensor_data.get("parent_id"))

        self._update_capabilities()

        self._assumed_fan_mode = self._get_fan_mode_from_data()

        # cache for dynamically computed limits
        self._cached_limits: tuple[float | None, float | None] | None = None

    def _update_capabilities(self) -> None:
        """Offer what the unit reports it can do, as the CSNet web app does.

        A capability the unit does not report at all (older data, a request
        that failed) is kept: only an explicit "no" removes an option. The
        mode the zone is in right now is always offered.
        """
        data = self._sensor_data
        modes = [HVACMode.OFF, HVACMode.HEAT]
        if data.get("has_cooling") is not False or data.get("mode") == 0:
            modes.append(HVACMode.COOL)
        if data.get("has_auto") is not False or data.get("mode") == 2:
            modes.append(HVACMode.HEAT_COOL)
        self._attr_hvac_modes = modes

        features = ClimateEntityFeature.TARGET_TEMPERATURE | ClimateEntityFeature.TURN_ON | ClimateEntityFeature.TURN_OFF
        # ecocomfort is -1 where the circuit has no eco/comfort choice
        if data.get("ecocomfort") != -1:
            features |= ClimateEntityFeature.PRESET_MODE

        if self._is_fan_coil:
            # Fan coil systems use fan speed control
            self._attr_fan_modes = list(self._fan_speed_map.keys())
            features |= ClimateEntityFeature.FAN_MODE
        else:
            # Other systems use the fan mode for silent mode (auto = normal, on = silent), when they have one
            installation_devices_data = self.coordinator.get_installation_devices_data()
            if installation_devices_data:
                self._silent_mode_available = self.entry.runtime_data.api.has_silent_mode(installation_devices_data, data.get("parent_id"))
            if self._silent_mode_available:
                self._attr_fan_modes = [FAN_AUTO, FAN_ON]
                features |= ClimateEntityFeature.FAN_MODE
            else:
                self._attr_fan_modes = None
        self._attr_supported_features = features

    def _fan_circuit(self):
        """Return the fan circuit: C1 for zone 1 and C1 water (5), C2 otherwise."""
        return 1 if self._sensor_data.get("zone_id") in (1, 5) else 2

    def _get_fan_mode_from_data(self):
        """Read the fan mode from the raw API data."""
        if self._sensor_data is None:
            return FAN_AUTO if not self._is_fan_coil else "auto"

        if self._is_fan_coil:
            # Fan speed for fan coil
            circuit = self._fan_circuit()

            fan_speed_key = f"fan{circuit}_speed"
            fan_speed = self._sensor_data.get(fan_speed_key)

            if fan_speed is not None and fan_speed >= 0:
                return self._fan_speed_reverse_map.get(fan_speed, "auto")
            return "auto"

        # Silent mode for non fan coil systems
        silent_mode = self._sensor_data.get("silent_mode")
        # silent_mode: 0 = Off (auto), 1 = On (silent)
        if silent_mode == 1:
            return FAN_ON
        return FAN_AUTO

    @property
    def native_current_temperature(self):
        """Return the current temperature."""
        if self._sensor_data is None:
            return None
        return self._sensor_data["current_temperature"]

    @property
    def hvac_mode(self):
        """Return the current operation mode."""
        # Operation mode can be COOL (0), HEAT (1), AUTO (2), or OFF
        if self._sensor_data is None:
            return HVACMode.OFF
        if self._sensor_data.get("on_off") == 0:
            return HVACMode.OFF
        mode = self._sensor_data.get("mode")
        if mode == 0:
            return HVACMode.COOL
        if mode == 1:
            return HVACMode.HEAT
        if mode == 2:
            return HVACMode.HEAT_COOL
        return HVACMode.OFF

    @property
    def preset_mode(self):
        """Return the current preset mode."""
        if self._sensor_data is None:
            return "comfort"
        eco_comfort = self._sensor_data.get("ecocomfort")
        if eco_comfort == 0:
            return "eco"
        if eco_comfort == 1:
            return "comfort"
        # If not available (-1) default to comfort
        return "comfort"

    @property
    def fan_mode(self):
        """Return the current fan mode (fan speed for fan coil, silent mode otherwise)."""
        return self._assumed_fan_mode

    @property
    def native_target_temperature(self):
        """Return the target temperature set by the user."""
        if self._sensor_data is None:
            return None

        zone_id = self._sensor_data.get("zone_id")

        # For water circuits (zone 5, 6), only return target temperature if OTC type is FIX
        if zone_id in [5, 6]:  # Water circuits (C1_WATER, C2_WATER)
            # Get installation devices data to check OTC type
            coordinator = self.coordinator
            installation_devices_data = coordinator.get_installation_devices_data()

            if installation_devices_data:
                cloud_api = self.entry.runtime_data.api
                # the same mode as the one the setpoint is written for
                mode = self._running_mode()

                # Determine circuit number from zone_id
                circuit = 1 if zone_id == 5 else 2

                # Check if fixed temperature is editable (OTC type is FIX)
                is_editable = cloud_api.is_fixed_water_temperature_editable(circuit, mode, installation_devices_data, self._sensor_data.get("parent_id"))

                if not is_editable:
                    return None

        return self._sensor_data["setting_temperature"]

    # Home Assistant < 2026.11 only reads the non-native names
    current_temperature = native_current_temperature
    target_temperature = native_target_temperature

    @property
    def min_temp(self):
        """Return the minimum temperature based on current mode and API data."""
        limits = self._calculate_temperature_limits()
        return limits[0]

    @property
    def max_temp(self):
        """Return the maximum temperature based on current mode and API data."""
        if self._sensor_data is None:
            return HEATING_MAX_TEMPERATURE

        # Check for user override first
        max_temp_override = self.entry.data.get(CONF_MAX_TEMP_OVERRIDE)
        if max_temp_override is not None:
            return max_temp_override

        limits = self._calculate_temperature_limits()
        return limits[1]

    @property
    def unique_id(self) -> str:
        """Return unique id."""
        return f"{DOMAIN}-climate-{self._zone_key}"

    @property
    def device_info(self) -> DeviceInfo:
        """Return device information."""
        device_name = self._sensor_data.get("device_name", "Unknown Device")
        room_name = self._sensor_data.get("room_name", "Unknown Room")
        device_id = self._sensor_data.get("device_id")

        # Handle both data structures:
        # 1. Device-specific dict (initial): _common_data = {"name": "...", "firmware": "..."}
        # 2. Full common_data dict (after update): _common_data = {"device_status": {...}}
        if "device_status" in self._common_data:
            # After update: nested structure
            device_status = self._common_data.get("device_status", {}).get(device_id, {})
            device_name_from_status = device_status.get("name", "Unknown")
            firmware = device_status.get("firmware")
        else:
            # Initial state: direct access
            device_name_from_status = self._common_data.get("name", "Unknown")
            firmware = self._common_data.get("firmware")

        return DeviceInfo(
            name=f"{device_name}-{room_name}",
            manufacturer="Hitachi",
            model=f"{device_name_from_status} Remote Controller",
            sw_version=firmware_version(firmware),
            identifiers={(DOMAIN, zone_device_identifier(self._sensor_data))},
        )

    @property
    def hvac_action(self):
        """Return what the zone is doing right now.

        Follows the unit's operation status, as the CSNet web app does: the
        zone is heating (or cooling) while the unit reports "Heating (Cooling)
        Thermostat On" and the zone's circuit has demand. A unit on a heating
        curve keeps heating with the room at or above its setpoint, so the
        room temperature does not say whether it runs. Units that do not
        report an operation status keep the setpoint/room comparison.
        """
        if self._sensor_data is None:
            return HVACAction.IDLE
        if self._sensor_data.get("on_off") != 1:
            return HVACAction.OFF

        if self.is_heating():
            return HVACAction.HEATING
        if self.is_cooling():
            return HVACAction.COOLING
        return HVACAction.IDLE

    @property
    def extra_state_attributes(self):
        """Return additional attributes from elements API."""
        if self._sensor_data is None:
            return {}

        # Decode operation_status to human-readable format
        operation_status = self._sensor_data.get("operation_status")
        operation_status_text = OPERATION_STATUS_MAP.get(operation_status, f"Unknown ({operation_status})")

        attrs = {
            "real_mode": self._sensor_data.get("real_mode"),
            # True when the circuit is switched off in the mode the unit runs in
            "deactivated_in_current_mode": self._sensor_data.get("deactivated_in_current_mode"),
            "operation_status": operation_status,
            "operation_status_text": operation_status_text,
            "timer_running": self._sensor_data.get("timer_running"),
            "alarm_code": self._sensor_data.get("alarm_code"),
            "c1_demand": self._sensor_data.get("c1_demand"),
            "c2_demand": self._sensor_data.get("c2_demand"),
            "doingBoost": self._sensor_data.get("doingBoost"),
            "silent_mode": self._sensor_data.get("silent_mode"),
            "fan_coil_model": self._fan_model,
        }

        # Get installation devices data (used by both fan coil and OTC)
        coordinator = self.coordinator
        installation_devices_data = coordinator.get_installation_devices_data()

        # Add fan speed information for fan coil systems
        if self._is_fan_coil:
            attrs["is_fan_coil_compatible"] = True
            attrs["fan1_speed"] = self._sensor_data.get("fan1_speed")
            attrs["fan2_speed"] = self._sensor_data.get("fan2_speed")

            # Add fan control availability info
            cloud_api = self.entry.runtime_data.api
            mode = self._sensor_data.get("mode", 1)

            attrs["fan1_control_available"] = cloud_api.get_fan_control_availability(1, mode, installation_devices_data, self._sensor_data.get("parent_id"))
            attrs["fan2_control_available"] = cloud_api.get_fan_control_availability(2, mode, installation_devices_data, self._sensor_data.get("parent_id"))
        else:
            attrs["is_fan_coil_compatible"] = False

        # Add OTC (Outdoor Temperature Compensation) information
        if installation_devices_data:
            heating_status = extract_heating_status(installation_devices_data, self._sensor_data.get("parent_id")) or {}
            zone_id = self._sensor_data.get("zone_id")

            # Determine which circuit this zone belongs to
            circuit = None
            if zone_id in [1, 5]:  # Zone 1 or C1 Water use circuit 1
                circuit = 1
            elif zone_id in [2, 6]:  # Zone 2 or C2 Water use circuit 2
                circuit = 2

            if circuit:
                # Get OTC types for this circuit
                otc_heat_key = f"otcTypeHeatC{circuit}"
                otc_cool_key = f"otcTypeCoolC{circuit}"

                otc_heat_type = heating_status.get(otc_heat_key)
                otc_cool_type = heating_status.get(otc_cool_key)

                if otc_heat_type is not None:
                    attrs["otc_heating_type"] = otc_heat_type
                    attrs["otc_heating_type_name"] = OTC_HEATING_TYPE_NAMES.get(otc_heat_type, f"Unknown ({otc_heat_type})")

                if otc_cool_type is not None:
                    attrs["otc_cooling_type"] = otc_cool_type
                    attrs["otc_cooling_type_name"] = OTC_COOLING_TYPE_NAMES.get(otc_cool_type, f"Unknown ({otc_cool_type})")

        return attrs

    def _running_mode(self):
        """Return the mode the unit works in: in auto, heating or cooling as the unit reports it.

        A water circuit has one fixed temperature for heating and one for
        cooling. Like the CSNet web app, the one of the running mode is used.
        """
        mode = self._sensor_data.get("mode", 1)
        if mode == 2 and self._sensor_data.get("real_mode") in (0, 1):
            return self._sensor_data.get("real_mode")
        return mode

    async def async_set_temperature(self, **kwargs):
        """Set the target temperature for a room."""
        temperature = kwargs.get("temperature")
        zone_id = self._sensor_data.get("zone_id")
        mode = self._running_mode()

        # For water circuits (zone 5, 6), only allow temperature changes if OTC type is FIX
        if zone_id in [5, 6]:  # Water circuits (C1_WATER, C2_WATER)
            # Get installation devices data to check OTC type
            coordinator = self.coordinator
            installation_devices_data = coordinator.get_installation_devices_data()

            if installation_devices_data:
                cloud_api = self.entry.runtime_data.api

                # Determine circuit number from zone_id
                circuit = 1 if zone_id == 5 else 2

                # Check if fixed temperature is editable (OTC type is FIX)
                is_editable = cloud_api.is_fixed_water_temperature_editable(circuit, mode, installation_devices_data, self._sensor_data.get("parent_id"))

                if not is_editable:
                    _LOGGER.warning(
                        "Cannot set temperature for water circuit %d: OTC type is not FIX. " "Use the fixed water temperature number entity instead.",
                        circuit,
                    )
                    return

        cloud_api = self.entry.runtime_data.api
        response = await cloud_api.async_set_temperature(
            zone_id,
            self._sensor_data["parent_id"],
            mode,
            temperature=temperature,
        )
        if response:
            self._sensor_data["setting_temperature"] = temperature
            self.async_write_ha_state()
            # For water circuits (zone 5, 6), read the fixed temperature back
            # once the server has processed the change
            if zone_id in [5, 6]:
                self.coordinator.async_schedule_refresh_after_write()

    async def async_set_hvac_mode(self, hvac_mode: HVACMode):
        """Set new target hvac mode."""
        cloud_api = self.entry.runtime_data.api
        response = await cloud_api.async_set_hvac_mode(self._sensor_data["zone_id"], self._sensor_data["parent_id"], hvac_mode)
        if response:
            # Show the change now; the next poll confirms it
            if hvac_mode == HVACMode.OFF:
                self._sensor_data["on_off"] = 0
            else:
                self._sensor_data["on_off"] = 1
                self._sensor_data["mode"] = {HVACMode.COOL: 0, HVACMode.HEAT: 1, HVACMode.HEAT_COOL: 2}.get(hvac_mode, self._sensor_data.get("mode"))
            self.async_write_ha_state()

    async def async_turn_on(self) -> None:
        """Turn the climate device on (preserve current mode if possible)."""
        desired_mode = self.hvac_mode
        if desired_mode == HVACMode.OFF:
            # fallback to last known mode or HEAT
            mode = self._sensor_data.get("mode")
            if mode == 0:
                desired_mode = HVACMode.COOL
            elif mode == 1:
                desired_mode = HVACMode.HEAT
            elif mode == 2:
                desired_mode = HVACMode.HEAT_COOL
            else:
                desired_mode = HVACMode.HEAT
        await self.async_set_hvac_mode(desired_mode)

    async def async_turn_off(self) -> None:
        """Turn the climate device off."""
        await self.async_set_hvac_mode(HVACMode.OFF)

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        """Set new preset mode."""
        cloud_api = self.entry.runtime_data.api
        response = await cloud_api.set_preset_modes(
            self._sensor_data["zone_id"],
            self._sensor_data["parent_id"],
            preset_mode,
            current_mode=self._sensor_data.get("mode"),
            on_off=self._sensor_data.get("on_off"),
        )
        if response:
            # ecocomfort: 0 = Eco, 1 = Comfort
            self._sensor_data["ecocomfort"] = 0 if preset_mode == "eco" else 1
            self.async_write_ha_state()

    async def async_set_fan_mode(self, fan_mode: str) -> None:
        """Set new fan mode (fan speed for fan coil, silent mode otherwise)."""
        cloud_api = self.entry.runtime_data.api

        if self._is_fan_coil:
            # For fan coil systems, set the fan speed
            if fan_mode not in self._fan_speed_map:
                _LOGGER.warning("Invalid fan mode %s for fan coil system", fan_mode)
                return

            fan_speed = self._fan_speed_map[fan_mode]

            circuit = self._fan_circuit()

            # Check if fan control is available for this circuit
            coordinator = self.coordinator
            installation_devices_data = coordinator.get_installation_devices_data()
            mode = self._sensor_data.get("mode", 1)
            # Skip the API check if the user has selected Legacy
            check_availability = self._fan_model != FAN_COIL_MODEL_LEGACY

            if check_availability and not cloud_api.get_fan_control_availability(circuit, mode, installation_devices_data, self._sensor_data.get("parent_id")):
                _LOGGER.warning("Fan control not available for circuit %s in mode %s", circuit, mode)
                return

            response = await cloud_api.async_set_fan_speed(
                self._sensor_data["zone_id"],
                self._sensor_data["parent_id"],
                fan_speed,
                circuit,
            )
            if response:
                self._assumed_fan_mode = fan_mode
                # Optimistically update the sensor data
                fan_speed_key = f"fan{circuit}_speed"
                self._sensor_data[fan_speed_key] = fan_speed
                self.async_write_ha_state()
        else:
            # For non-fan coil systems, set silent mode. Only on units that
            # have one: the order is a real one for the unit, and the CSNet web
            # app does not offer it elsewhere.
            if not cloud_api.has_silent_mode(self.coordinator.get_installation_devices_data(), self._sensor_data.get("parent_id")):
                raise HomeAssistantError("This unit does not report a silent mode, so the order was not sent")
            silent_mode = fan_mode == FAN_ON
            response = await cloud_api.async_set_silent_mode(
                self._sensor_data["zone_id"],
                self._sensor_data["parent_id"],
                silent_mode,
            )
            if response:
                self._assumed_fan_mode = fan_mode
                # Optimistically update the sensor data
                self._sensor_data["silent_mode"] = 1 if silent_mode else 0
                self.async_write_ha_state()

    def _temperatures(self):
        """Return (setpoint, room temperature), or None when either is missing."""
        setting = self._sensor_data.get("setting_temperature")
        current = self._sensor_data.get("current_temperature")
        if not isinstance(setting, (int, float)) or not isinstance(current, (int, float)):
            return None
        return setting, current

    def _circuit_running(self, thermo_on_status):
        """Return whether the unit runs this zone's circuit, or None when it does not say.

        None means the unit reports no operation status: the caller falls back
        to comparing setpoint and room temperature.
        """
        status = self._sensor_data.get("operation_status")
        if not isinstance(status, int):
            return None
        if self._sensor_data.get("on_off") != 1 or status != thermo_on_status:
            return False
        demand_key = "c1_demand" if self._sensor_data.get("zone_id") in (1, 5) else "c2_demand"
        return self._sensor_data.get(demand_key) is not False

    def is_heating(self):
        """Return true if the unit is heating this zone."""
        if self._sensor_data is None:
            return False
        running = self._circuit_running(OPST_HEAT_T_ON)
        if running is not None:
            return running
        temperatures = self._temperatures()
        if temperatures is None:
            return False
        return self._sensor_data.get("on_off") == 1 and self._sensor_data.get("mode") == 1 and temperatures[0] > temperatures[1]

    def is_cooling(self):
        """Return true if the unit is cooling this zone."""
        if self._sensor_data is None:
            return False
        running = self._circuit_running(OPST_COOL_T_ON)
        if running is not None:
            return running
        temperatures = self._temperatures()
        if temperatures is None:
            return False
        return self._sensor_data.get("on_off") == 1 and self._sensor_data.get("mode") == 0 and temperatures[0] < temperatures[1]

    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        _LOGGER.debug("Updating CSNet Home data for %s", self._attr_name)

        self._sensor_data = self.coordinator.get_sensor_data_by_id(*self._zone_ids)
        if self._sensor_data is None:
            _LOGGER.warning(
                "No sensor data found for zone %s (%s) after coordinator refresh",
                self._zone_key,
                self._attr_name,
            )
            return
        # Follow renames made in CSNet Manager
        self._attr_name = self._sensor_data.get("room_name", self._attr_name)

        # Obtain real state from API
        api_fan_mode = self._get_fan_mode_from_data()

        # Save current speed for Legacy Control
        if self._is_fan_coil and self._fan_model == FAN_COIL_MODEL_LEGACY and api_fan_mode == "auto" and self._assumed_fan_mode not in ["auto", None]:
            # Preserve the cached assumed fan mode
            pass
        else:
            self._assumed_fan_mode = api_fan_mode

        self._common_data = self.coordinator.get_common_data()
        self._update_capabilities()
        # reset cached limits after data refresh
        self._cached_limits = None
        self.async_write_ha_state()

    def _normalize_temperature_limit(self, value: float | int | None) -> float | None:
        """Convert raw API limit values to Celsius and validate."""
        if value is None:
            return None

        try:
            val = float(value)
        except (TypeError, ValueError):
            return None

        # Filter out invalid or sentinel values
        if val <= 0:
            return None

        # Air circuit values are tenths of °C (e.g. 190 => 19.0)
        if val > 200:
            val = round(val / 10, 1)

        return val

    def _calculate_temperature_limits(self) -> tuple[float, float]:
        """Compute sanitized temperature limits with sensible fallbacks."""
        if self._cached_limits is not None:
            return self._cached_limits

        if self._sensor_data is None:
            self._cached_limits = (HEATING_MIN_TEMPERATURE, HEATING_MAX_TEMPERATURE)
            return self._cached_limits

        zone_id = self._sensor_data.get("zone_id")
        # In auto the limits are those of what the unit is doing right now
        mode = self._running_mode()
        is_cooling = mode == 0

        if zone_id in [5, 6]:
            if is_cooling:
                default_min = WATER_CIRCUIT_MIN_COOL
                default_max = WATER_CIRCUIT_MAX_COOL
            else:
                default_min = WATER_CIRCUIT_MIN_HEAT
                default_max = WATER_CIRCUIT_MAX_HEAT
        else:
            default_min = HEATING_MIN_TEMPERATURE
            default_max = HEATING_MAX_TEMPERATURE

        min_limit = default_min
        max_limit = default_max

        coordinator = self.coordinator
        installation_devices_data = coordinator.get_installation_devices_data()

        if installation_devices_data:
            cloud_api = self.entry.runtime_data.api
            raw_min, raw_max = cloud_api.get_temperature_limits(zone_id, mode, installation_devices_data, self._sensor_data.get("parent_id"))

            normalized_min = self._normalize_temperature_limit(raw_min)
            normalized_max = self._normalize_temperature_limit(raw_max)

            if normalized_min is not None:
                min_limit = normalized_min
            if normalized_max is not None:
                max_limit = normalized_max

        # Ensure limits remain logical
        if min_limit >= max_limit:
            min_limit = default_min
            max_limit = default_max

        self._cached_limits = (min_limit, max_limit)
        return self._cached_limits
