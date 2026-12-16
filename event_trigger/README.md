# Event Trigger

Event Trigger schedules reviews, checks proposed actions, records execution, and commits subtask transitions. The policy, monitor, and environment connect through the [component interfaces](docs/INTERFACES.md).

## Install

Run these commands from `event_trigger/` with Python 3.10 or later.

```bash
python -m pip install '.[test]'
event-trigger inspect --schema
```

The package installs runtime resources under `share/event-trigger`. The command `python -m event_trigger.launcher.cli` is equivalent to `event-trigger`. Set `EVENT_TRIGGER_PYTHON` to select the interpreter for `bin/event-trigger`.

## Configure and run

Copy `config/providers.example.json` outside the source tree and supply local paths for policy assets, monitor assets and an environment factory. `config/providers.generic.example.json` documents the interface for custom providers.

```bash
export EVENT_TRIGGER_CONFIG=/external/deployment/providers.json
export EVENT_TRIGGER_RUNS=/external/runs
event-trigger doctor --config "$EVENT_TRIGGER_CONFIG"
event-trigger plan --task episode --seed 100000 --episode-index 0
```

`doctor` validates the installation and provider configuration. `plan` prints the episode configuration. `run` freezes the controller and starts the environment. The local channel waits for actor decisions. The app-server transport requires an executable and credentials.

## Reference

- [Architecture](docs/ARCHITECTURE.md)
- [Component interfaces](docs/INTERFACES.md)
- [Model configuration](docs/ASSETS.md)
- [Actor transport](docs/CODEX_INTERFACE.md)
- [Runtime review instructions](docs/SKILLS.md)

## Development and packaging

Regenerate the manifests after changing source or runtime resources. Building the wheel requires the `build` package.

```bash
python tools/seal_package.py
python tools/check_independence.py
python -m pytest tests -q
python -m build
```

See [NOTICE.md](NOTICE.md) for attribution.
