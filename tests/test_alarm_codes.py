"""Tests of what alarm codes mean, against excerpts of the real CSNet translation files."""

import json
import re
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import aiohttp
import pytest

from custom_components.csnet_home.alarm_codes import (
    AlarmUnit,
    alarm_markdown,
    clean_text,
    decode_code,
    describe_alarm,
    display_code,
    has_alarm_letter,
    reverse_bcd,
    troubleshooting_urls,
    unit_alarm_code,
)
from custom_components.csnet_home.api import CSNetHomeAPI, translation_texts
from custom_components.csnet_home.const import CARD_LANGUAGES
from custom_components.csnet_home.coordinator import NOTIFICATION_TEXTS, CSNetHomeCoordinator, notification_text

FIXTURES = Path(__file__).parent / "fixtures" / "api_responses"
BASE = "https://www.csnetmanager.com"


def _file(language):
    """Return a CSNet translation file excerpt, as CSNet serves it."""
    return json.loads((FIXTURES / f"translations_{language}_alarms.json").read_text(encoding="utf-8"))


@pytest.fixture(name="french")
def french_fixture():
    """Return the French texts."""
    return translation_texts(_file("french"))


@pytest.fixture(name="english")
def english_fixture():
    """Return the English texts."""
    return translation_texts(_file("english"))


def test_translation_files_hold_their_texts_under_translations():
    """The texts are read from "translations", not from the top of the file."""
    answer = _file("french")
    assert set(answer) == {"name", "translations"}
    assert translation_texts(answer)["STR_ALARM_EXP_18"] == "Anomalie de la sonde auxiliaire 1"
    # a flat file still works, and anything else gives nothing
    assert translation_texts({"STR_ALARM_EXP_18": "x"}) == {"STR_ALARM_EXP_18": "x"}
    assert translation_texts(None) == {}
    assert translation_texts(["x"]) == {}


def test_alarm_18_of_a_yutaki(french):
    """The alarm that started this: text, origin and service manual page."""
    details = describe_alarm(18, AlarmUnit(), french, "fr", BASE)

    assert details.code_display == "18"
    assert details.description == "Anomalie de la sonde auxiliaire 1"
    assert details.origin == "Unité intérieure"
    assert details.check_points is None
    assert details.troubleshooting_urls == [f"{BASE}/images/troubleshooting/yutaki/FR/YUTAKI_18.jpg"]


def test_english_text_and_pages(english):
    """English texts link the English (GB) pages."""
    details = describe_alarm(18, AlarmUnit(), english, "en", BASE)

    assert details.description == "Auxiliary sensor 1 thermistor anomaly"
    assert details.troubleshooting_urls == [f"{BASE}/images/troubleshooting/yutaki/GB/YUTAKI_18.jpg"]


def test_check_points_keep_their_line_breaks(french):
    """Check points come without HTML, one line per CSNet line break."""
    details = describe_alarm(11, AlarmUnit(), french, "fr", BASE)

    assert details.check_points.startswith("Sonde déconnectée")
    assert "\n" in details.check_points
    assert "<" not in details.check_points


def test_s80_reads_its_own_text_for_19(french):
    """Code 19 means another sensor on a Yutaki S80."""
    plain = describe_alarm(19, AlarmUnit(unit_model=0), french, "fr", BASE)
    s80 = describe_alarm(19, AlarmUnit(unit_model=2), french, "fr", BASE)

    assert plain.description == french["STR_ALARM_EXP_19"]
    assert s80.description == french["WaterModuleAlarm.19.s80"]


def test_origin_depends_on_the_unit(french):
    """R290 outdoor units and Yutaki M units change where some alarms come from."""
    assert describe_alarm(11, AlarmUnit(), french).origin == "Unité intérieure"
    assert describe_alarm(11, AlarmUnit(ou_code=8), french).origin == french["STR_ORIGIN_OUTDOOR"]
    assert describe_alarm(18, AlarmUnit(unit_model=3), french).origin == french["STR_YUTAKI_M"]
    assert describe_alarm(26, AlarmUnit(), french).origin == "Unité intérieure"
    assert describe_alarm(26, AlarmUnit(ou_code=8), french).origin == french["STR_ORIGIN_OUTDOOR"]
    assert describe_alarm(2, AlarmUnit(), french).origin == french["STR_REFRIGERANT_CYCLE"]


