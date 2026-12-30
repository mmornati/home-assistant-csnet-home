"""The costs the dashboard cards show with peak and off-peak tariffs (issue #346).

The cards are plain JavaScript: tests/js/card_costs.js runs them in Node with
known statistics, and these tests check what they show.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

from custom_components.csnet_home.dashboard import CARDS_FILE, FRONTEND_DIR

NODE = shutil.which("node")
SCRIPT = Path(__file__).parent / "js" / "card_costs.js"

pytestmark = pytest.mark.skipif(NODE is None, reason="Node.js runs the cards' code")


@pytest.fixture(scope="module", name="shown")
def fixture_shown():
    """Return what the cards show for each configuration of the script."""
    env = {**os.environ, "TZ": "Europe/Paris"}
    result = subprocess.run([NODE, str(SCRIPT), str(FRONTEND_DIR / CARDS_FILE)], capture_output=True, text=True, timeout=60, check=False, env=env)
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def test_costs_are_what_the_heat_pump_paid(shown):
    """Each hour of the heat pump's meter at the tariff of that hour, not at the home's share of each tariff."""
    # 12 kWh off-peak at 0.10 and 4.5 at peak at 0.30, two of these hours without any purchase from the grid
    assert shown["tariffs"]["today"]["value"] == "2.55"
    assert shown["tariffs"]["price"] == "0.155"
    # 19 days at 12 x 0.10 + 9 x 0.30, and today
    assert shown["tariffs"]["month"]["value"] == "76.65"


def test_without_a_meter_each_cost_uses_the_homes_tariffs_of_its_period(shown):
    """No meter to follow by the hour: the home's share of each tariff, today's for today and the month's for the month."""
    assert shown["no_meter"]["today"]["value"] == "2.08"  # 10 kWh at (6 x 0.10 + 7 x 0.30) / 13
    assert shown["no_meter"]["month"]["value"] == "2.44"  # 10 kWh at (19 days x 5.40 + 2.70) / 431


def test_a_price_entity_that_follows_the_tariff_counts_at_its_past_values(shown):
    """0.30 now, but 0.10 last night: the same costs as with one counter per tariff."""
    assert shown["price_entity"] == shown["tariffs"]
    assert shown["kpi_price_entity"] == shown["kpi"]


def test_a_price_set_on_the_card_still_wins(shown):
    """A price of the card applies to every hour."""
    assert shown["own_price"]["today"]["value"] == "3.30"
    assert shown["own_price"]["month"]["value"] == "83.10"


def test_cost_entities_are_shown_as_they_are(shown):
    """The user's cost entities replace the calculation, with their unit or else the currency, and open on a click."""
    assert shown["own_costs"]["today"] == {"entity": "sensor.my_cost_today", "value": "1.23", "unit": "€"}
    assert shown["own_costs"]["month"] == {"entity": "sensor.my_cost_month", "value": "45.60", "unit": "EUR"}
    assert shown["own_costs"]["price"] is None


def test_one_cost_entity_leaves_the_other_cost_calculated(shown):
    """Only the month from an entity: today is still calculated, with its price."""
    assert shown["own_month_only"]["today"]["value"] == "2.55"
    assert shown["own_month_only"]["month"]["value"] == "45.60"
    assert shown["own_month_only"]["price"] == "0.155"


def test_a_cost_entity_without_a_value_shows_a_dash(shown):
    """No calculated figure takes the place of the user's own cost."""
    assert shown["lost_cost"]["today"] == {"entity": "sensor.lost", "value": "–", "unit": "EUR"}


def test_the_current_tariff_is_shown_when_it_has_a_value(shown):
    """The user's tariff entity as it says it, and nothing without one or while it is unavailable."""
    assert shown["tariff"] == '<div class="tariff" data-entity="sensor.tariff">HEURE &lt;PLEINE&gt;</div>'
    assert shown["lost_tariff"] is None
    assert shown["tariffs"]["tariff"] is None


def test_energy_kpis_price_each_day_by_the_hour(shown):
    """A past day at what the heat pump paid, unless legacy_price is set for past days."""
    assert shown["kpi"]["before"] == pytest.approx(3.9 / 21)
    assert shown["kpi"]["today"] == pytest.approx(2.55 / 16.5)
    assert shown["kpi_legacy"]["before"] is None


def test_energy_signature_uses_the_last_seven_full_days(shown):
    """Whole days are priced as whole days, not as the hours of today so far."""
    assert shown["signature_price"] == pytest.approx(3.9 / 21)


