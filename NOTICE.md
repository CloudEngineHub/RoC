# Source attribution and license scope

The [MIT License](LICENSE) covers the RoC integration code and controller.

| Component | Source | License |
| --- | --- | --- |
| Event Trigger control and actor transport | GPT-as-Policy / Robodojo-derived implementation | [MIT](event_trigger/licenses/policy-agent-MIT.txt) |
| Low-level policy | [FastWAM](policy/NOTICE.md) | [MIT](policy/LICENSE) |
| Visual backbone, VAE and text-encoder utilities | Wan / DiffSynth-derived code | [Apache-2.0](policy/licenses/Apache-2.0.txt) |
| Rotation conversion utilities | PyTorch3D | [BSD-3-Clause](policy/licenses/PyTorch3D-BSD.txt) |
| Training utilities bearing NVIDIA headers | NVIDIA | [Apache-2.0](policy/licenses/Apache-2.0.txt) |
| Monitor backbone wrappers, collator and progress utilities | [Robometer](https://github.com/robometer/robometer) | [MIT per upstream README](monitor/NOTICE.md) |

RoC initializes the online task-state monitor with pretrained weights from [Robometer](https://arxiv.org/abs/2603.02115) and the policy’s video expert with pretrained weights from [Wan2.2-TI2V-5B](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B).

The gripper geometry in `event_trigger/skills/hybrid-policy/robot_tool_anatomy.json` is derived from the ALOHA AgileX robot description in [RMBench](https://github.com/RoboTwin-Platform/RMBench).

The control-loop figure is adapted from Figure 2 of the [RoC paper](https://arxiv.org/abs/2611.26341) under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The videos show RoC experiments and RMBench trajectories.
