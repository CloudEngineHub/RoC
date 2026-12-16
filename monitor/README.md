# Online Task-State Monitor

## Temporal sampling

[`ProgressDataset`](src/monitor/dataset.py) reads JSONL records of RGB observations, subtask boundaries, progress targets, and completion labels. The [temporal sampler](src/monitor/temporal.py) retains the first observation of the episode, the start frames of up to four completed subtasks, and three observations spanning the active subtask. A mask suppresses repeated and missing frames.

## Initialization and training

The [checkpoint loader](src/monitor/utils/setup_utils.py) initializes the Qwen3-VL backbone and progress head from the pretrained [Robometer](https://arxiv.org/abs/2603.02115) weights specified by `--checkpoint`. The backbone encodes the sampled observations and the ordered list of completed subtasks. The [trainer](src/monitor/trainers/subtask_rbm_trainer.py) combines three losses.

- **Progress.** The dataset projects each continuous target onto the two neighboring bins of a ten-bin C51 distribution.
- **Transition.** A binary head predicts whether to maintain the current subtask or advance.
- **Language.** Assistant-token supervision at initialization and subtask transitions trains the model to generate `current_subtask` and `memory_update`.

[`monitor-train`](src/monitor/train.py) reads `--dataset` and `--config` and writes the model, processor, tokenizer, and `monitor.yaml` to `--output`. The [training configuration](configs/train.yaml) specifies one epoch, a per-device batch size of 4, and a cosine schedule with a peak learning rate of `2e-6`. Fine-tuning starts with a fresh optimizer and scheduler.

## Inference

[`FrozenMonitorConditioner`](src/monitor/conditioner.py) updates progress at the configured frame stride. Language decoding runs at initialization and on an advance event. A candidate successor remains pending while the controller reviews the current outcome. Acceptance updates the subtask history and starts a new progress interval.
