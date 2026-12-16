"""Custom factories must not inherit Policy resources or instantiate on preflight."""

import json
import sys
from types import ModuleType

from event_trigger.validation import validate


def test_generic_provider_preflight_needs_no_policy_paths(tmp_path, monkeypatch):
    provider = ModuleType("external_fixture")

    def forbidden(*args, **kwargs):
        raise AssertionError("Preflight must not construct models or scenes")

    provider.model = provider.environment = forbidden
    monkeypatch.setitem(sys.modules, provider.__name__, provider)
    config = tmp_path / "provider.json"
    config.write_text(
        json.dumps(
            dict(
                policy=dict(factory="external_fixture:model"),
                monitor=dict(factory="event_trigger.bindings:attached_monitor"),
                environment=dict(factory="external_fixture:environment"),
            )
        )
    )
    result = validate(config=config, synthetic=False)
    assert result["ok"], result["failures"]
    assert result["external_resources"] == {}
    assert result["external_models_initialized"] is False
    assert result["environment"] == dict(bundled=False, initialized=False)