def test_letter_codes_are_decoded_as_csnet_manager_does(french):
    """A code with a letter shows as the unit shows it, and reads the matching text."""
    # the low byte 44 stands for 3E: (3 + 1) * 10 + (14 - 10)
    details = describe_alarm(0x0100 | 44, AlarmUnit(), french, "fr", BASE)

    assert details.code_display == "3E"
    assert details.description == french["STR_ALARM_EXP_3E"]
    assert details.origin == french["STR_ORIGIN_INVERTER"]


def test_unknown_code_points_to_the_service_manual(french):
    """Without a text, CSNet Manager says to see the service manual."""
    details = describe_alarm(99, AlarmUnit(), french, "fr", BASE)

    assert details.description == "Consultez le manuel de maintenance"
    assert details.origin is None
    assert details.troubleshooting_urls == []


def test_lost_connection(french):
    """Code -1 is the IoT module losing the CSNet server."""
    details = describe_alarm(-1, AlarmUnit(), french, "fr", BASE)

    assert details.code_display == "-1"
    assert details.description == "La connexion au serveur est perdue. L'interface IOT a cessé de communiquer avec le serveur"
    assert details.troubleshooting_urls == []


def test_without_translations_only_the_code_and_pages_are_known():
    """Nothing is made up when the translation files could not be loaded."""
    details = describe_alarm(18, AlarmUnit(), {}, "fr", BASE)

    assert details.description is None
    assert details.origin is None
    assert details.troubleshooting_urls == [f"{BASE}/images/troubleshooting/yutaki/FR/YUTAKI_18.jpg"]


@pytest.mark.parametrize("code", [None, 0, True, "18"])
def test_no_alarm(code, french):
    """No details without an alarm code."""
    assert describe_alarm(code, AlarmUnit(), french) is None


def test_other_unit_families(french):
    """Units other than Yutaki use the tables of their family."""
    pac = AlarmUnit(yutaki=False, model_code=301)
    standard = AlarmUnit(yutaki=False, model_code=1)
    airzone = AlarmUnit(yutaki=False, model_code=1, iu_address=501)

    assert pac.family == "pac"
    assert standard.family == "standard"
    assert airzone.family == "airzone"
    assert AlarmUnit(yutaki=False, model_code=0).family == "rad"
    assert AlarmUnit(yutaki=False, model_code=141).family == "dx"
    # 0x18 in the table of standard units
    assert describe_alarm(0x18, standard, french).description == french["PACALARM.18"]
    assert describe_alarm(0x18, standard, french).code_display == "18"
    assert describe_alarm(18, pac, french).code_display == "0018"
    assert describe_alarm(99, airzone, french).description == french["AirzoneError.Unknown"]
    # only Yutaki units have service manual pages and origins
    assert describe_alarm(0x18, standard, french).troubleshooting_urls == []
    assert describe_alarm(0x18, standard, french).origin is None


def test_unit_alarm_code_corrections():
    """RAD adaptors shift their codes, and some adaptors report 0x62 for no alarm."""
    rad = AlarmUnit(yutaki=False, model_code=0)
    assert unit_alarm_code(18, AlarmUnit()) == 18
    assert unit_alarm_code(0x62, rad) == 0
    assert unit_alarm_code(0x62, AlarmUnit(yutaki=False, model_code=301)) == 0
    assert unit_alarm_code(61, rad) == 61
    assert unit_alarm_code(-1, rad) == -1
    assert unit_alarm_code(100, rad) == 90
    assert unit_alarm_code(120, rad) == 8
    assert unit_alarm_code(150, rad) == 122
    assert unit_alarm_code(None, rad) is None
    assert unit_alarm_code(0x62, AlarmUnit(yutaki=False, model_code=1)) == 0x62


def test_unit_from_csnet():
    """The unit comes from the element and the heatingStatus of its indoor unit."""
    unit = AlarmUnit.from_csnet({"yutaki": True, "modelCode": 0, "iuAddress": 0}, {"unitModel": 2, "ouCode": "8"})
    assert unit == AlarmUnit(yutaki=True, model_code=0, unit_model=2, ou_code=8, iu_address=0)
    # the integration is made for Yutaki units: a unit is one unless CSNet says otherwise
    assert AlarmUnit.from_csnet(None, None).yutaki is True
    assert AlarmUnit.from_csnet({"yutaki": False, "model_code": 301}).family == "pac"


