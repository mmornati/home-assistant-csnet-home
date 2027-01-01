"""List of static data used within the code."""

DOMAIN = "csnet_home"
API_URL = "https://www.csnetmanager.com"
LOGIN_PATH = "/login"
ELEMENTS_PATH = "/data/elements"
INSTALLATION_DEVICES_PATH = "/data/installationdevices"
INSTALLATION_ALARMS_PATH = "/data/installationalarms"
POWER_INDOORS_PATH = "/data/power/indoors"
INSTALLATIONS_PATH = "/data/installations"
# Zone ids of the two circuits (room control, water control) and of the hot water tank
CIRCUIT_1_ZONES = frozenset({1, 5})
CIRCUIT_2_ZONES = frozenset({2, 6})
DHW_ZONES = frozenset({3})
DELETESPECIFICALARM_PATH = "/data/deletemyspecificalarm"
HEAT_SETTINGS_PATH = "/data/indoor/heat_setting"
CONF_MAX_TEMP_OVERRIDE = "max_temp_override"
CONF_ENERGY_METER = "energy_meter"
# The power sensor that goes with the energy meter; found on the meter's device when not chosen
CONF_ENERGY_METER_POWER = "energy_meter_power"
# Where the heat produced comes from: the heat CSNet records, the integration's own
# calculation, or each hour the heat CSNet recorded unless CSNet missed it ("auto")
CONF_HEAT_SOURCE = "heat_source"
HEAT_SOURCE_CSNET = "csnet"
HEAT_SOURCE_CALCULATED = "calculated"
HEAT_SOURCE_AUTO = "auto"
HEAT_SOURCES = [HEAT_SOURCE_CSNET, HEAT_SOURCE_CALCULATED, HEAT_SOURCE_AUTO]
DEFAULT_HEAT_SOURCE = HEAT_SOURCE_CSNET
CONF_FAN_COIL_MODEL = "fan_coil_model"
CONF_ENABLE_ALARM_NOTIFICATIONS = "enable_alarm_notifications"
CONF_FILTERED_ALARM_CODES = "filtered_alarm_codes"
FAN_COIL_MODEL_STANDARD = "standard"
FAN_COIL_MODEL_LEGACY = "legacy"
DEFAULT_FAN_COIL_MODEL = FAN_COIL_MODEL_STANDARD
# Offer the hot water boost although the unit reports it has none: some
# units report hasBoost=false and still run the boost they are sent
CONF_ALWAYS_OFFER_DHW_BOOST = "always_offer_dhw_boost"
DEFAULT_ALWAYS_OFFER_DHW_BOOST = False
DEFAULT_ENABLE_ALARM_NOTIFICATIONS = True
DEFAULT_FILTERED_ALARM_CODES = "-1"
# Outdoor unit power supply, used by the instant power estimation (Issue #229)
CONF_POWER_SUPPLY = "power_supply"
# In the options: {indoor unit id: power supply} of the units other than the main one
CONF_UNIT_POWER_SUPPLY = "unit_power_supply"
POWER_SUPPLY_AUTO = "auto"
POWER_SUPPLY_SINGLE_PHASE = "single_phase"
POWER_SUPPLY_THREE_PHASE = "three_phase"
POWER_SUPPLY_OPTIONS = [POWER_SUPPLY_AUTO, POWER_SUPPLY_SINGLE_PHASE, POWER_SUPPLY_THREE_PHASE]
DEFAULT_POWER_SUPPLY = POWER_SUPPLY_AUTO

COMMON_API_HEADERS = {
    "accept-language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
    "cache-control": "no-cache",
    "origin": "null",
    "pragma": "no-cache",
}
# How the integration presents itself to CSNet Manager. A setting, so another
# value can be tried without a new release; empty means this default.
CONF_USER_AGENT = "user_agent"
DEFAULT_USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
DEFAULT_API_TIMEOUT = 10
# The readings (elements, installation devices). CSNet Manager has been seen to
# hold every answer for 10 to 20 s, every five minutes or so (November 2026):
# with the 10 s of the other requests each of these stalls failed a poll
READINGS_TIMEOUT = 30
# The energy records are a large answer CSNet takes 5 to 20 s to send (measured
# November 2026), and slow hardware needs more to read: they are read in the
# background, so a long wait never delays the readings
ENERGY_RECORDS_TIMEOUT = 60
# Polling floor: CSNet Manager is an unofficial API, keep the load low
MIN_SCAN_INTERVAL = 60
DEFAULT_SCAN_INTERVAL = 60
# Login backoff: doubles after each failed login, from base up to max (seconds)
LOGIN_BACKOFF_BASE = 60
LOGIN_BACKOFF_MAX = 1800
# Consecutive rejected logins before asking the user to re-authenticate
MAX_AUTH_REJECTIONS = 3

