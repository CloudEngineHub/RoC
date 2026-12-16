# Event-Triggered Control

The [controller](src/event_trigger/engine/combined_session.py) reviews the initial goal, then schedules further reviews on progress decline, proposed subtask transitions, critical interactions, and execution failures. Between reviews, the robot executes approved prefixes of the policy’s action sequence.

## Execution repair

The agent compares the observed outcome with the active goal and checks the next proposed motion. It can shorten the action prefix, edit joint commands, or specify end-effector targets. The active subtask remains fixed during repair.

## Plan revision

The monitor holds a proposed successor until the agent evaluates the current subtask. The agent accepts the proposal, requests a replacement, or supplies a corrected goal. A committed transition updates memory and invalidates actions conditioned on the previous goal.

## Implementation

[`event-trigger`](src/event_trigger/launcher/cli.py) binds the policy, monitor, and environment through [provider factories](config/providers.example.json). The policy and controller share the same monitor state through `attached_system05`.

[Control cycle](docs/ARCHITECTURE.md) · [Interfaces](docs/INTERFACES.md) · [Model configuration](docs/ASSETS.md) · [Actor transport](docs/CODEX_INTERFACE.md) · [Review phases](docs/SKILLS.md) · [Observations](docs/OBSERVATION_ACCESS.md)