@pytest.mark.parametrize(
    ("code", "pages", "language", "names"),
    [
        (5, None, "fr", ["FR/YUTAKI_5.jpg"]),
        (5, None, "es", ["ES/YUTAKI_05.jpg"]),
        (2, None, "it", ["IT/YUTAKI_2-1.jpg", "IT/YUTAKI_2-2.jpg"]),
        (51, None, "pl", ["GB/YUTAKI_51-1.jpg", "GB/YUTAKI_51-2.jpg", "GB/YUTAKI_51-3.jpg"]),
        (99, None, "fr", []),
        (16, 5, "en", ["GB/YUTAKI_16.jpg"]),
        (17, 5, "en", []),
    ],
)
def test_troubleshooting_pages(code, pages, language, names):
    """Pages are named as CSNet Manager names them; Yutampo units have their own list."""
    unit = AlarmUnit(unit_model=pages)
    urls = troubleshooting_urls(code, unit, language, BASE + "/")

    assert urls == [f"{BASE}/images/troubleshooting/yutaki/{name}" for name in names]


def test_pages_missing_from_csnet_are_not_linked():
    """A French page CSNet does not have falls back to English; none at all, no link."""
    assert troubleshooting_urls(40, AlarmUnit(), "fr", BASE) == [f"{BASE}/images/troubleshooting/yutaki/GB/YUTAKI_40.jpg"]
    assert troubleshooting_urls(36, AlarmUnit(), "fr", BASE) == []
    assert troubleshooting_urls(153, AlarmUnit(), "fr", BASE) == [f"{BASE}/images/troubleshooting/yutaki/GB/YUTAKI_153-{page}.jpg" for page in (1, 2, 3)]
    assert troubleshooting_urls(18, AlarmUnit(yutaki=False), "fr", BASE) == []
    assert troubleshooting_urls(-1, AlarmUnit(), "fr", BASE) == []


def test_codes():
    """Code helpers behave as CSNet Manager's."""
    assert has_alarm_letter(0x0162)
    assert not has_alarm_letter(62)
    assert reverse_bcd(62) == 92
    assert reverse_bcd(44) == 62
    assert decode_code(0x0100 | 44) == (62, True)
    assert decode_code(18) == (18, False)
    assert display_code(None) == "0"
    assert display_code(0) == "0"
    assert display_code(-1) == "-1"
    assert display_code(100) == "100"
    assert display_code(0xFF62) == "92"
    assert display_code(26, "dx") == "1a"
    assert display_code(26, "airzone") == "26"


def test_clean_text():
    """HTML is removed, line breaks are kept, blank lines and spaces are dropped."""
    assert clean_text("A<br>B <b>bold</b>&amp;  more<br/><br />") == "A\nB bold& more"
    assert clean_text("  ") is None
    assert clean_text(None) is None


def test_markdown_notification(french):
    """The notification tells what the alarm means and links its pages, labelled in the user's language."""
    details = describe_alarm(18, AlarmUnit(), french, "fr", BASE)
    text = alarm_markdown(details, french, ["Unit: Hitachi PAC (6996)"])

    assert text.splitlines()[:3] == [
        "**Code alarme 18**",
        "(Unité intérieure) Anomalie de la sonde auxiliaire 1",
        "Unit: Hitachi PAC (6996)",
    ]
    assert f"[Dépannage]({BASE}/images/troubleshooting/yutaki/FR/YUTAKI_18.jpg)" in text

    pages = describe_alarm(2, AlarmUnit(), french, "it", BASE)
    assert "Dépannage: [1](" in alarm_markdown(pages, french)
    checks = alarm_markdown(describe_alarm(11, AlarmUnit(), french, "fr", BASE), french)
    assert "**Points de contrôle:** Sonde déconnectée" in checks
    # English labels when the translations are missing
    assert alarm_markdown(describe_alarm(18, AlarmUnit(), {}, "en", BASE)).startswith("**Alarm code 18**")


async def test_api_loads_real_translation_files(hass):
    """The API reads the texts of the files CSNet serves, so the alarm gets its text."""
    files = {"french.json": _file("french"), "english.json": _file("english")}

    class Response:
        def __init__(self, payload):
            self.status = 200 if payload is not None else 404
            self._payload = payload

        async def json(self):
            return self._payload

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

    def get(url, headers=None):
        name = url.rsplit("/", 1)[-1]
        if name not in files:
            raise aiohttp.ClientConnectionError("down")
        return Response(files[name])

    api = CSNetHomeAPI(hass, "user", "pass")
    api.session = SimpleNamespace(get=get)
    api.preferred_language = "fr"

    await api.load_translations()

    assert "translations" not in api.translations
    assert api.translate_alarm(18) == "Anomalie de la sonde auxiliaire 1"
    details = api.describe_alarm(18)
    assert details.troubleshooting_urls == [f"{BASE}/images/troubleshooting/yutaki/FR/YUTAKI_18.jpg"]


