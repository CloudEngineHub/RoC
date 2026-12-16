"""External component initialization; no policy or scheduling decisions."""

from importlib import import_module
from copy import deepcopy
from pathlib import Path
import os
import sys
from typing import Any

_settings: dict[str, Any] | None = None
_resident_models = None


class ComponentInterface:
    def __init__(self, backend):
        object.__setattr__(self, "_backend", backend)

    def __getattr__(self, name):
        return getattr(object.__getattribute__(self, "_backend"), name)

    def __setattr__(self, name, value):
        setattr(object.__getattribute__(self, "_backend"), name, value)


class MonitorInterface(ComponentInterface):
    """Monitor interface for progress estimation and subtask memory."""


class PolicyInterface(ComponentInterface):
    def reset_episode(self, episode_index):
        if type(episode_index) is not int or episode_index < 0:
            raise ValueError("A nonnegative explicit episode index is required")
        raw = object.__getattribute__(self, "_backend")
        reset = getattr(raw, "reset_episode", None)
        if callable(reset):
            reset(episode_index)
        elif hasattr(raw, "episode_index"):
            # Counter-based adapters increment this value exactly once in reset.
            # Assign the selected cohort index, never the worker-local ordinal.
            raw.finish_episode()
            raw.episode_index = episode_index - 1
            raw.reset()
            if raw.episode_index != episode_index:
                raise RuntimeError(
                    "Policy reset did not preserve the explicit episode index"
                )
        else:
            raise TypeError(
                "Resident Policy requires reset_episode(index) or an incrementing episode_index"
            )

    def __setattr__(self, name, value):
        if name == "conditioner":
            type(self).conditioner.fset(self, value)
        else:
            super().__setattr__(name, value)

    @property
    def conditioner(self):
        raw = object.__getattribute__(self, "_backend").conditioner
        return raw if isinstance(raw, MonitorInterface) else MonitorInterface(raw)

    @conditioner.setter
    def conditioner(self, value):
        raw = value._backend if isinstance(value, MonitorInterface) else value
        object.__getattribute__(self, "_backend").conditioner = raw


def factory(locator):
    module_name, separator, symbol = locator.partition(":")
    if not separator or not module_name or not symbol:
        raise ValueError("Component factory must have the form module:symbol")
    value = import_module(module_name)
    for name in symbol.split("."):
        value = getattr(value, name)
    if not callable(value):
        raise TypeError("Configured component factory is not callable")
    return value


def configure(settings):
    global _settings
    if "press_depth_extension" in settings:
        raise ValueError(
            "press_depth_extension was removed; actor-selected low-point corrections remain available"
        )
    for name in ("policy", "monitor", "environment"):
        if name not in settings or "factory" not in settings[name]:
            raise ValueError(f"Missing explicit {name} factory")
    if settings["monitor"].get("language_generation", "etg_first") != "etg_first":
        raise ValueError("Monitor language_generation must be etg_first")
    _settings = settings
    for path in python_paths():
        if path not in sys.path:
            sys.path.insert(0, path)


def python_paths():
    return [
        str(Path(p).expanduser().resolve())
        for p in configuration().get("python_paths", [])
    ]


def prepare_environment():
    settings = configuration()
    assets = settings["policy"].get("asset_root")
    if assets:
        os.environ["DIFFSYNTH_MODEL_BASE_PATH"] = str(
            Path(assets).expanduser().resolve()
        )
    for name in ("policy", "monitor", "environment"):
        for key, value in settings[name].get("env", {}).items():
            os.environ[key] = str(value)


def configuration():
    if _settings is None:
        raise RuntimeError(
            "Configure all external component interfaces before starting"
        )
    return _settings


def attached_monitor(*, policy, options):
    """Expose the exact conditioner already attached by a model provider."""
    del options
    return policy.conditioner


