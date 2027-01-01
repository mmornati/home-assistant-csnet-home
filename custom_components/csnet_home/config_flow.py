"""Config flow for CSNet Home configuration when installing the module via the interface."""

import logging

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_PASSWORD, CONF_SCAN_INTERVAL, CONF_USERNAME
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.selector import (
    EntitySelector,
    EntitySelectorConfig,
    NumberSelector,
    NumberSelectorConfig,
    NumberSelectorMode,
    SelectSelector,
    SelectSelectorConfig,
    SelectSelectorMode,
    TextSelector,
    TextSelectorConfig,
    TextSelectorType,
)

from .const import (
    CARD_LANGUAGES,
    CONF_ALWAYS_OFFER_DHW_BOOST,
    CONF_CARD_LANGUAGE,
    CONF_ENABLE_ALARM_NOTIFICATIONS,
    CONF_ENERGY_METER,
    CONF_ENERGY_METER_POWER,
    CONF_FAN_COIL_MODEL,
    CONF_FILTERED_ALARM_CODES,
    CONF_HEAT_SOURCE,
    CONF_LANGUAGE,
    CONF_MAX_TEMP_OVERRIDE,
    CONF_POWER_SUPPLY,
    CONF_UNIT_POWER_SUPPLY,
    CONF_USER_AGENT,
    DEFAULT_ALWAYS_OFFER_DHW_BOOST,
    DEFAULT_CARD_LANGUAGE,
    DEFAULT_ENABLE_ALARM_NOTIFICATIONS,
    DEFAULT_FAN_COIL_MODEL,
    DEFAULT_FILTERED_ALARM_CODES,
    DEFAULT_HEAT_SOURCE,
    DEFAULT_LANGUAGE,
    DEFAULT_POWER_SUPPLY,
    DEFAULT_SCAN_INTERVAL,
    DEFAULT_USER_AGENT,
    DOMAIN,
    FAN_COIL_MODEL_LEGACY,
    FAN_COIL_MODEL_STANDARD,
    HEAT_SOURCES,
    LANGUAGE_FILES,
    MIN_SCAN_INTERVAL,
    POWER_SUPPLY_OPTIONS,
)
from .energy_meter import looped_meter_fields

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL_SCHEMA = vol.All(vol.Coerce(int), vol.Range(min=MIN_SCAN_INTERVAL))
# Masked in the browser, and never pre-filled: the stored password is not sent to the frontend
# Any energy sensor, from any integration but this one (checked when the form is sent): the integration only reads its state
ENERGY_METER_SELECTOR = EntitySelector(EntitySelectorConfig(domain="sensor", device_class="energy"))
# Any power sensor too: a three-phase total, or a helper that adds up the phases
ENERGY_METER_POWER_SELECTOR = EntitySelector(EntitySelectorConfig(domain="sensor", device_class="power"))
HEAT_SOURCE_SELECTOR = SelectSelector(SelectSelectorConfig(options=HEAT_SOURCES, mode=SelectSelectorMode.DROPDOWN, translation_key=CONF_HEAT_SOURCE))
CARD_LANGUAGE_SELECTOR = SelectSelector(SelectSelectorConfig(options=CARD_LANGUAGES, mode=SelectSelectorMode.DROPDOWN, translation_key=CONF_CARD_LANGUAGE))
PASSWORD_SELECTOR = TextSelector(TextSelectorConfig(type=TextSelectorType.PASSWORD, autocomplete="current-password"))


