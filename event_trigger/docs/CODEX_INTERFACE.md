# Actor transport

The [local channel](../src/event_trigger/launcher/local_actor.py) and [JSON-RPC adapter](../src/event_trigger/adapters/codex.py) share a [decision schema](INTERFACES.md). A review binds the actor’s response to the current episode, request, proposal, and physical step.

## Local channel

`event-trigger actor-task` returns the prompt and commands associated with the controller snapshot for a run. The channel waits for the actor’s response to the pending review.

## App server

The app server communicates over standard input and output. `DecisionTransport` exposes `request`, `notify`, `next_message`, and `close`. The session maintains one thread, submits each review with the active schema, and forwards completed decisions to the controller.

The launcher sets up a Linux chroot with root privileges and runs the actor under an unprivileged user ID. The deployment records the model and reasoning effort. The actor receives [observations and execution records](OBSERVATION_ACCESS.md) for the active episode.
