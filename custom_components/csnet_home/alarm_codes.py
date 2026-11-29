"""What a Hitachi alarm code means, told the way CSNet Manager tells it.

CSNet Manager's own alarm page (its script ``/js/alarms.js``) turns a code into
a translation key, picked by the family of the unit, then reads the text of
that key from the translation file of the user's language. The tables below
are those of the web app, so the integration shows the same texts, in the same
language, as CSNet Manager does. For Yutaki units the web app also gives check
points and links the pages of the Hitachi service manual that explain the
alarm; both are given here too.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass, field

# Model codes, as CSNet Manager names them. A Yutaki unit gives its model in
# heatingStatus.unitModel, any other unit in the element's modelCode.
YUTAKI_M = 3
YUTAKI_S80 = 2
YUTAMPO = 5
CODE_RAD_ADAPTOR = 0
CODE_HARCIO = 14
CODE_KPI_PASIVE = 61
CODE_DXKIT = 141
CODE_PAC_ADAPTOR = 301
CODE_RAC_SYSTEM_ADAPTOR = 302
# heatingStatus.ouCode of an outdoor unit using R290
OU_CODE_R290 = 8
# Indoor unit addresses from this one on are Airzone zones
AIRZONE_IU_ADDRESS_OFFSET = 500

# The code CSNet records when the IoT module lost the cloud
CONNECTION_LOST_CODE = -1

# Folder of the service manual pages for each language of the integration
TROUBLESHOOTING_LOCALES = {"fr": "FR", "es": "ES", "de": "DE", "it": "IT"}
# Languages whose page names write codes below 10 with two digits
TWO_DIGIT_LOCALES = {"ES", "DE"}

# Pages CSNet Manager links but does not have (checked on 29 Nov 2026). A code
# missing a page in a language links the English pages instead; a page
# missing in English is not linked.
MISSING_PAGES = {
    "FR": frozenset({"YUTAKI_2-1", "YUTAKI_2-2", "YUTAKI_3", "YUTAKI_36", "YUTAKI_40", "YUTAKI_53", "YUTAKI_60", "YUTAKI_92", "YUTAKI_153-3"}),
    "ES": frozenset({"YUTAKI_03", "YUTAKI_40", "YUTAKI_53", "YUTAKI_92", "YUTAKI_156", "YUTAKI_157"}),
    "DE": frozenset({"YUTAKI_03", "YUTAKI_53", "YUTAKI_92"}),
    "IT": frozenset({"YUTAKI_3", "YUTAKI_36", "YUTAKI_53", "YUTAKI_60", "YUTAKI_92"}),
    "GB": frozenset({"YUTAKI_3", "YUTAKI_36", "YUTAKI_53", "YUTAKI_60", "YUTAKI_92"}),
}

# Texts used when the CSNet translation files hold no label
FALLBACK_LABELS = {
    "ErrorCodes.2": "Alarm code",
    "csonline_292": "Check points",
    "csonline_217": "Troubleshooting",
    "csonline_766": "Cloud connection lost",
    "csonline_767": "The IoT interface stopped communicating with the CSNet server",
    "IUDATA.62": "See the service manual",
}

# The tables of CSNet Manager's alarm page: code -> translation key, and for
# Yutaki units the number of service manual pages of each code.

YUTAKI_BCD_DESCRIPTION_KEYS: dict[int, str] = {
    62: "STR_ALARM_EXP_3E",
    91: "STR_ALARM_EXP_5B",
    92: "STR_ALARM_EXP_5C",
    238: "STR_ALARM_EXP_EE",
}

YUTAKI_DESCRIPTION_KEYS: dict[int, str] = {
    2: "STR_ALARM_EXP_2",
    3: "STR_ALARM_EXP_3",
    4: "STR_ALARM_EXP_4",
    5: "STR_ALARM_EXP_5",
    6: "STR_ALARM_EXP_6",
    7: "STR_ALARM_EXP_7",
    8: "STR_ALARM_EXP_8",
    10: "STR_ALARM_EXP_10",
    11: "STR_ALARM_EXP_11",
    12: "STR_ALARM_EXP_12",
    13: "STR_ALARM_EXP_13",
    14: "STR_ALARM_EXP_14",
    15: "STR_ALARM_EXP_15",
    16: "STR_ALARM_EXP_16",
    17: "STR_ALARM_EXP_17",
    18: "STR_ALARM_EXP_18",
    19: "STR_ALARM_EXP_19",
    20: "STR_ALARM_EXP_20",
    21: "STR_ALARM_EXP_21",
    22: "STR_ALARM_EXP_22",
    23: "STR_ALARM_EXP_23",
    24: "STR_ALARM_EXP_24",
    25: "STR_ALARM_EXP_25",
    26: "STR_ALARM_EXP_26",
    27: "STR_ALARM_EXP_27_ECONOMIZER",
    28: "STR_ALARM_EXP_128",
    29: "STR_ALARM_EXP_29",
    31: "STR_ALARM_EXP_31",
    33: "STR_ALARM_EXP_11",
    34: "STR_ALARM_EXP_12",
    35: "STR_ALARM_EXP_35",
    36: "STR_ALARM_EXP_36",
    38: "STR_ALARM_EXP_38",
    40: "STR_ALARM_EXP_40",
    41: "STR_ALARM_EXP_41",
    42: "STR_ALARM_EXP_42",
    43: "STR_ALARM_EXP_43",
    44: "STR_ALARM_EXP_44",
    45: "STR_ALARM_EXP_45",
    46: "STR_ALARM_EXP_46",
    47: "STR_ALARM_EXP_47",
    48: "STR_ALARM_EXP_48",
    49: "STR_ALARM_OU_49",
    51: "STR_ALARM_EXP_51",
    53: "STR_ALARM_EXP_53",
    54: "STR_ALARM_EXP_54",
    55: "STR_ALARM_EXP_55",
    57: "STR_ALARM_EXP_57",
    59: "STR_ALARM_OU_59",
    60: "STR_ALARM_EXP_60",
    61: "csonline_69",
    63: "WaterModuleAlarm.63",
    70: "STR_ALARM_EXP_70",
    71: "STR_ALARM_EXP_70",
    72: "STR_ALARM_EXP_72",
    73: "STR_ALARM_EXP_73",
    74: "STR_ALARM_EXP_74",
    75: "STR_ALARM_EXP_75",
    76: "STR_ALARM_EXP_76",
    77: "STR_ALARM_EXP_77",
    78: "STR_ALARM_EXP_78",
    79: "STR_ALARM_EXP_79",
    80: "STR_ALARM_EXP_80",
    81: "STR_ALARM_EXP_81",
    83: "STR_ALARM_EXP_83",
    84: "STR_ALARM_EXP_84",
    85: "STR_ALARM_EXP_85",
    90: "STR_ALARM_EXP_90",
    91: "STR_ALARM_EXP_5B",
    92: "STR_ALARM_EXP_5C",
    101: "STR_ALARM_EXP_101",
    102: "STR_ALARM_EXP_102",
    103: "STR_ALARM_EXP_103",
    104: "STR_ALARM_EXP_104",
    105: "STR_ALARM_EXP_105",
    106: "STR_ALARM_EXP_106",
    107: "WaterModuleAlarm.107",
    124: "STR_ALARM_EXP_124",
    125: "STR_ALARM_EXP_125",
    126: "STR_ALARM_EXP_126",
    127: "STR_ALARM_EXP_127",
    128: "STR_ALARM_EXP_128",
    129: "STR_ALARM_EXP_129",
    130: "STR_ALARM_EXP_130",
    132: "STR_ALARM_EXP_132",
    134: "STR_ALARM_EXP_134",
    135: "STR_ALARM_EXP_135",
    136: "STR_ALARM_EXP_136",
    151: "STR_ALARM_EXP_151",
    152: "STR_ALARM_EXP_152",
    153: "STR_ALARM_EXP_153",
    154: "STR_ALARM_EXP_154",
    155: "STR_ALARM_EXP_155",
    156: "STR_ALARM_EXP_156",
    157: "STR_ALARM_EXP_157",
    202: "STR_ALARM_EXP_202",
    203: "STR_ALARM_EXP_203",
    204: "STR_ALARM_EXP_204",
    205: "STR_ALARM_EXP_205",
    208: "STR_ALARM_EXP_208",
    209: "STR_ALARM_EXP_209",
    211: "STR_ALARM_EXP_211",
    212: "STR_ALARM_EXP_212",
    213: "STR_ALARM_EXP_213",
    214: "STR_ALARM_EXP_214",
    215: "STR_ALARM_EXP_215",
    216: "STR_ALARM_EXP_216",
    217: "STR_ALARM_EXP_217",
    218: "STR_ALARM_EXP_218",
    220: "STR_ALARM_EXP_220",
    238: "STR_ALARM_EXP_EE",
}

YUTAKI_TROUBLESHOOTING_PAGES: dict[int, int] = {
    2: 2,
    3: 3,
    4: 2,
    5: 1,
    6: 2,
    7: 2,
    8: 1,
    10: 1,
    11: 1,
    12: 1,
    13: 1,
    14: 1,
    15: 1,
    16: 1,
    17: 1,
    18: 1,
    19: 2,
    20: 1,
    21: 1,
    22: 1,
    23: 1,
    24: 1,
    25: 1,
    26: 1,
    27: 1,
    28: 1,
    29: 1,
    31: 1,
    36: 1,
    38: 1,
    40: 1,
    41: 2,
    42: 2,
    43: 1,
    44: 1,
    45: 1,
    48: 2,
    51: 3,
    53: 1,
    54: 2,
    55: 1,
    57: 1,
    60: 1,
    70: 1,
    72: 1,
    73: 1,
    74: 1,
    75: 1,
    76: 1,
    77: 1,
    78: 1,
    79: 1,
    80: 1,
    81: 1,
    83: 1,
    84: 1,
    91: 1,
    92: 1,
    101: 1,
    102: 1,
    104: 1,
    105: 1,
    129: 1,
    130: 1,
    132: 1,
    134: 1,
    135: 1,
    151: 2,
    152: 1,
    153: 3,
    154: 1,
    155: 1,
    156: 1,
    157: 1,
    202: 1,
    203: 1,
    204: 1,
    205: 1,
}

YUTAMPO_TROUBLESHOOTING_PAGES: dict[int, int] = {
    3: 1,
    16: 1,
    40: 1,
    79: 1,
    80: 1,
    204: 1,
    205: 1,
}

STANDARD_DESCRIPTION_KEYS: dict[int, str] = {
    0: "IUDATA.70",
    1: "PACALARM.1",
    2: "PACALARM.2",
    3: "PACALARM.3",
    4: "PACALARM.4",
    5: "PACALARM.5",
    6: "PACALARM.6",
    7: "PACALARM.7",
    8: "PACALARM.8",
    9: "PACALARM.9",
    10: "PACALARM.0A",
    11: "PACALARM.0B",
    12: "PACALARM.0C",
    17: "PACALARM.11",
    18: "PACALARM.12",
    19: "PACALARM.13",
    20: "PACALARM.14",
    21: "PACALARM.15",
    22: "PACALARM.16",
    23: "PACALARM.17",
    24: "PACALARM.18",
    25: "PACALARM.19",
    26: "PACALARM.1A",
    27: "PACALARM.1B",
    28: "PACALARM.1C",
    29: "PACALARM.1D",
    30: "PACALARM.1E",
    32: "PACALARM.20",
    33: "PACALARM.21",
    34: "PACALARM.22",
    35: "PACALARM.23",
    36: "PACALARM.24",
    37: "PACALARM.25",
    38: "IUDATA.108",
    39: "IUDATA.109",
    40: "IUDATA.110",
    41: "PACALARM.29",
    48: "PACALARM.30",
    49: "PACALARM.31",
    50: "PACALARM.32",
    51: "IUDATA.121",
    52: "IUDATA.122",
    53: "PACALARM.35",
    54: "PACALARM.36",
    55: "IUDATA.125",
    56: "PACALARM.38",
    57: "PACALARM.39",
    58: "PACALARM.3A",
    59: "PACALARM.3B",
    61: "PACALARM.3D",
    62: "PACALARM.3E",
    65: "PACALARM.41",
    66: "PACALARM.42",
    67: "PACALARM.43",
    68: "PACALARM.44",
    69: "PACALARM.45",
    70: "IUDATA.140",
    71: "PACALARM.47",
    72: "PACALARM.48",
    81: "PACALARM.51",
    82: "IUDATA.152",
    83: "PACALARM.53",
    84: "PACALARM.54",
    85: "PACALARM.55",
    86: "PACALARM.56",
    87: "PACALARM.57",
    88: "PACALARM.58",
    89: "IUDATA.159",
    90: "PACALARM.5A",
    91: "PACALARM.5B",
    92: "PACALARM.5C",
    96: "IUDATA.166",
    97: "IUDATA.167",
    98: "IUDATA.168",
    99: "IUDATA.169",
    136: "PACALARM.88",
    161: "PACALARM.A1",
    176: "PACALARM.B0",
    177: "PACALARM.B1",
    178: "PACALARM.B2",
    179: "PACALARM.B3",
    181: "PACALARM.B5",
    182: "PACALARM.B6",
    183: "PACALARM.B7",
    191: "PACALARM.BF",
    193: "PACALARM.C1",
    194: "PACALARM.C2",
    195: "PACALARM.C3",
    238: "PACALARM.EE",
}

PAC_DESCRIPTION_KEYS: dict[int, str] = {
    0: "NOALARM",
    1: "PACAlarm.0001",
    2: "PACAlarm.0002",
    3: "PACAlarm.0003",
    4: "PACAlarm.0004",
    5: "PACAlarm.0005",
    7: "PACAlarm.0007",
    12: "PACAlarm.0012",
    14: "PACAlarm.0014",
    15: "PACAlarm.0015",
    16: "PACAlarm.0016",
    17: "PACAlarm.0017",
    18: "PACAlarm.0018",
    19: "PACAlarm.0019",
    20: "PACAlarm.0020",
    22: "PACAlarm.0022",
    24: "PACAlarm.0024",
    45: "PACAlarm.0045",
    46: "PACAlarm.0046",
    47: "PACAlarm.0047",
    48: "PACAlarm.0048",
    49: "PACAlarm.0049",
    51: "PACAlarm.0051",
    55: "PACAlarm.0055",
    61: "IUDATA.167",
    63: "IUDATA.169",
    64: "PACAlarm.0064",
    71: "PACAlarm.0071",
    72: "PACAlarm.0072",
    73: "PACAlarm.0073",
    74: "PACAlarm.0074",
    81: "PACAlarm.0081",
    83: "PACAlarm.0083",
    91: "PACAlarm.0091",
    96: "PACAlarm.0096",
    97: "PACAlarm.0097",
    254: "PACAlarm.0254",
}

RAD_DESCRIPTION_KEYS: dict[int, str] = {
    0: "NOALARM",
    1: "RACAlarm.0001",
    2: "RACAlarm.0002",
    3: "RACAlarm.0003",
    5: "RACAlarm.0005",
    6: "RACAlarm.0006",
    7: "RACAlarm.0007",
    9: "RACAlarm.0009",
    10: "RACAlarm.0010",
    11: "RACAlarm.0011",
    12: "RACAlarm.0012",
    13: "RACAlarm.0013",
    14: "RACAlarm.0014",
    15: "RACAlarm.0015",
    16: "RACAlarm.0016",
    17: "RACAlarm.0017",
    18: "RACAlarm.0018",
    19: "RACAlarm.0019",
    20: "RACAlarm.0020",
    61: "IUDATA.167",
    63: "IUDATA.169",
    102: "RACAlarm.0102",
    103: "RACAlarm.0103",
    104: "RACAlarm.0104",
    105: "RACAlarm.0105",
    106: "RACAlarm.0106",
    107: "RACAlarm.0107",
    108: "RACAlarm.0108",
    109: "RACAlarm.0109",
    110: "RACAlarm.0110",
    111: "RACAlarm.0111",
    112: "RACAlarm.0112",
    113: "RACAlarm.0113",
    114: "RACAlarm.0114",
    115: "RACAlarm.0115",
}

DX_DESCRIPTION_KEYS: dict[int, str] = {
    0: "IUDATA.70",
    1: "DXALARM.1",
    3: "DXALARM.3",
    17: "DXALARM.11",
    18: "DXALARM.12",
    19: "DXALARM.13",
    20: "DXALARM.14",
    21: "DXALARM.15",
    22: "DXALARM.16",
    23: "DXALARM.17",
    24: "DXALARM.18",
    25: "DXALARM.19",
    49: "DXALARM.31",
    53: "DXALARM.35",
    112: "DXALARM.70",
    113: "DXALARM.71",
    115: "DXALARM.73",
    116: "DXALARM.74",
    238: "DXALARM.EE",
}

AIRZONE_DESCRIPTION_KEYS: dict[int, str] = {
    3: "AirzoneError.3",
    4: "AirzoneError.4",
    5: "AirzoneError.5",
    6: "AirzoneError.6",
    7: "AirzoneError.7",
    8: "AirzoneError.8",
    9: "AirzoneError.9",
    11: "AirzoneError.11",
    13: "AirzoneError.13",
    14: "AirzoneError.14",
    15: "AirzoneError.15",
    16: "AirzoneError.16",
}

YUTAKI_BCD_ORIGIN_KEYS: dict[int, str] = {
    62: "STR_ORIGIN_INVERTER",
    91: "STR_ORIGIN_OUTDOOR_FAN",
    92: "STR_ORIGIN_OUTDOOR_FAN",
    238: "STR_ORIGIN_COMPRESSOR",
}

YUTAKI_ORIGIN_KEYS: dict[int, str] = {
    2: "STR_REFRIGERANT_CYCLE",
    3: "STR_ORIGIN_TRANSMISSION",
    4: "STR_ORIGIN_TRANSMISSION",
    5: "STR_ORIGIN_POWER_SUPPLY",
    6: "STR_ORIGIN_VOLTAGE",
    7: "STR_REFRIGERANT_CYCLE",
    8: "STR_REFRIGERANT_CYCLE",
    10: "STR_ORIGIN_INDOOR",
    23: "STR_ORIGIN_2ND_CYCLE",
    27: "STR_ORIGIN_OUTDOOR",
    31: "STR_ORIGIN_SYSTEM",
    35: "STR_ORIGIN_SYSTEM",
    36: "STR_ORIGIN_SYSTEM",
    41: "STR_ORIGIN_INDOOR",
    42: "STR_REFRIGERANT_CYCLE",
    43: "STR_REFRIGERANT_CYCLE",
    44: "STR_REFRIGERANT_CYCLE",
    45: "STR_REFRIGERANT_CYCLE",
    46: "STR_REFRIGERANT_CYCLE",
    47: "STR_REFRIGERANT_CYCLE",
    48: "STR_ORIGIN_INVERTER",
    49: "STR_REFRIGERANT_CYCLE",
    51: "STR_ORIGIN_INVERTER",
    53: "STR_ORIGIN_INVERTER",
    54: "STR_ORIGIN_INVERTER",
    55: "STR_ORIGIN_INVERTER",
    57: "STR_ORIGIN_OUTDOOR_FAN",
    60: "STR_ORIGIN_COMUNICATION",
    61: "STR_ORIGIN_COMUNICATION",
    77: "STR_ORIGIN_INDOOR_UNIT_CONTROLLER",
    78: "STR_ORIGIN_INDOOR_UNIT_CONTROLLER",
    79: "STR_ORIGIN_SYSTEM",
    80: "STR_ORIGIN_INDOOR_UNIT_CONTROLLER",
    81: "STR_ORIGIN_INDOOR",
    85: "STR_ORIGIN_INDOOR",
    91: "STR_ORIGIN_OUTDOOR_FAN",
    92: "STR_ORIGIN_OUTDOOR_FAN",
    101: "STR_ORIGIN_2ND_CYCLE",
    102: "STR_ORIGIN_2ND_CYCLE",
    103: "STR_ORIGIN_2ND_CYCLE",
    104: "STR_ORIGIN_2ND_CYCLE",
    105: "STR_ORIGIN_2ND_CYCLE",
    106: "STR_ORIGIN_2ND_CYCLE",
    124: "STR_ORIGIN_2ND_CYCLE",
    125: "STR_ORIGIN_2ND_CYCLE",
    126: "STR_ORIGIN_2ND_CYCLE",
    127: "STR_ORIGIN_2ND_CYCLE",
    128: "STR_ORIGIN_2ND_CYCLE",
    129: "STR_ORIGIN_2ND_CYCLE",
    130: "STR_ORIGIN_2ND_CYCLE",
    132: "STR_ORIGIN_2ND_CYCLE",
    134: "STR_ORIGIN_2ND_CYCLE",
    135: "STR_ORIGIN_2ND_CYCLE",
    136: "STR_ORIGIN_2ND_CYCLE",
    151: "STR_ORIGIN_2ND_CYCLE",
    152: "STR_ORIGIN_2ND_CYCLE",
    153: "STR_ORIGIN_2ND_CYCLE",
    154: "STR_ORIGIN_2ND_CYCLE",
    155: "STR_ORIGIN_2ND_CYCLE",
    156: "STR_ORIGIN_2ND_CYCLE",
    157: "STR_ORIGIN_2ND_CYCLE",
    202: "STR_ORIGIN_INDOOR",
    203: "STR_ORIGIN_INDOOR",
    204: "STR_ORIGIN_INDOOR",
    205: "STR_ORIGIN_INDOOR",
    208: "STR_ORIGIN_CASCADE_CONTROLLER",
    209: "STR_ORIGIN_CASCADE_CONTROLLER",
    211: "STR_ORIGIN_CASCADE_MODULE",
    212: "STR_ORIGIN_CASCADE_MODULE",
    213: "STR_ORIGIN_CASCADE_MODULE",
    214: "STR_ORIGIN_CASCADE_MODULE",
    215: "STR_ORIGIN_CASCADE_MODULE",
    216: "STR_ORIGIN_CASCADE_MODULE",
    217: "STR_ORIGIN_CASCADE_MODULE",
    218: "STR_ORIGIN_CASCADE_MODULE",
    220: "STR_ORIGIN_UNIT_CONTROLLER",
    238: "STR_ORIGIN_COMPRESSOR",
}


# Origins that depend on the unit (the "Origin Type Note" groups of the web app)
ORIGIN_NOTE_1 = frozenset({11, 12, 13, 14, 75, 76, 83})
ORIGIN_NOTE_2 = frozenset({15, 16, 17, 18, 19, 25, 33, 34, 40, 72, 73, 74})
ORIGIN_NOTE_3 = frozenset({20, 21, 22, 24, 28, 29, 38, 59})
# Outdoor on an R290 unit, indoor otherwise
ORIGIN_R290_OUTDOOR = frozenset({26, 71, 84, 90})

_TAG = re.compile(r"<[^>]+>")
_BREAK = re.compile(r"<br\s*/?>", re.IGNORECASE)


@dataclass(frozen=True)
class AlarmUnit:
    """What CSNet Manager needs to know of a unit to describe its alarms.

    The integration is made for Yutaki units, so a unit is a Yutaki one unless
    CSNet says otherwise.
    """

    yutaki: bool = True
    model_code: int | None = None
    unit_model: int | None = None
    ou_code: int | None = None
    iu_address: int | None = None

    @classmethod
    def from_csnet(cls, element: dict | None = None, heating_status: dict | None = None) -> AlarmUnit:
        """Return the unit of an element of /data/elements and the heatingStatus of its indoor unit."""
        element = element if isinstance(element, dict) else {}
        status = heating_status if isinstance(heating_status, dict) else {}
        return cls(
            yutaki=element.get("yutaki") is not False,
            model_code=_as_int(element.get("modelCode", element.get("model_code"))),
            unit_model=_as_int(status.get("unitModel")),
            ou_code=_as_int(status.get("ouCode")),
            iu_address=_as_int(element.get("iuAddress", element.get("iu_address"))),
        )

    @property
    def family(self) -> str:
        """Return the family whose alarm table describes the unit's codes."""
        if self.yutaki:
            return "yutaki"
        if self.iu_address is not None and self.iu_address >= AIRZONE_IU_ADDRESS_OFFSET:
            return "airzone"
        return {
            CODE_RAD_ADAPTOR: "rad",
            CODE_RAC_SYSTEM_ADAPTOR: "rad",
            CODE_PAC_ADAPTOR: "pac",
            CODE_DXKIT: "dx",
        }.get(self.model_code, "standard")