def _settings_schema(current: dict) -> dict:
    """Return the form fields other than the credentials, pre-filled from the current settings."""
    max_temp_key = vol.Optional(CONF_MAX_TEMP_OVERRIDE)
    if current.get(CONF_MAX_TEMP_OVERRIDE) is not None:
        # a suggestion, not a default: emptying the field removes the override
        max_temp_key = vol.Optional(CONF_MAX_TEMP_OVERRIDE, description={"suggested_value": current[CONF_MAX_TEMP_OVERRIDE]})
    energy_meter_key = vol.Optional(CONF_ENERGY_METER)
    if current.get(CONF_ENERGY_METER):
        energy_meter_key = vol.Optional(CONF_ENERGY_METER, description={"suggested_value": current[CONF_ENERGY_METER]})
    energy_meter_power_key = vol.Optional(CONF_ENERGY_METER_POWER)
    if current.get(CONF_ENERGY_METER_POWER):
        energy_meter_power_key = vol.Optional(CONF_ENERGY_METER_POWER, description={"suggested_value": current[CONF_ENERGY_METER_POWER]})
    return {
        vol.Optional(
            CONF_SCAN_INTERVAL,
            default=max(current.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL), MIN_SCAN_INTERVAL),
        ): SCAN_INTERVAL_SCHEMA,
        vol.Optional(CONF_LANGUAGE, default=current.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)): vol.In(list(LANGUAGE_FILES)),
        vol.Optional(CONF_CARD_LANGUAGE, default=current.get(CONF_CARD_LANGUAGE, DEFAULT_CARD_LANGUAGE)): CARD_LANGUAGE_SELECTOR,
        max_temp_key: vol.All(vol.Coerce(int), vol.Range(min=8, max=80)),
        vol.Optional(CONF_FAN_COIL_MODEL, default=current.get(CONF_FAN_COIL_MODEL, DEFAULT_FAN_COIL_MODEL)): vol.In(
            [FAN_COIL_MODEL_STANDARD, FAN_COIL_MODEL_LEGACY]
        ),
        vol.Optional(
            CONF_ALWAYS_OFFER_DHW_BOOST,
            default=current.get(CONF_ALWAYS_OFFER_DHW_BOOST, DEFAULT_ALWAYS_OFFER_DHW_BOOST),
        ): bool,
        vol.Optional(
            CONF_ENABLE_ALARM_NOTIFICATIONS,
            default=current.get(CONF_ENABLE_ALARM_NOTIFICATIONS, DEFAULT_ENABLE_ALARM_NOTIFICATIONS),
        ): bool,
        # a suggestion, not a default: emptying the field means "notify every code"
        vol.Optional(
            CONF_FILTERED_ALARM_CODES,
            description={"suggested_value": current.get(CONF_FILTERED_ALARM_CODES, DEFAULT_FILTERED_ALARM_CODES)},
        ): str,
        vol.Optional(CONF_POWER_SUPPLY, default=current.get(CONF_POWER_SUPPLY, DEFAULT_POWER_SUPPLY)): vol.In(POWER_SUPPLY_OPTIONS),
        # optional, and a suggestion so it can be emptied again
        energy_meter_key: ENERGY_METER_SELECTOR,
        energy_meter_power_key: ENERGY_METER_POWER_SELECTOR,
        vol.Optional(CONF_HEAT_SOURCE, default=current.get(CONF_HEAT_SOURCE, DEFAULT_HEAT_SOURCE)): HEAT_SOURCE_SELECTOR,
        # a suggestion, not a default: emptying the field goes back to the default
        vol.Optional(CONF_USER_AGENT, description={"suggested_value": current.get(CONF_USER_AGENT) or DEFAULT_USER_AGENT}): str,
    }


