# Source attribution and license scope

RoC integration code and controller packaging are provided under the root MIT license. Existing copyright headers and third-party licenses retain their scope.

| Component | Source | Terms / status |
| --- | --- | --- |
| Event Trigger control and actor transport | GPT-as-Policy / Robodojo-derived implementation | MIT; preserved in `event_trigger/licenses/policy-agent-MIT.txt` |
| Video/action policy | FastWAM source implementation | MIT; original notice retained in `policy/LICENSE` |
| Visual backbone, VAE and text-encoder utilities | Wan / DiffSynth-derived code | Apache-2.0; see `policy/licenses/Apache-2.0.txt` |
| Rotation conversion utilities | PyTorch3D | BSD-3-Clause; see `policy/licenses/PyTorch3D-BSD.txt` |
| Training utilities bearing NVIDIA headers | NVIDIA | Apache-2.0; original file headers retained |
| Monitor backbone wrappers, collator and progress utilities | [Robometer](https://github.com/robometer/robometer) | See the upstream license note below |

The Robometer README identifies the license as MIT. The linked license file was unavailable in the upstream source snapshot.

The gripper geometry in `event_trigger/skills/hybrid-policy/robot_tool_anatomy.json` is derived from the ALOHA AgileX robot description in [RMBench](https://github.com/RoboTwin-Platform/RMBench).

Modified source has public `event_trigger`, `monitor` and `policy` namespaces, explicit external asset loading, portable dataset interfaces and no named-task adaptations. External models and data keep their own licensing requirements.

Website media retain their existing terms and are excluded from code-only distributions.