def create_policy(usr_args):
    settings = configuration()
    arguments = dict(usr_args)
    overrides = settings["policy"].get("options", {})
    stride = overrides.get("progress_stride", arguments.get("progress_stride", 1))
    if type(stride) is not int or stride not in (1, 2):
        raise ValueError("progress_stride must be 1 or 2 source frames")
    denoise_steps = overrides.get(
        "num_inference_steps", arguments.get("num_inference_steps", 10)
    )
    if type(denoise_steps) is not int or denoise_steps not in (10, 50):
        raise ValueError("num_inference_steps must be 10 or 50")
    fixed = dict(
        action_horizon=32,
        replan_steps=32,
        num_inference_steps=denoise_steps,
        inference_seed=42,
        use_action_ensembler=False,
        jpeg_parity=True,
        progress_overlays=False,
        max_progress_new_tokens=96,
        transition_confirm_observations=1,
        numeric_progress_eval_mode="raw",
        terminal_subtask_mode="raw",
        event_memory_mask_mode="none",
    )
    for key, value in fixed.items():
        if key in overrides and overrides[key] != value:
            raise ValueError(f"{key} differs from the packaged control contract")
    arguments.update(overrides)
    arguments["progress_stride"] = stride
    arguments["num_inference_steps"] = denoise_steps
    if _resident_models is not None:
        identity_settings = deepcopy(settings)
        identity_settings["policy"].get("options", {}).pop(
            "provider_receipt_path", None
        )
        key = dict(
            settings=identity_settings,
            arguments={
                k: v
                for k, v in arguments.items()
                if k not in ("episode_index_offset", "provider_receipt_path")
            },
        )
        return _resident_models.acquire(
            key, lambda: _create_policy(settings, arguments, stride)
        )
    return _create_policy(settings, arguments, stride)


def _create_policy(settings, arguments, stride):
    raw = factory(settings["policy"]["factory"])(arguments)
    head = factory(settings["monitor"]["factory"])(
        policy=raw, options=dict(settings["monitor"].get("options", {}))
    )
    if head is not raw.conditioner:
        raw.conditioner = head
    wrapped = PolicyInterface(raw)
    from .interfaces import check_policy, check_monitor

    try:
        check_policy(wrapped)
        check_monitor(wrapped.conditioner)
        if wrapped.progress_stride != stride:
            raise RuntimeError("Policy did not apply the configured progress_stride")
        if stride == 2 and not callable(
            getattr(wrapped, "sync_progress_source_history", None)
        ):
            raise TypeError(
                "Stride2 requires sync_progress_source_history for semantic transactions"
            )
        receipt = wrapped.conditioner.enable_etg_language_gate()
        expected = dict(
            mode="etg_first", numeric_stride=stride, scheduled_language=False
        )
        if not isinstance(receipt, dict) or any(
            receipt.get(k) != v for k, v in expected.items()
        ):
            raise RuntimeError(
                "Monitor did not confirm ETG-first language generation"
            )
    except BaseException:
        try:
            wrapped.conditioner.close()
        except Exception:
            pass
        raise
    wrapped.conditioner.language_generation_receipt = dict(receipt)
    return wrapped


def reset_policy(model, episode_index):
    if _resident_models is not None:
        _resident_models.reset(model, episode_index)
    else:
        model.reset()


def release_policy(model):
    if _resident_models is not None:
        _resident_models.release(model)
    else:
        model.conditioner.close()


def create_environment(output, seed, task_name, **options):
    settings = configuration()["environment"]
    kwargs = dict(record_physics_video=False)
    kwargs.update(options)
    kwargs.update(settings.get("options", {}))
    if kwargs.get("controller_mode") != "guarded":
        raise ValueError("Environment must retain guarded control")
    if type(kwargs.get("record_physics_video")) is not bool:
        raise ValueError("record_physics_video must be a boolean")
    return factory(settings["factory"])(
        Path(settings.get("root", ".")).expanduser().resolve(),
        output,
        seed,
        task_name,
        **kwargs,
    )
