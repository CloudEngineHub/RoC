# Review phases

The host selects the review phase from the current controller, interaction, and pending transition. A single conversation carries observations and accepted decisions across phases. `NOTES` stores the agent’s conclusions and references to earlier evidence.

| Phase | Implementation |
| --- | --- |
| Entry and evidence boundary | [`SKILL.md`](../skills/hybrid-policy/SKILL.md) |
| Current inputs and complete episode history | [`input-contract.md`](../skills/hybrid-policy/context/skills/robot-hybrid-router/references/input-contract.md) |
| Initial goal, semantic or progress review | [`SKILL.md`](../skills/hybrid-policy/context/skills/robot-event-review/SKILL.md) |
| Acquire, release or reviewed press window | [`SKILL.md`](../skills/hybrid-policy/context/skills/robot-grasp-mix/SKILL.md) |
| Outcome/intent gate during System0 review | [`gate.md`](../skills/hybrid-policy/context/skills/robot-grasp-mix/gate.md) |
| Exclusive direct recovery | [`SKILL.md`](../skills/hybrid-policy/context/skills/robot-direct-control/references/control/SKILL.md) |
| Completion, exact joint return, successor approval | [`SKILL.md`](../skills/hybrid-policy/context/skills/robot-subtask-handoff/SKILL.md) |

## Motion review

The agent compares the last observed outcome with the expected effect of the next action. It chooses the prefix length according to when another observation is needed. A prefix can span lifting and transport if the same candidate remains valid. During release, an earlier observation resolves uncertainty about placement or withdrawal.

## Contact review

For grasping and release, the actor records the outcome for each arm. For pressing, it compares target motion against a fixed support during loading and checks retreat separately. The current subtask and the declared arm determine which stroke to review.

If a policy press has ended and the arm has retreated, `accept_policy_transition` can accept an aligned successor when the visual effect remains uncertain. The journal marks this transition `policy_trusted` and `unverified`. Visible failure rules out this transition.

## Handoff

A review can record the interaction outcome and approve the next motion together. Direct recovery requires an actor request and evidence that meets the escalation criteria. The completion review checks the current goal and the proposed successor against the [episode history](OBSERVATION_ACCESS.md).
