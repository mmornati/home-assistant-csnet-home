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


def test_each_cost_uses_the_tariffs_of_its_own_period(shown):
    """Only peak hours today (0.30), mostly off-peak over the month: the month is not priced at today's 0.30."""
    assert shown["tariffs"]["today"]["value"] == "1.20"  # 4 kWh at 0.30
    assert shown["tariffs"]["price"] == "0.300"
    # 194 kWh, at (24 kWh x 0.30 + 171 kWh x 0.10) / 195 kWh
    assert shown["tariffs"]["month"]["value"] == "24.18"


def test_a_price_set_on_the_card_still_wins(shown):
    """A price of the card applies to today and to the month."""
    assert shown["own_price"]["today"]["value"] == "0.80"
    assert shown["own_price"]["month"]["value"] == "38.80"


def test_cost_entities_are_shown_as_they_are(shown):
    """The user's cost entities replace the calculation, with their unit or else the currency, and open on a click."""
    assert shown["own_costs"]["today"] == {"entity": "sensor.my_cost_today", "value": "1.23", "unit": "€"}
    assert shown["own_costs"]["month"] == {"entity": "sensor.my_cost_month", "value": "45.60", "unit": "EUR"}
    assert shown["own_costs"]["price"] is None


def test_one_cost_entity_leaves_the_other_cost_calculated(shown):
    """Only the month from an entity: today is still calculated, with its price."""
    assert shown["own_month_only"]["today"]["value"] == "1.20"
    assert shown["own_month_only"]["month"]["value"] == "45.60"
    assert shown["own_month_only"]["price"] == "0.300"


def test_a_cost_entity_without_a_value_shows_a_dash(shown):
    """No calculated figure takes the place of the user's own cost."""
    assert shown["lost_cost"]["today"] == {"entity": "sensor.lost", "value": "–", "unit": "EUR"}


def test_energy_kpis_price_each_day_at_its_own_tariffs(shown):
    """A past day uses its own peak and off-peak share, unless legacy_price is set."""
    assert shown["kpi"]["before"] == pytest.approx(0.12)
    assert shown["kpi"]["today"] == pytest.approx(0.30)
    assert shown["kpi_legacy"] == {"before": None, "today": None}


def test_energy_signature_uses_the_last_seven_days(shown):
    """Whole days are priced at the tariffs' share of the last 7 days, not at the hours of today so far."""
    # 7 days at 1 + 9 kWh, and 5 kWh of peak today
    assert shown["signature_price"] == pytest.approx((12 * 0.30 + 63 * 0.10) / 75)