WATER_HEATER_MAX_TEMPERATURE = 80
WATER_HEATER_MIN_TEMPERATURE = 30

SWIMMING_POOL_MAX_TEMPERATURE = 33
SWIMMING_POOL_MIN_TEMPERATURE = 24

# Air circuit (RTU) temperature limits - for zones 1, 2 (C1_AIR, C2_AIR)
HEATING_MAX_TEMPERATURE = 35  # as enforced by the CSNet web app
HEATING_MIN_TEMPERATURE = 11  # as enforced by the CSNet web app

# Water circuit temperature limits - for zones 5, 6 (C1_WATER, C2_WATER)
WATER_CIRCUIT_MAX_HEAT = 80  # as enforced by the CSNet web app
WATER_CIRCUIT_MIN_HEAT = 20  # as enforced by the CSNet web app
WATER_CIRCUIT_MAX_COOL = 22  # as enforced by the CSNet web app
WATER_CIRCUIT_MIN_COOL = 5  # as enforced by the CSNet web app

# Fan Speed Control (for fan coil systems)
# Standard
FAN_SPEED_MAP_STANDARD = {
    "off": 0,
    "low": 1,
    "medium": 2,
    "auto": 3,
}

FAN_SPEED_REVERSE_MAP_STANDARD = {
    0: "off",
    1: "low",
    2: "medium",
    3: "auto",
}

# Legacy
FAN_SPEED_MAP_LEGACY = {
    "low": 0,
    "medium": 1,
    "high": 2,
    "auto": 3,
}

FAN_SPEED_REVERSE_MAP_LEGACY = {
    0: "low",
    1: "medium",
    2: "high",
    3: "auto",
}

# Operation Status Constants
OPST_OFF = 0
OPST_COOL_D_OFF = 1
OPST_COOL_T_OFF = 2
OPST_COOL_T_ON = 3
OPST_HEAT_D_OFF = 4
OPST_HEAT_T_OFF = 5
OPST_HEAT_T_ON = 6
OPST_DHW_OFF = 7
OPST_DHW_ON = 8
OPST_SWP_OFF = 9
OPST_SWP_ON = 10
OPST_ALARM = 11

# Operation Status Description Map
OPERATION_STATUS_MAP = {
    OPST_OFF: "Off",
    OPST_COOL_D_OFF: "Cooling Demand Off",
    OPST_COOL_T_OFF: "Cooling Thermostat Off",
    OPST_COOL_T_ON: "Cooling Thermostat On",
    OPST_HEAT_D_OFF: "Heating Demand Off",
    OPST_HEAT_T_OFF: "Heating Thermostat Off",
    OPST_HEAT_T_ON: "Heating Thermostat On",
    OPST_DHW_OFF: "Domestic Hot Water Off",
    OPST_DHW_ON: "Domestic Hot Water On",
    OPST_SWP_OFF: "Swimming Pool Off",
    OPST_SWP_ON: "Swimming Pool On",
    OPST_ALARM: "Alarm",
}

# Localization
CONF_LANGUAGE = "language"
DEFAULT_LANGUAGE = "en"
# Language of the dashboard cards: "auto" follows each user's Home Assistant profile
CONF_CARD_LANGUAGE = "card_language"
DEFAULT_CARD_LANGUAGE = "auto"
CARD_LANGUAGES = ["auto", "en", "fr", "es", "pl", "de", "it", "nl", "pt"]
LANGUAGE_FILES = {
    "en": "english.json",
    "fr": "french.json",
    "es": "spanish.json",
    "pl": "polish.json",
    "de": "german.json",
    "it": "italian.json",
    "nl": "dutch.json",
    "pt": "portuguesse.json",
}

# OTC (Outdoor Temperature Compensation) Constants
# Heating OTC Types
OTC_HEATING_TYPE_NONE = 0
OTC_HEATING_TYPE_POINTS = 1
OTC_HEATING_TYPE_GRADIENT = 2
OTC_HEATING_TYPE_FIX = 3

# Cooling OTC Types
OTC_COOLING_TYPE_NONE = 0
OTC_COOLING_TYPE_POINTS = 1
OTC_COOLING_TYPE_FIX = 2

# OTC Type Names (for display)
OTC_HEATING_TYPE_NAMES = {
    OTC_HEATING_TYPE_NONE: "None",
    OTC_HEATING_TYPE_POINTS: "Points",
    OTC_HEATING_TYPE_GRADIENT: "Gradient",
    OTC_HEATING_TYPE_FIX: "Fixed",
}

OTC_COOLING_TYPE_NAMES = {
    OTC_COOLING_TYPE_NONE: "None",
    OTC_COOLING_TYPE_POINTS: "Points",
    OTC_COOLING_TYPE_FIX: "Fixed",
}
