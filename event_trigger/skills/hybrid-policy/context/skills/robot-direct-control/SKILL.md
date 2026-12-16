---
name: robot-direct-control
description: Complete the subtask committed by the monitor through autonomous RMBench direct control in the same conversation.
---

# Direct recovery

Read the authoritative [direct execution skill](references/control/SKILL.md)
once and the agent workspace's context/eef_control.md. Direct owns the whole
subtask committed by the monitor and preserves unresolved interaction state through takeover.

The current three RGB, measured 14D state/EEF and last real execution result
are the control input. The full observation and action history for the policy and reasoning agent
is available at episode_experience.manifest_path; history_path indexes public
decisions. Referenced fields resolve through evidence_delivery's current file.
Use current RGB and the last achieved motion for the next correction. The execution
skill groups goal/visual verification, grasp selection, closure, feedback and
completion. On full completion, follow [handoff](../robot-subtask-handoff/SKILL.md).