def _settings_from_input(user_input: dict) -> dict:
    """Return the settings to store from a submitted form."""
    return {
        CONF_SCAN_INTERVAL: user_input[CONF_SCAN_INTERVAL],
        CONF_LANGUAGE: user_input.get(CONF_LANGUAGE, DEFAULT_LANGUAGE),
        CONF_CARD_LANGUAGE: user_input.get(CONF_CARD_LANGUAGE, DEFAULT_CARD_LANGUAGE),
        CONF_MAX_TEMP_OVERRIDE: user_input.get(CONF_MAX_TEMP_OVERRIDE),
        CONF_FAN_COIL_MODEL: user_input.get(CONF_FAN_COIL_MODEL, DEFAULT_FAN_COIL_MODEL),
        CONF_ALWAYS_OFFER_DHW_BOOST: user_input.get(CONF_ALWAYS_OFFER_DHW_BOOST, DEFAULT_ALWAYS_OFFER_DHW_BOOST),
        CONF_ENABLE_ALARM_NOTIFICATIONS: user_input.get(CONF_ENABLE_ALARM_NOTIFICATIONS, DEFAULT_ENABLE_ALARM_NOTIFICATIONS),
        # the frontend leaves an emptied field out of what it sends
        CONF_FILTERED_ALARM_CODES: user_input.get(CONF_FILTERED_ALARM_CODES, ""),
        CONF_POWER_SUPPLY: user_input.get(CONF_POWER_SUPPLY, DEFAULT_POWER_SUPPLY),
        # any energy sensor of Home Assistant that measures the heat pump; none by default
        CONF_ENERGY_METER: user_input.get(CONF_ENERGY_METER) or None,
        # its power sensor; none means the one found on the meter's device
        CONF_ENERGY_METER_POWER: user_input.get(CONF_ENERGY_METER_POWER) or None,
        CONF_HEAT_SOURCE: user_input.get(CONF_HEAT_SOURCE, DEFAULT_HEAT_SOURCE),
        CONF_USER_AGENT: _user_agent(user_input),
    }


def _user_agent(user_input: dict) -> str | None:
    """Return the User-Agent to store: None for an empty field or the default, so the default can change with a release."""
    value = (user_input.get(CONF_USER_AGENT) or "").strip()
    return value if value and value != DEFAULT_USER_AGENT else None


def _settings_errors(hass: HomeAssistant, user_input: dict) -> dict[str, str]:
    """Return the errors in the submitted settings, by field."""
    codes = user_input.get(CONF_FILTERED_ALARM_CODES) or ""
    try:
        for code in codes.split(","):
            if code.strip():
                int(code.strip())
    except ValueError:
        return {CONF_FILTERED_ALARM_CODES: "invalid_alarm_codes"}
    user_agent = user_input.get(CONF_USER_AGENT) or ""
    # one line of printable ASCII: anything else is not a valid header value
    if len(user_agent) > 256 or not all(" " <= char <= "~" for char in user_agent):
        return {CONF_USER_AGENT: "invalid_user_agent"}
    # a metered power next to an estimated energy would not add up
    if user_input.get(CONF_ENERGY_METER_POWER) and not user_input.get(CONF_ENERGY_METER):
        return {CONF_ENERGY_METER_POWER: "power_without_meter"}
    # a meter fed by the integration would have it read back its own figures (#328)
    return {field: "meter_from_integration" for field in looped_meter_fields(hass, user_input)}


class CsnetHomeConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for CSNet Home."""

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Return the options flow: the heating curves of the circuits, and the recalculation of past COPs."""
        return CsnetHomeOptionsFlow()

    async def async_step_user(self, user_input=None):
        """Handle user input for login credentials."""
        errors = {}

        if user_input is not None:
            errors = _settings_errors(self.hass, user_input)
            if not errors:
                # Validate credentials before creating entry
                errors = await self._validate_credentials(user_input[CONF_USERNAME], user_input[CONF_PASSWORD], _user_agent(user_input)) or {}

            if not errors:
                return self.async_create_entry(
                    title="CSNet Home",
                    data={
                        CONF_USERNAME: user_input[CONF_USERNAME],
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                        **_settings_from_input(user_input),
                    },
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_USERNAME): str,
                vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
                **_settings_schema({}),
            }
        )
        return self.async_show_form(
            step_id="user",
            # keep what was typed when the form comes back with an error, except the password
            data_schema=self.add_suggested_values_to_schema(schema, {k: v for k, v in (user_input or {}).items() if k != CONF_PASSWORD}),
            errors=errors,
        )

    async def _validate_credentials(self, username: str, password: str, user_agent: str | None = None) -> dict[str, str] | None:
        """Validate credentials with the CSNet API.

        Args:
            username: CSNet username
            password: CSNet password
            user_agent: User-Agent to sign in with, None for the default

        Returns:
            dict with error key if validation failed, None if successful
        """
        from .api import CSNetHomeAPI

        _LOGGER.debug("Config flow: Validating credentials")
        try:
            # Validate credentials using the API
            # the default call stays as it was; a custom User-Agent is tried at sign-in
            extra = {"user_agent": user_agent} if user_agent else {}
            is_valid = await CSNetHomeAPI.async_validate_credentials(self.hass, username, password, **extra)

            if not is_valid:
                _LOGGER.warning("Config flow: Credential validation returned False")
                return {"base": "invalid_auth"}

            _LOGGER.info("Config flow: Credentials validated successfully")
            return None  # No errors

        except Exception as e:
            _LOGGER.error("Config flow: Error during credential validation: %s", e, exc_info=True)
            return {"base": "cannot_connect"}

    async def async_step_reconfigure(self, user_input=None):
        """Handle reconfiguration of the integration."""
        reconfigure_entry = self._get_reconfigure_entry()
        current = reconfigure_entry.data
        errors = {}

        if user_input is not None:
            username = user_input[CONF_USERNAME]
            # an empty password field keeps the stored password
            password = user_input.get(CONF_PASSWORD) or current.get(CONF_PASSWORD)

            errors = _settings_errors(self.hass, user_input)
            credentials_changed = username != current.get(CONF_USERNAME) or password != current.get(CONF_PASSWORD)
            if not errors and credentials_changed:
                # Unchanged credentials are in use already: no extra login for a settings change
                errors = await self._validate_credentials(username, password, _user_agent(user_input)) or {}

            if not errors:
                # Update the config entry with new values and reload
                return self.async_update_reload_and_abort(
                    reconfigure_entry,
                    data_updates={
                        CONF_USERNAME: username,
                        CONF_PASSWORD: password,
                        **_settings_from_input(user_input),
                    },
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_USERNAME, default=current.get(CONF_USERNAME)): str,
                vol.Optional(CONF_PASSWORD): PASSWORD_SELECTOR,
                **_settings_schema(current),
            }
        )
        if user_input is not None:
            # back with an error: keep what was typed, except the password
            schema = self.add_suggested_values_to_schema(schema, {k: v for k, v in user_input.items() if k != CONF_PASSWORD})
        return self.async_show_form(step_id="reconfigure", data_schema=schema, errors=errors)

    async def async_step_reauth(self, entry_data):
        """Handle reauthentication when credentials are invalid."""
        return await self.async_step_reauth_confirm()

    async def async_step_reauth_confirm(self, user_input=None):
        """Handle reauthentication confirmation."""
        errors = {}
        reauth_entry = self._get_reauth_entry()

        if user_input is not None:
            # Validate new credentials
            errors = await self._validate_credentials(user_input[CONF_USERNAME], user_input[CONF_PASSWORD]) or {}

            if not errors:
                # Update credentials and reload (no update listener: the flow
                # owns the reload, as Home Assistant requires from 2026.12)
                return self.async_update_reload_and_abort(
                    reauth_entry,
                    data_updates={
                        CONF_USERNAME: user_input[CONF_USERNAME],
                        CONF_PASSWORD: user_input[CONF_PASSWORD],
                    },
                    reason="reauth_successful",
                )

        # Show form with current username pre-filled
        return self.async_show_form(
            step_id="reauth_confirm",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_USERNAME, default=reauth_entry.data.get(CONF_USERNAME, "")): str,
                    vol.Required(CONF_PASSWORD): PASSWORD_SELECTOR,
                }
            ),
            errors=errors,
        )


def _number_selector(value_range: tuple[float, float], step: float, unit: str | None = "°C") -> NumberSelector:
    config = NumberSelectorConfig(min=value_range[0], max=value_range[1], step=step, mode=NumberSelectorMode.BOX)
    if unit:
        config["unit_of_measurement"] = unit
    return NumberSelector(config)


