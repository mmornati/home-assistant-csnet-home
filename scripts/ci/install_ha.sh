#!/usr/bin/env bash
# Install an exact Home Assistant version for CI and fail if pip picked another.
#
# Usage: scripts/ci/install_ha.sh <ha_version> [runtime|tests|tests-newest]
#
#   runtime       HA only (enough for import smoke tests). Default.
#   tests         HA plus pytest-homeassistant, its test harness. Home Assistant
#                 publishes it with each release and beta, under the same version
#                 number. Should it be missing, this prints "harness=pending" to
#                 $GITHUB_OUTPUT, installs HA alone and exits 0. The caller must
#                 then say the tests did not run.
#   tests-newest  Like tests, but when the matching harness is missing, install
#                 the newest stable harness and the HA version it pins. The tests
#                 can always run: "harness" is always "ready".
#
# With tests and tests-newest, $GITHUB_OUTPUT also gets "ha_version", the Home
# Assistant version that is installed. A harness that exists but does not install
# is an error, not a missing one.

set -euo pipefail

HA_VERSION="${1:?usage: install_ha.sh <ha_version> [runtime|tests|tests-newest]}"
MODE="${2:-runtime}"
OUTPUT="${GITHUB_OUTPUT:-/dev/null}"

case "$MODE" in
  runtime | tests | tests-newest) ;;
  *) echo "::error::Unknown mode '${MODE}'"; exit 1 ;;
esac

python -m pip install --upgrade pip

if [ "$MODE" != "runtime" ]; then
  # Prints the harness version to install: the requested one, or the newest stable
  # one when PyPI does not have it. Any other answer than "not found" is an error.
  HARNESS=$(python - "$HA_VERSION" <<'PY'
import json, sys, urllib.error, urllib.request
base, version = "https://pypi.org/pypi/pytest-homeassistant", sys.argv[1]
try:
    with urllib.request.urlopen(f"{base}/{version}/json", timeout=30):  # nosec B310 - fixed https URL
        print(version)
except urllib.error.HTTPError as err:
    if err.code != 404:
        raise
    with urllib.request.urlopen(f"{base}/json", timeout=30) as resp:  # nosec B310 - fixed https URL
        print(json.load(resp)["info"]["version"])
PY
  )

  if [ "$HARNESS" != "$HA_VERSION" ] && [ "$MODE" = "tests" ]; then
    echo "::warning::No test harness for HA ${HA_VERSION} (the newest is for HA ${HARNESS}); unit tests skipped"
    echo "harness=pending" >> "$OUTPUT"
    python -m pip install "homeassistant==${HA_VERSION}"
  else
    if [ "$HARNESS" != "$HA_VERSION" ]; then
      echo "::warning::No test harness for HA ${HA_VERSION}; unit tests run on HA ${HARNESS}, the newest with one"
      HA_VERSION="$HARNESS"
    fi
    # The bluetooth extra pins habluetooth, which the harness patches in every test:
    # without it pip takes the newest one, and a release of it broke all tests (#331).
    python -m pip install \
      "homeassistant==${HA_VERSION}" \
      "pytest-homeassistant[bluetooth]==${HA_VERSION}" \
      pytest-cov
    echo "harness=ready" >> "$OUTPUT"
  fi
  echo "ha_version=${HA_VERSION}" >> "$OUTPUT"
else
  python -m pip install "homeassistant==${HA_VERSION}"
fi

INSTALLED=$(python -c 'from homeassistant.const import __version__; print(__version__)')
if [ "$INSTALLED" != "$HA_VERSION" ]; then
  echo "::error::Requested Home Assistant ${HA_VERSION} but ${INSTALLED} is installed"
  exit 1
fi
echo "Installed Home Assistant ${INSTALLED}"