@dataclass(frozen=True)
class AlarmDetails:
    """What an alarm code means for a unit."""

    code: int
    code_display: str
    description: str | None = None
    origin: str | None = None
    check_points: str | None = None
    troubleshooting_urls: list[str] = field(default_factory=list)

    def as_dict(self) -> dict:
        """Return the details as plain data for attributes and notifications."""
        return {
            "code": self.code,
            "code_display": self.code_display,
            "description": self.description,
            "origin": self.origin,
            "check_points": self.check_points,
            "troubleshooting_urls": list(self.troubleshooting_urls),
        }


# The keys of AlarmDetails.as_dict()
ALARM_DETAIL_FIELDS = ("code", "code_display", "description", "origin", "check_points", "troubleshooting_urls")


def _as_int(value) -> int | None:
    """Return value as an int, or None when it is not a number."""
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value)
        except ValueError:
            return None
    return None


def clean_text(text) -> str | None:
    """Return a CSNet text without its HTML: line breaks kept, other tags removed."""
    if not isinstance(text, str):
        return None
    text = _BREAK.sub("\n", text)
    text = html.unescape(_TAG.sub("", text))
    lines = [" ".join(line.split()) for line in text.split("\n")]
    text = "\n".join(line for line in lines if line)
    return text or None


def has_alarm_letter(code: int) -> bool:
    """Return True for a code written with a letter (BCD encoded in its low byte)."""
    return (code & 0xFF00) > 0