def _curve_field_selectors() -> dict:
    """Return the selector of each heating curve field."""
    # imported here: the curve module is only needed by the options flow
    from .heating_curve import (  # pylint: disable=import-outside-toplevel
        AMBIENT_RANGE,
        GRADIENT,
        GRADIENT_RANGE,
        HIGH_AMBIENT,
        LOW_AMBIENT,
        VERTEX_OFFSET,
        VERTEX_OFFSET_RANGE,
        WATER_AT_HIGH_AMBIENT,
        WATER_AT_LOW_AMBIENT,
        WATER_RANGE,
    )

    return {
        LOW_AMBIENT: _number_selector(AMBIENT_RANGE, 1),
        WATER_AT_LOW_AMBIENT: _number_selector(WATER_RANGE, 1),
        HIGH_AMBIENT: _number_selector(AMBIENT_RANGE, 1),
        WATER_AT_HIGH_AMBIENT: _number_selector(WATER_RANGE, 1),
        GRADIENT: _number_selector(GRADIENT_RANGE, 0.1, None),
        VERTEX_OFFSET: _number_selector(VERTEX_OFFSET_RANGE, 1),
    }


def _curve_errors(user_input: dict, circuits: dict[int, int]) -> dict[str, str]:
    """Return the errors in the submitted curves, by field: a curve is complete or empty."""
    from .const import OTC_HEATING_TYPE_POINTS  # pylint: disable=import-outside-toplevel
    from .heating_curve import FIELDS_BY_TYPE, HIGH_AMBIENT, LOW_AMBIENT, option_key  # pylint: disable=import-outside-toplevel

    errors = {}
    for circuit, curve_type in circuits.items():
        keys = [option_key(circuit, field) for field in FIELDS_BY_TYPE[curve_type]]
        missing = [key for key in keys if user_input.get(key) is None]
        if missing and len(missing) < len(keys):
            errors[missing[0]] = "incomplete_curve"
        elif not missing and curve_type == OTC_HEATING_TYPE_POINTS:
            low, high = user_input[option_key(circuit, LOW_AMBIENT)], user_input[option_key(circuit, HIGH_AMBIENT)]
            if low >= high:
                errors[option_key(circuit, HIGH_AMBIENT)] = "high_ambient_not_above_low"
    return errors


# Home Assistant 2025.8 and later reload the entry when the options change; older ones need a manual reload
_OptionsFlowBase = getattr(config_entries, "OptionsFlowWithReload", config_entries.OptionsFlow)


