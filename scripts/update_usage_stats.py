#!/usr/bin/env python3
"""Add today's number of installations to the usage file the documentation site reads.

    python scripts/update_usage_stats.py docs/assets/usage.json

Home Assistant publishes how many installations run each custom integration, among those that share their
analytics. It keeps no history for them and sends no CORS header, so a browser cannot read them from the site:
usage-stats.yaml runs this once a day and keeps the result on the usage-data branch. The readings before
December 2026 come from the Internet Archive's copies of the same file. Only the standard library is used.
"""

from __future__ import annotations

import argparse
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SOURCE_URL = "https://analytics.home-assistant.io/custom_integrations.json"
DOMAIN = "csnet_home"


def fetch() -> dict:
    """Return the published figures of every custom integration."""
    request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "csnet-home-usage-stats"})
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 - fixed https URL
        return json.load(response)


def update(stats: dict, published: dict, today: str) -> dict:
    """Return the usage file with today's reading; a second run on the same day replaces the first.

    Raises ValueError when the integration is missing or empty, so a bad answer never becomes a drop to zero.
    """
    entry = published.get(DOMAIN) or {}
    total, versions = entry.get("total"), entry.get("versions")
    if not isinstance(total, int) or total <= 0 or not isinstance(versions, dict) or not versions:
        raise ValueError(f"No usable figures for {DOMAIN} in {SOURCE_URL}")
    history = [reading for reading in stats.get("history", []) if reading["date"] != today]
    history.append({"date": today, "total": total})
    history.sort(key=lambda reading: reading["date"])
    return {"source": SOURCE_URL, "updated": today, "total": total, "versions": versions, "history": history}


def main() -> None:
    """Update the file given on the command line."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", type=Path)
    path = parser.parse_args().file
    stats = update(json.loads(path.read_text(encoding="utf-8")), fetch(), datetime.now(timezone.utc).date().isoformat())
    path.write_text(json.dumps(stats, indent=1) + "\n", encoding="utf-8")
    print(f"{stats['updated']}: {stats['total']} installations, {len(stats['history'])} readings")


if __name__ == "__main__":
    main()
