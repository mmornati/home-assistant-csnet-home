#!/usr/bin/env bash
# Install an exact Home Assistant version for CI and fail if pip picked another.
#
# Usage: scripts/ci/install_ha.sh <ha_version> [runtime|tests|tests-newest]
#
#   runtime       HA only (enough for import smoke tests). Default.
#   tests         HA plus the matching pytest-homeassistant-custom-component.
#                 That package pins an exact HA version and can be published
#                 weeks after a HA release. Until it exists this prints
#                 "harness=pending" to $GITHUB_OUTPUT and exits 0 instead of
#                 letting pip fall back to an ancient harness or a different HA
#                 version. The caller must then say the tests did not run.
#   tests-newest  Like tests, but while the matching harness does not exist,
#                 install the newest harness and the HA version it pins. The
#                 tests can always run: "harness" is always "ready".
#
# With tests and tests-newest, $GITHUB_OUTPUT also gets "ha_version", the Home
# Assistant version that is installed.

set -euo pipefail

HA_VERSION="${1:?usage: install_ha.sh <ha_version> [runtime|tests|tests-newest]}"
MODE="${2:-runtime}"
OUTPUT="${GITHUB_OUTPUT:-/dev/null}"
# The harness replaces habluetooth.util.recover_adapter, gone in habluetooth 10
# (20 Dec 2026), and Home Assistant only asks for >=4.0: every test failed at
# setup. To remove once the newest harness works with habluetooth 10.
HABLUETOOTH="habluetooth<10"

case "$MODE" in
  runtime | tests | tests-newest) ;;
  *) echo "::error::Unknown mode '${MODE}'"; exit 1 ;;
esac

python -m pip install --upgrade pip

if [ "$MODE" != "runtime" ]; then
  # The newest harness pins the newest HA it supports. If the requested HA is
  # newer, no harness exists yet: say so now instead of letting pip backtrack
  # through hundreds of harness releases before failing.
  NEWEST_HARNESS=$(python - <<'EOF'
import json, re, urllib.request
url = "https://pypi.org/pypi/pytest-homeassistant-custom-component/json"
with urllib.request.urlopen(url, timeout=30) as resp:  # nosec B310 - fixed https URL
    info = json.load(resp)["info"]
reqs = info["requires_dist"] or []
print(info["version"], next((m.group(1) for r in reqs if (m := re.match(r"homeassistant==([^\s;]+)", r))), ""))
EOF
  )
  read -r HARNESS HARNESS_HA <<< "$NEWEST_HARNESS"
  NEWEST=$(printf '%s\n%s\n' "$HARNESS_HA" "$HA_VERSION" | sort -V | tail -1)
  if [ -n "$HARNESS_HA" ] && [ "$HARNESS_HA" != "$HA_VERSION" ] && [ "$NEWEST" = "$HA_VERSION" ]; then
    READY=false
  elif python -m pip install \
      "homeassistant==${HA_VERSION}" \
      "pytest-homeassistant-custom-component>=0.13" \
      pytest-asyncio pytest-cov "$HABLUETOOTH"; then
    READY=true
  else
    echo "::warning::The test harness for HA ${HA_VERSION} did not install. If pip names habluetooth above, drop the ${HABLUETOOTH} limit in scripts/ci/install_ha.sh and replay.yaml"
    READY=false
  fi

  if [ "$READY" = "false" ] && [ "$MODE" = "tests-newest" ]; then
    if [ -z "$HARNESS_HA" ]; then
      echo "::error::pytest-homeassistant-custom-component ${HARNESS} does not say which Home Assistant it pins"
      exit 1
    fi
    echo "::warning::No test harness for HA ${HA_VERSION} yet; unit tests run on HA ${HARNESS_HA}, the newest with one"
    HA_VERSION="$HARNESS_HA"
    python -m pip install \
      "homeassistant==${HA_VERSION}" \
      "pytest-homeassistant-custom-component==${HARNESS}" \
      pytest-asyncio pytest-cov "$HABLUETOOTH"
    READY=true
  fi

  if [ "$READY" = "true" ]; then
    echo "harness=ready" >> "$OUTPUT"
  else
    echo "::warning::No test harness for HA ${HA_VERSION} yet (the newest supports HA ${HARNESS_HA:-unknown}); unit tests skipped"
    echo "harness=pending" >> "$OUTPUT"
    python -m pip install "homeassistant==${HA_VERSION}"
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
