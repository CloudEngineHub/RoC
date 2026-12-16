# Observations and execution history

Each review identifies an episode, a request, and a physical step. The actor receives the instruction, current subtask, measured robot state, camera images, and available decisions. Episode history contains earlier observations, executed actions, and controller acknowledgements.

## Camera observations

The main camera captures scene layout and transport. The wrist cameras capture local interactions. Crops and comparisons retain the source frame IDs. The history reader indexes observations by acknowledged action and substeps by action and physics tick.

## Execution records

The controller appends each executed command and its acknowledgement to the episode journal. A review refers to one action sequence at a particular step. Corrections invalidate pending actions. The controller matches repeated requests against the journal to prevent duplicate execution.

The [environment interface](INTERFACES.md) expresses end-effector positions in world-frame meters and orientations as `wxyz` quaternions. The agent evaluates the visible effect of the motion before approving a transition.