def reverse_bcd(value: int) -> int:
    """Return the code a BCD-encoded low byte stands for, as CSNet Manager decodes it."""
    return ((value // 10) - 1) * 16 + (value % 10) + 10


def decode_code(code: int) -> tuple[int, bool]:
    """Return the value the alarm tables use for a code, and whether it was BCD encoded."""
    if code > 0 and has_alarm_letter(code):
        return reverse_bcd(code & 0x00FF), True
    return code, False


def display_code(code, family: str = "yutaki") -> str:
    """Return a code as CSNet Manager and the unit's display show it."""
    if not isinstance(code, int) or isinstance(code, bool) or code == 0:
        return "0"
    if code < 0:
        return str(code)
    if family == "yutaki":
        value, bcd = decode_code(code)
        return format(value, "X") if bcd else str(code)
    if family in ("rad", "pac"):
        return f"{code:04d}"
    if family in ("dx", "standard"):
        return format(code, "x")
    return str(code)


def unit_alarm_code(code, unit: AlarmUnit | None = None):
    """Return the code to describe for the alarm code an element reports.

    Some adaptors report 0x62 when they have no alarm, and RAD adaptors shift
    their codes: CSNet Manager corrects both before describing the code.
    """
    unit = unit or AlarmUnit()
    if not isinstance(code, int) or isinstance(code, bool) or unit.yutaki:
        return code
    model = unit.model_code
    if code == 0x62 and (model in (CODE_KPI_PASIVE, CODE_HARCIO, CODE_PAC_ADAPTOR) or unit.family == "rad"):
        return 0
    if unit.family == "rad":
        if code in (61, 63) or code <= 0:
            return code
        if code < 113:
            return code - 0x0A
        if code < 130:
            return code - 0x70
        return code - 0x1C
    return code


def _lookup(translations: dict, key: str | None) -> str | None:
    """Return the clean text of a translation key, or None when CSNet has none."""
    if not key:
        return None
    return clean_text(translations.get(key))


def _label(translations: dict, key: str) -> str:
    """Return a label in the user's language, or in English when CSNet has none."""
    return _lookup(translations, key) or FALLBACK_LABELS[key]


def _yutaki_description_key(value: int, bcd: bool, unit: AlarmUnit) -> str | None:
    """Return the translation key describing a Yutaki alarm."""
    if bcd and value in YUTAKI_BCD_DESCRIPTION_KEYS:
        return YUTAKI_BCD_DESCRIPTION_KEYS[value]
    if value == 19 and unit.unit_model == YUTAKI_S80:
        return "WaterModuleAlarm.19.s80"
    return YUTAKI_DESCRIPTION_KEYS.get(value)


def _yutaki_origin_key(value: int, bcd: bool, unit: AlarmUnit) -> str | None:
    """Return the translation key of the part of a Yutaki unit an alarm comes from."""
    if bcd and value in YUTAKI_BCD_ORIGIN_KEYS:
        return YUTAKI_BCD_ORIGIN_KEYS[value]
    r290 = unit.ou_code == OU_CODE_R290
    yutaki_m = unit.unit_model == YUTAKI_M
    if value in ORIGIN_NOTE_1:
        if r290:
            return "STR_ORIGIN_OUTDOOR"
        return "STR_YUTAKI_M" if yutaki_m else "STR_ORIGIN_INDOOR"
    if value in ORIGIN_NOTE_2 or value == 70:
        return "STR_YUTAKI_M" if yutaki_m else "STR_ORIGIN_INDOOR"
    if value in ORIGIN_NOTE_3:
        return "STR_YUTAKI_M" if yutaki_m else "STR_ORIGIN_OUTDOOR"
    if value in ORIGIN_R290_OUTDOOR:
        return "STR_ORIGIN_OUTDOOR" if r290 else "STR_ORIGIN_INDOOR"
    return YUTAKI_ORIGIN_KEYS.get(value)


def troubleshooting_urls(code: int, unit: AlarmUnit, language: str | None, base_url: str) -> list[str]:
    """Return the service manual pages CSNet Manager links for an alarm of a Yutaki unit.

    The pages are images served by CSNet Manager to signed-in users only.
    """
    if not unit.yutaki or code <= 0:
        return []
    value, _ = decode_code(code)
    table = YUTAMPO_TROUBLESHOOTING_PAGES if unit.unit_model == YUTAMPO else YUTAKI_TROUBLESHOOTING_PAGES
    pages = table.get(value, 0)
    if not pages:
        return []
    locale = TROUBLESHOOTING_LOCALES.get((language or "").lower(), "GB")
    names = _page_names(value, pages, locale)
    if locale != "GB" and any(name in MISSING_PAGES[locale] for name in names):
        locale = "GB"
        names = _page_names(value, pages, locale)
    folder = f"{base_url.rstrip('/')}/images/troubleshooting/yutaki/{locale}"
    return [f"{folder}/{name}.jpg" for name in names if name not in MISSING_PAGES[locale]]


def _page_names(value: int, pages: int, locale: str) -> list[str]:
    """Return the names of the service manual pages of a code, as CSNet Manager names them."""
    name = f"YUTAKI_{value:02d}" if locale in TWO_DIGIT_LOCALES else f"YUTAKI_{value}"
    if pages == 1:
        return [name]
    return [f"{name}-{page}" for page in range(1, pages + 1)]


def describe_alarm(
    code,
    unit: AlarmUnit | None = None,
    translations: dict | None = None,
    language: str | None = None,
    base_url: str = "https://www.csnetmanager.com",
) -> AlarmDetails | None:
    """Return what an alarm code means for a unit, or None when there is no alarm.

    The texts come from the CSNet translation files; without them only the
    code and the service manual pages are known.
    """
    if not isinstance(code, int) or isinstance(code, bool) or code == 0:
        return None
    unit = unit or AlarmUnit()
    translations = translations or {}
    family = unit.family
    shown = display_code(code, family)

    if code == CONNECTION_LOST_CODE:
        description = f"{_label(translations, 'csonline_766')}. {_label(translations, 'csonline_767')}"
        return AlarmDetails(code=code, code_display=shown, description=description)

    if family == "yutaki":
        value, bcd = decode_code(code)
        description = _lookup(translations, _yutaki_description_key(value, bcd, unit))
        origin = _lookup(translations, _yutaki_origin_key(value, bcd, unit))
        check_points = None if unit.unit_model == YUTAMPO else _lookup(translations, f"Factors.{value}")
    else:
        table = {
            "rad": RAD_DESCRIPTION_KEYS,
            "pac": PAC_DESCRIPTION_KEYS,
            "dx": DX_DESCRIPTION_KEYS,
            "airzone": AIRZONE_DESCRIPTION_KEYS,
        }.get(family, STANDARD_DESCRIPTION_KEYS)
        description = _lookup(translations, table.get(code))
        origin = None
        check_points = None

    if description is None and translations:
        unknown = "AirzoneError.Unknown" if family == "airzone" else "IUDATA.62"
        description = _lookup(translations, unknown) or FALLBACK_LABELS["IUDATA.62"]

    return AlarmDetails(
        code=code,
        code_display=shown,
        description=description,
        origin=origin,
        check_points=check_points,
        troubleshooting_urls=troubleshooting_urls(code, unit, language, base_url),
    )


def alarm_markdown(details: AlarmDetails, translations: dict | None = None, context: list[str] | None = None) -> str:
    """Return the text of an alarm notification, in Markdown, labelled in the user's language."""
    translations = translations or {}
    lines = [f"**{_label(translations, 'ErrorCodes.2')} {details.code_display}**"]
    if details.description:
        first, *rest = details.description.split("\n")
        lines.append(f"({details.origin}) {first}" if details.origin else first)
        lines.extend(rest)
    elif details.origin:
        lines.append(details.origin)
    lines.extend(context or [])
    if details.check_points:
        lines.append("")
        lines.append(f"**{_label(translations, 'csonline_292')}:** {details.check_points}")
    if details.troubleshooting_urls:
        lines.append("")
        title = _label(translations, "csonline_217")
        if len(details.troubleshooting_urls) == 1:
            lines.append(f"[{title}]({details.troubleshooting_urls[0]})")
        else:
            links = " · ".join(f"[{index}]({url})" for index, url in enumerate(details.troubleshooting_urls, start=1))
            lines.append(f"{title}: {links}")
        lines.append("_CSNet Manager sign-in needed to open it._")
    return "\n".join(lines)
