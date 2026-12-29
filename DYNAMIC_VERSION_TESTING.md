# Home Assistant Versions Tested by CI

No Home Assistant version is written in the workflows: each run looks up the current ones on PyPI, so a new release is tested without a change to this repository.

## How the versions are chosen

`scripts/ci/ha_versions.py` reads PyPI and gives:

- `latest`: the newest stable release, and the Python version it requires
- `matrix`: the newest patch of each of the last monthly releases (`--months 2` in the workflows), each with its Python version
- `beta`: the newest pre-release above `latest`, when there is one

`scripts/ci/install_ha.sh` then installs that exact version, with its test harness when the unit tests run, and fails if pip ends up with another one.

## Where they are used

| Workflow | Versions |
|----------|----------|
| `validate.yaml` | `latest`: the full unit tests |
| `smoke-test.yaml` | `matrix`: every module is imported |
| `nightly-compatibility.yaml` | `latest` (unit tests), `matrix` (imports), `beta` (imports and unit tests) |
| `integration-test.yaml` | The last 2 monthly releases and the `latest` Docker image, with its own lookup |

The nightly check opens an issue when it fails, and comments on it on the next runs.

To see what a run would test:

```bash
python3 scripts/ci/ha_versions.py --months 2
```

See [CI_CD_TESTING.md](CI_CD_TESTING.md) for what each workflow checks.
