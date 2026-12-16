# Model configuration

Set the policy and monitor paths in the provider configuration.

## Policy

`system0.options.run_dir` contains:

- `config.yaml`: an edited copy of `policy/configs/train.yaml` with the same architecture and processor settings used during training.
- `dataset_stats.json`: the training normalization statistics, in the schema accepted by `policy.datasets.lerobot.utils.normalizer.load_dataset_stats_from_json`.

`system0.options.checkpoint_path` points to a tensor checkpoint containing `mot`, `proprio_encoder`, `step` and `torch_dtype`. The loader validates the tensors and expects bfloat16 parameters. For files named `step_N.pt`, it also checks that `N` matches the stored step.

Set `POLICY_MODEL_ROOT` or `system0.asset_root` to the foundation asset root. With the supplied configuration, local assets are resolved beneath that root:

```text
DiffSynth-Studio/Wan-Series-Converted-Safetensors/
  models_t5_umt5-xxl-enc-bf16.safetensors
  Wan2.2_VAE.safetensors
Wan-AI/Wan2.1-T2V-1.3B/
  google/umt5-xxl/                 # tokenizer files
Wan-AI/Wan2.2-TI2V-5B/
  diffusion_pytorch_model*.safetensors  # needed for training initialization
```

Setting `redirect_common_files: false` resolves the VAE and text encoder under `model_id` instead. For training, set `model.action_dit_pretrained_path` to the action expert initialization checkpoint. Inference loads the trained action expert from the policy checkpoint.

The provider encodes the monitor's current subtask on demand with the T5 encoder.

## Monitor

`system0.options.monitor_checkpoint` points to a local checkpoint directory containing the safetensors shards, model configuration and processor/tokenizer files. `system0.options.progress_run_config` points to an edited `monitor/configs/train.yaml` or the `monitor.yaml` emitted by training. The monitor uses ten C51 progress bins and a tied binary event readout.

The policy and monitor subprocess use separate CUDA devices in the included provider. Override `MONITOR_PYTHON` with an absolute executable path to isolate their environments. The selected worker requires FlashAttention 2. Direct Python monitor construction can use SDPA for offline inspection and component tests.
