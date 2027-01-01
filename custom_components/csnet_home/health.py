"""Watching the unit for signs of trouble, from one poll to the next.

Water pressure (low, high, falling), circulation, a compressor that runs
without making heat, water that stays far under its target, and short cycles.
Each check waits for the anomaly to last before it is raised, and is raised
once until it is over.

Ported from the heat pump monitoring of the Homey app homey-csnet by
Volfieldd (https://github.com/Volfieldd/homey-csnet, lib/health.ts, Apache
License 2.0), itself built on this integration's readings. What differs here
comes from the recorded samples of real units:

- the compressor is taken at its frequency (``ouHz``), not at its status flag:
  a Yutaki S2 keeps the compressor and pump flags set while it idles;
- circulation is judged while the compressor runs, for the same reason;
- a pressure of ``PRESSURE_PLAUSIBLE_MAX`` or more is not a reading: a unit without
  a pressure sensor reports a placeholder (4.48 bar on a Yutaki S, 4.0 bar on a
  Yutaki M);
- the heat is looked for on both outlet probes, since the circuit probe reads
  below the return while the unit heats the tank.

Nothing here knows Home Assistant: the coordinator feeds ``HealthMonitor`` the
unit status of each poll, the binary sensors read what is raised.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

from .const import OPST_DHW_ON
from .helpers import status_flags

_LOGGER = logging.getLogger(__name__)

PRESSURE_LOW = "pressure_low"
PRESSURE_DROP = "pressure_drop"
PRESSURE_HIGH = "pressure_high"
CIRCULATION = "circulation"
NO_HEAT = "no_heat"
SLOW_HEATING = "slow_heating"
SHORT_CYCLING = "short_cycling"

# The checks, in the order they are shown
HEALTH_CHECKS = (PRESSURE_LOW, PRESSURE_DROP, PRESSURE_HIGH, CIRCULATION, NO_HEAT, SLOW_HEATING, SHORT_CYCLING)

# How long an anomaly must last before it is raised (seconds)
HEALTH_DELAY_SECONDS = {
    PRESSURE_LOW: 5 * 60,
    PRESSURE_DROP: 10 * 60,
    PRESSURE_HIGH: 10 * 60,
    CIRCULATION: 5 * 60,
    NO_HEAT: 45 * 60,
    SLOW_HEATING: 120 * 60,
    SHORT_CYCLING: 0,
}

# Pressure readings kept to find a drop
PRESSURE_WINDOW_SECONDS = 3 * 3600
# A drop is only looked for once the readings cover this long
PRESSURE_MIN_COVERAGE_SECONDS = 3600
# Pressures are compared at return water temperatures this close (°C): water expands as it warms
PRESSURE_SAME_TEMPERATURE = 3
# From this (bar) on the value is the placeholder of a unit without a pressure sensor (the safety valve opens at 3 bar)
PRESSURE_PLAUSIBLE_MAX = 4.0
# Margin a pressure must pass back over its limit before the problem is over (bar)
PRESSURE_HYSTERESIS = 0.05
# Compressor starts are counted over this long
STARTS_WINDOW_SECONDS = 3600
# Below this difference between outgoing and return water, no heat is made (°C)
NO_HEAT_DELTA = 1
# Slow heating: this far under the target (°C), and over once back within SLOW_HEATING_END_GAP
SLOW_HEATING_GAP = 5
SLOW_HEATING_END_GAP = 2
# After a gap this long between two polls, the anomalies being timed start again
MAX_POLL_GAP_SECONDS = 10 * 60
# CSNet sends -127 or -67 for a temperature probe the unit does not have
MISSING_PROBE_BELOW = -60

# Options (the "monitoring" step of the options flow)
CONF_PRESSURE_MIN = "health_pressure_min"
CONF_PRESSURE_MAX = "health_pressure_max"
CONF_PRESSURE_DROP = "health_pressure_drop"
CONF_FLOW_MIN = "health_flow_min"
CONF_STARTS_PER_HOUR = "health_starts_per_hour"


@dataclass(frozen=True)
class HealthSettings:
    """The thresholds of the checks."""

    pressure_min: float = 1.0  # bar
    pressure_max: float = 2.5  # bar
    pressure_drop: float = 0.2  # bar, within PRESSURE_WINDOW_SECONDS
    flow_min: float = 0.3  # m³/h
    starts_per_hour: int = 6

    @classmethod
    def from_options(cls, options) -> HealthSettings:
        """Return the settings stored in the entry options, the defaults for what is missing or not a number."""
        default = cls()

        def number(key: str, fallback: float) -> float:
            value = options.get(key) if hasattr(options, "get") else None
            if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
                return fallback
            return float(value)

        return cls(
            pressure_min=number(CONF_PRESSURE_MIN, default.pressure_min),
            pressure_max=number(CONF_PRESSURE_MAX, default.pressure_max),
            pressure_drop=number(CONF_PRESSURE_DROP, default.pressure_drop) or default.pressure_drop,
            flow_min=number(CONF_FLOW_MIN, default.flow_min),
            starts_per_hour=int(number(CONF_STARTS_PER_HOUR, default.starts_per_hour)) or default.starts_per_hour,
        )


@dataclass(frozen=True)
class HealthSample:
    """One poll of the unit, as the checks need it. None: the unit does not report it."""

    time: float  # seconds
    pressure: float | None = None  # bar
    flow: float | None = None  # m³/h
    compressor_running: bool | None = None
    defrosting: bool | None = None
    cooling: bool = False
    heating_tank: bool = False
    water_out: float | None = None
    water_in: float | None = None
    water_target: float | None = None


@dataclass
class HealthIssue:
    """A problem raised, with the values that tell it."""

    check: str
    since: float
    values: dict = field(default_factory=dict)


@dataclass(frozen=True)
class _Verdict:
    """What a check says about one poll.

    ``hit``: the anomaly is there (None: cannot tell, the timer is kept).
    ``ok``: a raised problem is over (None: cannot tell yet).
    """

    hit: bool | None = None
    ok: bool | None = None
    values: dict = field(default_factory=dict)


_UNKNOWN = _Verdict()


def _number(value) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value


def _temperature(value) -> float | None:
    number = _number(value)
    return None if number is None or number <= MISSING_PROBE_BELOW else number


def health_sample(heating_status, now: float) -> HealthSample | None:
    """Return what the checks need from the unit status of a poll, or None without a status."""
    if not isinstance(heating_status, dict):
        return None
    raw_pressure = _number(heating_status.get("waterPressure"))
    pressure = None
    if raw_pressure is not None and raw_pressure > 0 and raw_pressure / 50 < PRESSURE_PLAUSIBLE_MAX:
        # fiftieths of a bar, as the water pressure sensor reads it
        pressure = round(raw_pressure / 50, 2)
    raw_flow = _number(heating_status.get("waterFlow"))
    frequency = _number(heating_status.get("ouHz"))
    if frequency is not None and frequency >= 0:
        compressor_running = frequency > 0
    else:
        flags = status_flags(heating_status.get("systemStatus2Flags"))
        compressor_running = bool(flags & (1 << 5)) if flags is not None else None
    defrosting = _number(heating_status.get("defrosting"))
    target = _temperature(heating_status.get("waterTempSetting"))
    outlets = [value for value in (_temperature(heating_status.get(key)) for key in ("waterOutletTemp", "waterOutletHPTemp")) if value is not None]
    return HealthSample(
        time=now,
        pressure=pressure,
        # tenths of m³/h
        flow=None if raw_flow is None or raw_flow < 0 else raw_flow / 10,
        compressor_running=compressor_running,
        defrosting=None if defrosting is None or defrosting < 0 else defrosting >= 1,
        cooling=heating_status.get("mode") == 0,
        heating_tank=heating_status.get("operationStatus") == OPST_DHW_ON,
        # the heat shows on either probe, depending on what the unit heats
        water_out=max(outlets) if outlets else None,
        water_in=_temperature(heating_status.get("waterInletTemp")),
        water_target=target if target is not None and target > 0 else None,
    )


def _making_heat(sample: HealthSample) -> bool | None:
    """Return True when the compressor makes heat now: running, not defrosting, not cooling. None when unknown."""
    if sample.cooling:
        return False
    if sample.compressor_running is None or sample.defrosting:
        return None
    return sample.compressor_running


class HealthMonitor:
    """The checks of one unit and what they have raised."""

    def __init__(self, settings: HealthSettings | None = None) -> None:
        """Start with nothing raised."""
        self.settings = settings or HealthSettings()
        # problems raised and not over yet, by check
        self.active: dict[str, HealthIssue] = {}
        # checks the unit has reported the readings for
        self.supported: set[str] = set()
        # when each anomaly was first seen, before it is raised
        self._seen: dict[str, float] = {}
        # recent pressures: (time, pressure, return water temperature)
        self._pressures: list[tuple[float, float, float | None]] = []
        self._starts: list[float] = []
        self._compressor: bool | None = None
        self._counting_since: float | None = None
        self._last_time: float | None = None

    def is_raised(self, check: str) -> bool:
        """Return True while the problem of this check goes on."""
        return check in self.active

    def update(self, sample: HealthSample | None) -> tuple[list[HealthIssue], list[HealthIssue]]:
        """Take one poll into account and return the problems it raised and the ones it ended.

        Without a sample (no unit status, or a gateway that stopped talking
        to CSNet and whose values are old) nothing is judged.
        """
        if sample is None:
            return [], []
        if self._last_time is not None and sample.time - self._last_time > MAX_POLL_GAP_SECONDS:
            # not watched in between: an anomaly seen before the gap did not last through it for sure
            self._seen.clear()
            self._compressor = None
        self._last_time = sample.time

        # the drop is measured against the readings before this one
        verdicts = {PRESSURE_DROP: self._pressure_drop(sample)}
        self._remember(sample)
        verdicts[PRESSURE_LOW] = self._pressure_low(sample)
        verdicts[PRESSURE_HIGH] = self._pressure_high(sample)
        verdicts[CIRCULATION] = self._circulation(sample)
        verdicts[NO_HEAT] = self._no_heat(sample)
        verdicts[SLOW_HEATING] = self._slow_heating(sample)
        verdicts[SHORT_CYCLING] = self._short_cycling(sample)
        self._note_supported(sample)

        raised: list[HealthIssue] = []
        resolved: list[HealthIssue] = []
        for check in HEALTH_CHECKS:
            verdict = verdicts[check]
            issue = self.active.get(check)
            if issue is not None:
                issue.values.update(verdict.values)
                if verdict.ok is True:
                    del self.active[check]
                    self._seen.pop(check, None)
                    resolved.append(issue)
                continue
            if verdict.hit is False:
                self._seen.pop(check, None)
            if verdict.hit is not True:
                continue
            since = self._seen.setdefault(check, sample.time)
            if sample.time - since >= HEALTH_DELAY_SECONDS[check]:
                issue = HealthIssue(check, sample.time, dict(verdict.values))
                self.active[check] = issue
                del self._seen[check]
                raised.append(issue)
        for issue in raised:
            _LOGGER.warning("Heat pump monitoring: %s raised (%s)", issue.check, issue.values)
        for issue in resolved:
            _LOGGER.info("Heat pump monitoring: %s is over (%s)", issue.check, issue.values)
        return raised, resolved

    def _note_supported(self, sample: HealthSample) -> None:
        """Remember which checks the unit gives the readings for."""
        if sample.pressure is not None:
            self.supported.update((PRESSURE_LOW, PRESSURE_DROP, PRESSURE_HIGH))
        if sample.compressor_running is not None:
            self.supported.add(SHORT_CYCLING)
            if sample.flow is not None:
                self.supported.add(CIRCULATION)
            if sample.water_out is not None and sample.water_in is not None:
                self.supported.add(NO_HEAT)
            if sample.water_out is not None and sample.water_target is not None:
                self.supported.add(SLOW_HEATING)

    def _remember(self, sample: HealthSample) -> None:
        """Remember this poll's pressure and compressor start; forget what is too old."""
        if sample.pressure is None:
            # a placeholder instead of a reading: what came before is not comparable to what comes next
            self._pressures.clear()
        else:
            self._pressures = [item for item in self._pressures if sample.time - item[0] <= PRESSURE_WINDOW_SECONDS and item[0] < sample.time]
            self._pressures.append((sample.time, sample.pressure, sample.water_in))

        self._starts = [time for time in self._starts if sample.time - time < STARTS_WINDOW_SECONDS]
        if self._compressor is False and sample.compressor_running is True:
            self._starts.append(sample.time)
        self._compressor = sample.compressor_running
        if sample.compressor_running is None:
            self._counting_since = None
        elif self._counting_since is None:
            self._counting_since = sample.time

    def _pressure_low(self, sample: HealthSample) -> _Verdict:
        if sample.pressure is None:
            return _UNKNOWN
        limit = self.settings.pressure_min
        return _Verdict(sample.pressure < limit, sample.pressure >= limit + PRESSURE_HYSTERESIS, {"pressure": sample.pressure, "limit": limit})

    def _pressure_high(self, sample: HealthSample) -> _Verdict:
        if sample.pressure is None:
            return _UNKNOWN
        limit = self.settings.pressure_max
        return _Verdict(sample.pressure > limit, sample.pressure <= limit - PRESSURE_HYSTERESIS, {"pressure": sample.pressure, "limit": limit})

    def pressure_reference(self, sample: HealthSample) -> float | None:
        """Return the highest recent pressure at a comparable water temperature, or None when the readings do not cover long enough."""
        if not self._pressures or sample.time - self._pressures[0][0] < PRESSURE_MIN_COVERAGE_SECONDS:
            return None
        comparable = [
            pressure
            for _, pressure, water_in in self._pressures
            if water_in is None or sample.water_in is None or abs(water_in - sample.water_in) <= PRESSURE_SAME_TEMPERATURE
        ]
        return max(comparable) if comparable else None

    def _pressure_drop(self, sample: HealthSample) -> _Verdict:
        if sample.pressure is None:
            return _UNKNOWN
        drop = self.settings.pressure_drop
        raised = self.active.get(PRESSURE_DROP)
        if raised is not None:
            # over once the pressure is back near where it was before the drop
            reference = raised.values.get("reference", sample.pressure)
            return _Verdict(None, sample.pressure >= reference - drop / 2, {"pressure": sample.pressure, "drop": round(reference - sample.pressure, 2)})
        reference = self.pressure_reference(sample)
        if reference is None:
            return _UNKNOWN
        fallen = round(reference - sample.pressure, 2)
        return _Verdict(fallen >= drop, None, {"pressure": sample.pressure, "reference": reference, "drop": fallen})

    def _circulation(self, sample: HealthSample) -> _Verdict:
        if sample.compressor_running is None or sample.flow is None:
            return _UNKNOWN
        values = {"flow": sample.flow, "limit": self.settings.flow_min}
        if not sample.compressor_running:
            return _Verdict(False, None, values)
        return _Verdict(sample.flow < self.settings.flow_min, sample.flow >= self.settings.flow_min, values)

    @staticmethod
    def _no_heat(sample: HealthSample) -> _Verdict:
        making = _making_heat(sample)
        if making is False:
            return _Verdict(False)
        if making is None or sample.water_out is None or sample.water_in is None:
            return _UNKNOWN
        delta = round(sample.water_out - sample.water_in, 1)
        return _Verdict(delta < NO_HEAT_DELTA, delta >= NO_HEAT_DELTA * 2, {"delta": delta})

    @staticmethod
    def _slow_heating(sample: HealthSample) -> _Verdict:
        making = _making_heat(sample)
        if making is False:
            return _Verdict(False)
        # the water target is the circuits': it says nothing while the unit heats the tank
        if making is None or sample.heating_tank or sample.water_out is None or sample.water_target is None:
            return _UNKNOWN
        values = {"temperature": sample.water_out, "target": sample.water_target}
        return _Verdict(sample.water_out < sample.water_target - SLOW_HEATING_GAP, sample.water_out >= sample.water_target - SLOW_HEATING_END_GAP, values)

    def _short_cycling(self, sample: HealthSample) -> _Verdict:
        starts = len(self._starts)
        values = {"starts": starts, "limit": self.settings.starts_per_hour}
        if starts > self.settings.starts_per_hour:
            return _Verdict(True, False, values)
        counted = self._counting_since is not None and sample.time - self._counting_since >= STARTS_WINDOW_SECONDS
        return _Verdict(False if counted else None, True if counted else None, values)
