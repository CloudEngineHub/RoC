# Model configuration

The [provider configuration](../config/providers.example.json) binds the [policy](../../policy/src/policy/provider.py) and [monitor](../../monitor/src/monitor/client.py) to separate CUDA devices.

## Policy

| Field | Role |
| --- | --- |
| `system0.options.run_dir` | `config.yaml` specifies the architecture and processor. `dataset_stats.json` supplies normalization statistics. |
| `system0.options.checkpoint_path` | Policy parameters and training step. The loader checks the recorded step against filenames of the form `step_N.pt`. |
| `model.action_dit_pretrained_path` | Action expert initialization during training. |
| `POLICY_MODEL_ROOT` or `system0.asset_root` | Root directory for the Wan backbone, VAE, T5 encoder, and tokenizer. |

The [loader](../../policy/src/policy/models/wan22/helpers/loader.py) resolves paths relative to the model root.

```text
DiffSynth-Studio/Wan-Series-Converted-Safetensors/
  models_t5_umt5-xxl-enc-bf16.safetensors
  Wan2.2_VAE.safetensors
Wan-AI/Wan2.1-T2V-1.3B/
  google/umt5-xxl/
Wan-AI/Wan2.2-TI2V-5B/
  diffusion_pytorch_model*.safetensors
```

With `redirect_common_files: false`, the VAE and text encoder resolve under `model_id`. T5 encodes the current subtask when the instruction changes.

## Monitor

| Field | Role |
| --- | --- |
| `system0.options.monitor_checkpoint` | Model parameters, configuration, processor, and tokenizer. |
| `system0.options.progress_run_config` | Training configuration from `monitor.yaml` or [`train.yaml`](../../monitor/configs/train.yaml). |
| `MONITOR_PYTHON` | Python interpreter for the monitor worker. |

The worker uses FlashAttention 2. In-process inference defaults to SDPA.
