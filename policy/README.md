# Video and Action Policy

## Demonstration sampling

[`PreparedDataset`](src/policy/data.py) resolves demonstration samples from the `roc.policy.samples.v1` manifest in `data.train.manifest`. A training window pairs 32 actions with observations sampled every four steps from the current frame through step 32. Each sample combines three camera views with joint states and actions normalized using training-set statistics.

## Visual memory

The VAE encodes the episode’s initial frame and a recent frame independently. At step `t`, [`memory_indices`](src/policy/data.py) selects `t - 8` when it falls within the active subtask. A subtask transition masks the recent frame until the new subtask spans that interval.

## Joint training

The [video and action experts](src/policy/models/wan22/policy.py) share attention and positional coordinates. T5 encodes the annotated subtask. The objective is a weighted sum of the video and action prediction losses.

[`policy-train`](src/policy/train.py) passes the [configuration](configs/train.yaml) to [`run_training`](src/policy/runtime.py). `POLICY_MODEL_ROOT` locates the Wan backbone, VAE, and T5 assets. `model.action_dit_pretrained_path` initializes the action expert. Training uses a batch size of 8 and a learning rate of `1e-5`.

The [trainer](src/policy/trainer.py) saves `config.yaml` and checkpoints under `output_dir` by default. A directory in `resume` restores the optimizer and training step. A checkpoint file initializes the model parameters.

## Inference

The policy conditions each action sequence on the accepted subtask. [Visual memory](src/policy/models/wan22/init_recent_kv.py) reuses cached keys and values. The [provider](src/policy/provider.py) loads `dataset_stats.json` for action and state normalization.
