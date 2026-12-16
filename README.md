# RoC: Reasoning on Call

[Project page](https://exploreing2333.github.io/RoC/) · [Paper and supplement](website/assets/papers/roc-paper-and-supplement.pdf) · [arXiv](https://arxiv.org/abs/2611.26341) · [License](LICENSE)

## Method

RoC distinguishes errors in motion execution from errors in subtask selection. An online task-state monitor estimates progress within the current subtask and proposes its successor. A drop in progress, a transition request, or a critical contact event triggers review by the high-level reasoning agent.

For an execution error, the agent retains the current goal and corrects the motion. For a planning error, it revises the proposed subtask. Once the current subtask is complete, the controller updates memory, discards queued actions for the previous goal, and conditions the policy on the accepted successor.

## Training

In simulation, the monitor and policy are fine-tuned on [RMBench demonstrations](https://huggingface.co/datasets/TianxingChen/RMBench).

The online task-state monitor is initialized with pretrained weights from [Robometer](https://arxiv.org/abs/2603.02115). Its Qwen3-VL backbone encodes visual history and completed subtasks. Training combines progress estimation, binary transition prediction, and language modeling for subtask generation.

The low-level policy extends the [FastWAM](https://arxiv.org/abs/2603.16666) architecture with visual memory and subtask conditioning. Its video expert is initialized with pretrained [Wan2.2-TI2V-5B](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B) weights. The policy jointly predicts future video and robot actions given the current subtask instruction, robot state, and visual history.

## Implementation

| Component | Entry point | Configuration |
| --- | --- | --- |
| [Monitor](monitor/README.md) | [`monitor-train`](monitor/src/monitor/train.py) | [`monitor/configs/train.yaml`](monitor/configs/train.yaml) |
| [Policy](policy/README.md) | [`policy-train`](policy/src/policy/train.py) | [`policy/configs/train.yaml`](policy/configs/train.yaml) |
| [Controller](event_trigger/README.md) | [`event-trigger`](event_trigger/src/event_trigger/launcher/cli.py) | [`providers.example.json`](event_trigger/config/providers.example.json) |