class CsnetHomeOptionsFlow(_OptionsFlowBase):
    """Let the user copy the installer's heating curves, which CSNet does not report, and recalculate past COPs.

    Nothing entered here is sent to the unit: the curves only feed the heating
    curve sensors, and the recalculation only rewrites Home Assistant's
    statistics of the COP sensors, after showing what it would write.
    """

    # the recalculation shown to the user, written as it was shown once confirmed
    _plan = None
    _preview = ""

    async def async_step_init(self, user_input=None):
        """Offer the heating curves and the recalculation of past COPs (and putting them back, after one)."""
        from .cop_history import async_backup_hours  # pylint: disable=import-outside-toplevel

        options = ["heating_curves", "monitoring", "recalculate_cop"]
        if self._other_units():
            options.insert(2, "unit_power_supply")
        if await async_backup_hours(self.hass, self.config_entry):
            options.append("restore_cop")
        return self.async_show_menu(step_id="init", menu_options=options)

    def _other_units(self) -> list:
        """Return the units of the account other than the main one, empty while the integration is not loaded."""
        from .units import is_other_unit, unit_views  # pylint: disable=import-outside-toplevel

        coordinator = getattr(getattr(self.config_entry, "runtime_data", None), "coordinator", None)
        return [] if coordinator is None else [unit for unit in unit_views(coordinator) if is_other_unit(unit)]

    async def async_step_unit_power_supply(self, user_input=None):
        """Ask how the outdoor units other than the main one are powered: each can differ."""
        units = self._other_units()
        if not units:
            return self.async_abort(reason="not_loaded")
        current = dict(self.config_entry.options)
        stored = current.get(CONF_UNIT_POWER_SUPPLY)
        supplies = dict(stored) if isinstance(stored, dict) else {}
        if user_input is not None:
            # the fields are named like the units: nothing else tells them apart in the form
            supplies.update({unit.indoor_id: user_input[unit.name] for unit in units if unit.name in user_input})
            return self.async_create_entry(data={**current, CONF_UNIT_POWER_SUPPLY: supplies})
        selector = SelectSelector(SelectSelectorConfig(options=POWER_SUPPLY_OPTIONS, translation_key="power_supply", mode=SelectSelectorMode.DROPDOWN))
        fields = {vol.Required(unit.name, default=supplies.get(unit.indoor_id, DEFAULT_POWER_SUPPLY)): selector for unit in units}
        return self.async_show_form(step_id="unit_power_supply", data_schema=vol.Schema(fields), description_placeholders={"main": self._main_unit_name()})

    def _main_unit_name(self) -> str:
        from .units import main_unit  # pylint: disable=import-outside-toplevel

        return getattr(main_unit(self.config_entry.runtime_data.coordinator), "name", "")

    async def async_step_monitoring(self, user_input=None):
        """Ask for the thresholds of the heat pump monitoring; an emptied field goes back to its default."""
        from .health import (  # pylint: disable=import-outside-toplevel
            CONF_FLOW_MIN,
            CONF_PRESSURE_DROP,
            CONF_PRESSURE_MAX,
            CONF_PRESSURE_MIN,
            CONF_STARTS_PER_HOUR,
            HealthSettings,
        )

        selectors = {
            CONF_PRESSURE_MIN: _number_selector((0.1, 3), 0.05, "bar"),
            CONF_PRESSURE_MAX: _number_selector((1, 4), 0.05, "bar"),
            CONF_PRESSURE_DROP: _number_selector((0.05, 2), 0.05, "bar"),
            CONF_FLOW_MIN: _number_selector((0, 5), 0.1, "m³/h"),
            CONF_STARTS_PER_HOUR: _number_selector((1, 60), 1, None),
        }
        current = dict(self.config_entry.options)
        errors = {}
        if user_input is not None:
            low, high = user_input.get(CONF_PRESSURE_MIN), user_input.get(CONF_PRESSURE_MAX)
            defaults = HealthSettings()
            if (defaults.pressure_min if low is None else low) >= (defaults.pressure_max if high is None else high):
                errors[CONF_PRESSURE_MAX] = "pressure_max_not_above_min"
            else:
                options = dict(current)
                for key in selectors:
                    # the frontend leaves an emptied field out of what it sends
                    if user_input.get(key) is None:
                        options.pop(key, None)
                    else:
                        options[key] = float(user_input[key])
                return self.async_create_entry(data=options)

        settings = HealthSettings.from_options(current)
        shown = {
            CONF_PRESSURE_MIN: settings.pressure_min,
            CONF_PRESSURE_MAX: settings.pressure_max,
            CONF_PRESSURE_DROP: settings.pressure_drop,
            CONF_FLOW_MIN: settings.flow_min,
            CONF_STARTS_PER_HOUR: settings.starts_per_hour,
        }
        schema = vol.Schema({vol.Optional(key): selector for key, selector in selectors.items()})
        schema = self.add_suggested_values_to_schema(schema, user_input if user_input is not None else shown)
        return self.async_show_form(step_id="monitoring", data_schema=schema, errors=errors)

    async def async_step_recalculate_cop(self, user_input=None):
        """Show what the recalculated COPs would be, and write them once the user confirms."""
        from .cop_history import PlanError, async_apply, async_plan, preview  # pylint: disable=import-outside-toplevel

        if user_input is not None and self._plan is not None:
            if not user_input.get("confirm"):
                return self._show_recalculation({"confirm": "confirm_required"})
            written = await async_apply(self.hass, self.config_entry, self._plan)
            return self.async_abort(reason="cop_history_recalculated", description_placeholders={"hours": str(written)})
        try:
            self._plan = await async_plan(self.hass, self.config_entry)
        except PlanError as err:
            return self.async_abort(reason=str(err))
        if not self._plan.hours_changed:
            return self.async_abort(reason="cop_history_unchanged")
        self._preview = preview(self._plan)
        return self._show_recalculation({})

    def _show_recalculation(self, errors: dict):
        plan = self._plan
        return self.async_show_form(
            step_id="recalculate_cop",
            data_schema=vol.Schema({vol.Required("confirm", default=False): bool}),
            errors=errors,
            description_placeholders={
                "first": plan.days[0].day.isoformat(),
                "last": plan.days[-1].day.isoformat(),
                "heat": plan.heat_entity or "",
                "meter": plan.meter_entity or "",
                "sensors": ", ".join(sorted(plan.values)),
                "hours": str(plan.hours_changed),
                "table": self._preview,
            },
        )

    async def async_step_restore_cop(self, user_input=None):
        """Put back the COP statistics a recalculation replaced, once the user confirms."""
        from .cop_history import async_backup_hours, async_restore  # pylint: disable=import-outside-toplevel

        hours = await async_backup_hours(self.hass, self.config_entry)
        if not hours:
            return self.async_abort(reason="no_cop_backup")
        errors = {}
        if user_input is not None:
            if user_input.get("confirm"):
                written = await async_restore(self.hass, self.config_entry)
                return self.async_abort(reason="cop_history_restored", description_placeholders={"hours": str(written)})
            errors = {"confirm": "confirm_required"}
        return self.async_show_form(
            step_id="restore_cop",
            data_schema=vol.Schema({vol.Required("confirm", default=False): bool}),
            errors=errors,
            description_placeholders={"hours": str(hours)},
        )

    async def async_step_heating_curves(self, user_input=None):
        """Ask for the curve of each circuit that uses one, with the fields of the kind of curve it uses."""
        # imported here: the curve module is only needed by the options flow
        from .const import OTC_HEATING_TYPE_NAMES  # pylint: disable=import-outside-toplevel
        from .heating_curve import FIELDS_BY_TYPE, VERTEX_OFFSET, curve_circuits, option_key  # pylint: disable=import-outside-toplevel
        from .sensor import _get_heating_status_from_installation_data  # pylint: disable=import-outside-toplevel
        from .units import is_other_unit, main_unit, unit_views  # pylint: disable=import-outside-toplevel

        runtime_data = getattr(self.config_entry, "runtime_data", None)
        coordinator = getattr(runtime_data, "coordinator", None)
        if coordinator is None:
            return self.async_abort(reason="not_loaded")
        if (units := unit_views(coordinator)) and all(is_other_unit(unit) for unit in units):
            # these options are the main unit's, and CSNet left it out at setup
            return self.async_abort(reason="not_loaded")
        coordinator = main_unit(coordinator)
        status = _get_heating_status_from_installation_data(coordinator.get_installation_devices_data())
        zone_ids = {sensor.get("zone_id") for sensor in coordinator.get_sensors_data()}
        circuits = curve_circuits(status, zone_ids)
        if not circuits:
            return self.async_abort(reason="no_heating_curve")

        current = dict(self.config_entry.options)
        errors = {}
        if user_input is not None:
            errors = _curve_errors(user_input, circuits)
            if not errors:
                options = dict(current)
                for circuit, curve_type in circuits.items():
                    for field in (*FIELDS_BY_TYPE[curve_type], VERTEX_OFFSET):
                        key = option_key(circuit, field)
                        # the frontend leaves an emptied field out of what it sends
                        if user_input.get(key) is None:
                            options.pop(key, None)
                        else:
                            options[key] = float(user_input[key])
                return self.async_create_entry(data=options)

        selectors = _curve_field_selectors()
        fields = {}
        for circuit, curve_type in circuits.items():
            for field in (*FIELDS_BY_TYPE[curve_type], VERTEX_OFFSET):
                fields[vol.Optional(option_key(circuit, field))] = selectors[field]
        schema = self.add_suggested_values_to_schema(vol.Schema(fields), user_input if user_input is not None else current)
        return self.async_show_form(
            step_id="heating_curves",
            data_schema=schema,
            errors=errors,
            description_placeholders={
                "circuits": ", ".join(f"C{circuit}: {OTC_HEATING_TYPE_NAMES[curve_type]}" for circuit, curve_type in circuits.items()),
            },
        )
