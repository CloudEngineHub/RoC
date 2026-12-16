# Control cycle

The [controller](../src/event_trigger/engine/combined_session.py) coordinates the low-level policy, online task-state monitor, and high-level reasoning agent. [`attached_monitor`](../src/event_trigger/bindings.py) connects the controller to the policy’s monitor instance. Both components read the same subtask history.

## Action prediction

The policy predicts a sequence of 32 joint targets from three camera views, the current robot state, and the accepted subtask. Visual memory includes the initial frame and the observation eight steps earlier when it belongs to the same subtask. The policy caches attention keys and values for these observations.

## Review scheduling

The monitor estimates local progress and predicts whether the subtask should change. Initialization and advance events trigger language decoding. The monitor stores a proposed successor separately from the active subtask, so progress estimation continues during review.

A review request binds the current observation, subtask, and proposed actions to a specific execution step. The agent evaluates the previous outcome and the intended effect of the next motion. It selects an action prefix, corrects the trajectory, or revises the goal.

## Execution repair

A local correction edits joint commands or supplies end-effector targets. During direct recovery, the agent controls the remainder of the active subtask. The controller records each executed command and the resulting observation. A new physical step or a change in the proposed actions invalidates an outstanding review.

## Subtask transition

The agent compares the observed result with the current goal. If the goal is complete, it reviews the proposed successor. The controller checks the proposal ID, current subtask index, and memory version before committing the transition. Each commit advances the index once, invalidates queued actions, and starts a new visual memory interval.

A correction to an unfinished goal preserves the completed history and the current index. The policy replans from the corrected goal. With `event_instance_memory` enabled, repeated labels can identify distinct subtask occurrences.
