# Installation Alarms

How the integration reads and uses the alarm list of CSNet Manager. For users: [Alarm Codes](docs/wiki/Alarm-Codes.md) and [Alarm Sensors](docs/wiki/Sensors-Reference.md#alarm-sensors).

## Reading

- `GET /data/installationalarms?installationId=…&_csrf=…`, in `async_get_installation_alarms()` (`api.py`). The installation ID comes from the answer of `/data/elements`; without one, no request is sent.
- The coordinator asks at most every 5 minutes (`ALARM_POLL_SECONDS`), and again on the next poll after a failure or after an alarm was deleted. In between, and when a request fails, the last list is kept: a failure must not look like "no alarms".

## What is made of it

- The coordinator adds the meaning, origin and service manual pages to each alarm (`alarm_codes.py`), in the language of the integration.
- CSNet never fills in the end date of an alarm. Whether one still goes on is read from what the zones and the gateways report now.
- The **Alarm History** sensor shows the 10 most recent.
- New active alarms create a Home Assistant notification, unless notifications are off or the code is filtered. What was notified is kept across restarts.

The alarm sensors of the zones come from another answer, `/data/elements` (`alarmCode`).

## Deleting

The `csnet_home.delete_alarm` service posts to `/data/deletemyspecificalarm` with the alarm's `id`, which the Alarm History attributes give.

## Tests

`tests/test_alarm_codes.py`, `tests/test_alarm_management.py`, `tests/test_alarm_polling.py`, and the alarm tests of `tests/test_api.py` and `tests/test_coordinator.py`.