def test_hours_without_grid_statistics_do_not_take_another_hours_tariff(shown):
    """Counters added on the 18th at 10:00: the price is the average of the hours they cover, not the first one's for the days before."""
    # from 18 Nov 10:00 to 20 Nov 15:00: 24 kWh off-peak at 0.10 and 20.5 at peak at 0.30
    average = (24 * 0.10 + 20.5 * 0.30) / 44.5
    assert float(shown["late_counters"]["month"]["value"]) == pytest.approx((19 * 21 + 16.5) * average, abs=0.01)
    assert shown["late_counters"]["today"] == shown["tariffs"]["today"]


def test_a_tariff_without_a_price_gives_no_cost(shown):
    """The peak price is unavailable: no cost shown, not everything at the off-peak price."""
    assert shown["lost_price"]["today"] is None
    assert shown["lost_price"]["month"] is None


def test_energy_kpis_follow_a_price_that_comes_back_or_is_corrected(shown):
    """The past days' statistics are kept, not the prices they were first counted with."""
    lost, back = shown["kpi_price_back"]
    assert lost is None
    assert back == pytest.approx(3.9 / 21)
    before, corrected = shown["kpi_price_corrected"]
    assert before == pytest.approx(3.9 / 21)
    assert corrected == pytest.approx((12 * 0.10 + 9 * 0.50) / 21)


def test_a_price_entity_without_history_stays_live(shown):
    """Nothing to look up in the past: the entity's current value, followed as it changes."""
    assert shown["price_without_history"] == [{"entity": "sensor.price_hp"}] * 2


def test_energy_kpis_share_out_the_past_days_of_a_unit_with_one_use(shown):
    """No heat sensor per use, as the unit only heats: its past electricity is heating, not all standby."""
    assert shown["split_heating"] == {"elec_heat": 16, "elec_dhw": 0, "elec_stby": 5, "elec_unknown": 0, "heat_heat": 48, "heat_dhw": 0}
    # a Yutampo only makes hot water
    assert shown["split_hot_water"] == {"elec_heat": 0, "elec_dhw": 16, "elec_stby": 5, "elec_unknown": 0, "heat_heat": 0, "heat_dhw": 48}


def test_energy_kpis_share_out_the_year_of_a_unit_with_one_use(shown):
    """The year view adds up the same days: most of the month is heating."""
    year = shown["split_heating_year"]
    assert year["elec_heat"] > 3 * year["elec_stby"] > 0


def test_energy_kpis_keep_the_heat_sensors_per_use(shown):
    """With a sensor per use, the whole heat never stands in for one of them."""
    assert shown["split_by_use"] == {"elec_heat": 0, "elec_dhw": 4, "elec_stby": 17, "elec_unknown": 0, "heat_heat": 0, "heat_dhw": 12}


def test_energy_kpis_do_not_call_standby_what_they_do_not_know(shown):
    """Days before the heat sensor existed are of unknown use; a day without any heat really is standby."""
    no_heat = {"elec_heat": 0, "elec_dhw": 0, "heat_heat": 0, "heat_dhw": 0}
    assert shown["split_no_heat_yet"] == {**no_heat, "elec_stby": 0, "elec_unknown": 21}
    assert shown["split_idle"] == {**no_heat, "elec_stby": 21, "elec_unknown": 0}


def test_energy_kpis_count_the_cop_on_days_with_both_heat_and_electricity(shown):
    """Heat recorded since 16 November only: the COP of the year leaves out the electricity of the months before."""
    year = shown["cop_year"]
    # four full days of 48 kWh for 21, and today's 30 for 16.5
    assert year["curCop"] == pytest.approx(222 / 100.5)
    assert year["freeH"] == pytest.approx(222 - 100.5)
    assert (year["copDays"], year["copPartial"]) == (5, True)
    # the electricity itself still counts in full, and the months without heat have no COP
    assert year["curE"] > 6000
    assert year["cops"] == [None] * 10 + [pytest.approx(222 / 100.5), None]


def test_energy_kpis_cop_of_a_week_the_heat_sensor_started_in(shown):
    """Same for the days before the sensor; a week known in full is as before, without the note."""
    assert shown["cop_week"]["curCop"] == pytest.approx(126 / 58.5)
    assert (shown["cop_week"]["copDays"], shown["cop_week"]["copPartial"]) == (3, True)
    assert shown["cop_week"]["cops"][:2] == [None, None]
    assert shown["cop_week_full"]["curCop"] == pytest.approx(222 / 100.5)
    assert shown["cop_week_full"]["copPartial"] is False
