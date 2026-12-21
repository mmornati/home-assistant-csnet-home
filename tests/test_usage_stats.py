"""Tests for the script behind the installation figures of the documentation site."""

import importlib.util
from pathlib import Path

import pytest

_SPEC = importlib.util.spec_from_file_location("update_usage_stats", Path(__file__).parent.parent / "scripts" / "update_usage_stats.py")
usage_stats = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(usage_stats)

HISTORY = {"history": [{"date": "2026-11-12", "total": 58}]}


def _published(total, versions=None):
    return {"csnet_home": {"total": total, "versions": versions or {"2.28.0": total}}, "other": {"total": 9, "versions": {}}}


def test_adds_a_reading_and_keeps_the_past():
    """A new day is added after the readings already there."""
    stats = usage_stats.update(HISTORY, _published(68), "2026-12-21")
    assert stats["total"] == 68
    assert stats["versions"] == {"2.28.0": 68}
    assert stats["history"] == [{"date": "2026-11-12", "total": 58}, {"date": "2026-12-21", "total": 68}]


def test_second_run_of_the_day_replaces_the_first():
    """Starting the workflow by hand does not add a second reading for the day."""
    first = usage_stats.update(HISTORY, _published(68), "2026-12-21")
    second = usage_stats.update(first, _published(70), "2026-12-21")
    assert [reading["total"] for reading in second["history"]] == [58, 70]


@pytest.mark.parametrize("published", [{}, {"csnet_home": {}}, _published(0), {"csnet_home": {"total": 5}}, {"csnet_home": {"total": 5, "versions": {}}}])
def test_refuses_an_answer_without_figures(published):
    """A missing entry fails the run rather than recording a drop to zero."""
    with pytest.raises(ValueError):
        usage_stats.update(HISTORY, published, "2026-12-21")