async def test_coordinator_describes_alarms_with_the_unit_model(hass, french):
    """Zone and installation alarms are described with the model of their unit, and notified with it."""
    api = CSNetHomeAPI(hass, "user", "pass")
    api.translations = french
    api.preferred_language = "fr"
    api.logged_in = True
    zone = {"device_name": "Hitachi PAC", "room_name": "Étage", "device_id": 1709, "room_id": 394, "zone_id": 1, "parent_id": 6996, "alarm_code": 19}
    zone["alarm_unit"] = {"yutaki": True, "model_code": 0, "iu_address": 0}
    api.async_get_elements_data = AsyncMock(return_value={"sensors": [zone], "common_data": {"name": "Home"}})
    # an S80: alarm 19 has its own text there
    devices = {"data": [{"indoors": [{"id": 6996, "heatingStatus": {"unitModel": 2}}]}]}
    api.async_get_installation_devices_data = AsyncMock(return_value=devices)
    alarm = {"id": 905203, "unitId": 6996, "code": 18, "createdAt": 1, "createdAtString": "2026-11-29 18:26:33", "recoveredAtString": "1980-01-01 00:00:00"}
    api.async_get_installation_alarms = AsyncMock(return_value={"status": "success", "data": [alarm]})
    # also read by each poll, and not mocked they would open a connection
    api.async_get_installations = AsyncMock(return_value=None)
    api.async_get_power_data = AsyncMock(return_value=None)
    api.load_translations = AsyncMock()

    hass.services = MagicMock()
    hass.services.async_call = AsyncMock()
    coordinator = CSNetHomeCoordinator(hass, 60, "test_entry", filtered_alarm_codes="")
    coordinator.api = api
    await coordinator._async_update_data()

    sensor = coordinator.get_sensors_data()[0]
    assert sensor["alarm_message"] == french["WaterModuleAlarm.19.s80"]
    assert sensor["alarm_details"]["troubleshooting_urls"][0].endswith("/FR/YUTAKI_19-1.jpg")

    messages = {call.args[2]["notification_id"]: call.args[2]["message"] for call in hass.services.async_call.call_args_list}
    zone_message = messages["csnet_home_alarm_1709-394-1"]
    assert zone_message.startswith("**Code alarme 19**\n(Unité intérieure) " + french["WaterModuleAlarm.19.s80"].split("\n")[0])
    assert "Appareil : Hitachi PAC | Pièce : Étage" in zone_message
    installation_message = messages["csnet_home_inst_alarm_905203"]
    assert installation_message.splitlines()[:5] == [
        "**Code alarme 18**",
        "(Unité intérieure) Anomalie de la sonde auxiliaire 1",
        "Unité : Hitachi PAC (6996)",
        "Depuis : 2026-11-29 18:26:33",
        "ID de l'alarme d'installation : 905203",
    ]
    assert "[Dépannage](https://www.csnetmanager.com/images/troubleshooting/yutaki/FR/YUTAKI_18.jpg)" in installation_message
    titles = {call.args[2]["notification_id"]: call.args[2]["title"] for call in hass.services.async_call.call_args_list}
    assert titles == {"csnet_home_alarm_1709-394-1": "Alarme de l'appareil Hitachi", "csnet_home_inst_alarm_905203": "Alarme de l'installation CSNet Home"}


@pytest.mark.parametrize("language", [language for language in CARD_LANGUAGES if language != "auto"])
def test_notification_texts_exist_in_every_language(language):
    """Every notification text is translated, with the same placeholders as in English."""
    english = NOTIFICATION_TEXTS["en"]
    texts = NOTIFICATION_TEXTS[language]
    assert set(texts) == set(english)
    for key, text in texts.items():
        assert re.findall(r"{(\w+)}", text) == re.findall(r"{(\w+)}", english[key])


def test_notification_text_falls_back_to_english():
    """A language without texts gets the English ones."""
    assert notification_text("xx", "since", since="today") == "Since: today"
    assert notification_text(None, "unit_id", unit_id=7) == "Unit ID: 7"
