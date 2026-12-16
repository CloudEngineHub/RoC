# Integration interfaces

## Review requests

Each request identifies the episode, physical step, goal, and proposed action sequence. The host supplies the schema at `workspace.json.decision_schema_path` and validates the response before execution. The actor assesses the previous outcome and the intended effect of the next motion.

Initial goal confirmation precedes action selection. An ordinary motion approval uses the compact assessment when available. Corrections and combined completion use the full assessment. The controller executes an approved prefix between model turns and records an acknowledgement (ACK) for each executed command.

### Interaction state

`operation_review` associates `press_arms` with the active goal or the proposed successor. `mixed_control.goals` records each arm’s `acquire`, `release`, or `press` objective. `mixed_control.press_motion` records measured descent and retreat. A release on the same arm retains any pending retreat requirement.

The handoff records `acquired_arms` for arms holding an object and `release_outcomes` for arms releasing one. Each release outcome is `released` or `retained`. The controller checks the corresponding gripper commands against the execution record.

### Direct motion

With `until_target=true`, `release_at_target={"arms":["left"],"steps":3}` opens the selected grippers at measured arrival. Opening consumes 1–5 steps from the shared 1–32 ACK budget. The controller keeps the selected hands closed along the path and begins opening only if the remaining budget covers the release. `eef_control_feedback.endpoint_release` records the command result.

`transport_waypoints` adds up to seven dual-arm targets after the first target. All legs share the motion budget and episode horizon. The controller checks successive targets before motion and each target against the measured pose before execution. Wrist orientations and gripper commands remain fixed. `eef_control_feedback.transport_execution` records reached waypoints, ACKs, stop reason, and remaining targets. An interrupted path resumes on a new decision.

### Stage memory

On a confirmed commit, `thread/revert` retires earlier turns from the idle thread. `stage_working_memory` retains ordered occurrences, source records, notes, `carry_forward` text, the initial scene, and links to observations. The host resets delivery caches after acknowledgement. The conversation archive, execution history, and response counts span all segments.

## Provider factories

```python
def system0_factory(usr_args: dict):
    """Return the stateful System0 action model with progress integration."""

def system05_factory(*, system0, options: dict):
    """Return the conditioner for the raw System0 model."""

def environment_factory(
    root, output, seed, task_name,
    controller_mode="guarded", record_physics_video=False,
):
    """Return an Environment instance before calling setup()."""
```

The `system0_factory` function returns the policy. `system05_factory` receives that instance and returns the conditioner shared by progress estimation and subtask updates. Binding writes the result to `system0.conditioner`. The `attached_system05` factory reuses the existing conditioner.

The environment factory receives the resolved root, episode output, seed, and task identifier. The session calls `setup()` once, constructs the model, binds the conditioner, calls `reset()` on the model, and refreshes the measured observation. It then enables subtask commits and prepares the first proposal before actuation.

Each [provider entry](../config/providers.example.json) specifies a `factory` as `module:symbol` and an optional `options` dictionary. The session merges policy options into the model arguments and passes conditioner options separately. The environment root defaults to `.`. `python_paths`, `env`, and `system0.asset_root` configure module lookup, environment variables, and model storage.

Initialization checks factory imports, paths, policy methods, queue operations, and conditioner state.

### Model configuration

The session passes these fields to the policy as `usr_args`.

| Parameter | Value or role |
| --- | --- |
| `task_name` | Configured native task identifier. |
| `run_dir`, `checkpoint_path`, `ckpt_setting` | Provider-supplied model resources; the two checkpoint arguments identify the same configured checkpoint. |
| `progress_run_config` | Provider-supplied System0.5 configuration. |
| `device`, `progress_device` | Configured model devices; the composed setup passes `cuda:0` and `cuda:1`. |
| `action_horizon`, `replan_steps` | `32`, `32`. |
| `num_inference_steps`, `inference_seed` | Denoise defaults to `10` and accepts explicit integer `50`; inference seed is `42`, distinct from the environment seed. |
| `use_action_ensembler` | `False`; the model exposes `action_ensembler.reset()`. |
| `jpeg_parity`, `timing_enabled`, `progress_overlays` | `True`, `True`, `False`. |
| `progress_stride`, `max_progress_new_tokens` | Configured source-frame stride `1` (default) or `2`; `96` maximum language tokens. |
| `transition_confirm_observations` | `1`. |
| `numeric_progress_eval_mode` | `"raw"`. |
| `episode_index_offset` | The configured episode index. |
| `terminal_subtask_mode`, `event_memory_mask_mode` | `"raw"`, `"none"`. |

The environment seed, inference seed, and episode index are independent. Preview restores the model step counter while retaining the updated random generator state. The binding checks the prediction horizon, inference steps, and progress settings. The environment uses `guarded` control with physics video disabled by default.

The actor client reads `agent.model` and `agent.effort`. Their defaults are `gpt-6.1-sol` and `xhigh`.

### Mutable component proxies

A proxy resolves attributes on the backend first, then through the component name mapping. It forwards writes and temporary method replacements to the same instance. Policy inference and replanning share the queue, counters, conditioner, pending results, and planner state.

The monitor supplies the current subtask and proposed successor. A semantic correction updates the corresponding text in the shared state and records its source before the next policy call.

## Policy interface

| Method | Behavior |
| --- | --- |
| `reset()` | Initializes the configured episode. |
| `reset_episode(index)` | Resets episode state and selects the specified index on a resident model. For models that increment `episode_index` in `reset()`, the binding starts at `index - 1`. |
| `step(task, raw_observation)` | Ingests the observation, updates progress, and dispatches one queued action through `task.take_action`. Each executed step advances `step_count`. |
| `finish_episode()` | Completes pending work and closes the episode. |
| `enable_transactional_subtask_commit()` | Separates successor proposals from committed subtask updates. |
| `pending_subtask_transition()` | Returns the pending transition or `None`. |
| `commit_pending_subtask_transition(proposal_id=..., instruction=...)` | Commits the named transition and returns the updated condition. |
| `_record_observation(raw_observation)` | Records RGB observations and proprioception for the monitor. |
| `_collect_completed_progress()` | Collects completed asynchronous progress estimates. |
| `_submit_progress(instruction, is_replan=True)` | Submits a scheduled progress query. |
| `_condition_for_replan(progress_due=...)` | Resolves the next planning condition from the recorded observation. |

| Attribute | State and use |
| --- | --- |
| `pending_actions` | Queue of absolute joint targets and gripper commands in left-to-right order. Supports iteration, length, `clear()`, `popleft()`, and `appendleft(action)`. |
| `step_count`, `inference_count` | Writable counters. Preview restores the step counter. Continuation restores both counters. |
| `action_control_type` | Native action type passed through to `task.take_action`; chunks use qpos actions. |
| `action_ensembler` | Object with `reset()`; suffix discard resets it even when ensembling is disabled. |
| `conditioner` | The same raw System0.5 conditioner used by model updates and framework transactions. |
| `progress_stride` | Numeric-query cadence used by policy and external-action ingestion; configured as `1` or `2`. Source-image history remains dense. |
| `_task_env` | Writable reference to the active native task. |
| `_latest_progress_condition` | Writable latest condition object. |
| `_latched_progress_condition`, `_latched_progress_env_step`, `_latched_progress_from_idx` | Writable latch state; semantic repair clears it. |
| `_deferred_progress_committed_idx`, `_ensemble_committed_idx`, `_action_committed_idx` | Commit and queue indices on the underlying model. |
| `_progress_futures` | Mutable mapping keyed by progress step; values support blocking `.result()`. Transactions wait in sorted step order, then collect or clear as the session requires. |
| `_progress_gate_limits` | Mutable collection supporting `clear()` during semantic repair. |
| `_episode_progress_records` | Ordered mutable records with `env_step`, `committed_idx`, `current_subtask`, `local_progress`; used by the exact anomaly logic and cleared during continuation. |
| `_episode_action_records` | Ordered action-generation records; consumed fields include `replan`, `env_step`, and `condition`. |
| `_timing` | Mutable mapping including numeric `sim_s`; a prepared first action contributes its actual simulation timing. |
| `progress_head_history` | Ordered progress-frame history; continuation requires one initial frame, appends observations of the replayed physical prefix, and passes the complete rebuilt tuple to the conditioner. |
| `_last_planner_active_idx` | Writable planner index restored from the continuation condition. |

Condition objects expose `current_subtask`, `planner_committed_idx`, `local_progress`, `global_progress`, `done_probability`, `language_invoked`, `state_event`, and `execution_history`. Continuation also reads `planner_active_idx`. `execution_history` is the approved completed-text sequence. A pending transition supplies `proposal_id`, `from_committed_idx`, `to_committed_idx`, `from_subtask`, and `candidate_subtask`.

At stride 2, `sync_progress_source_history()` collects pending results and synchronizes recorded frames through the latest observation. Completion queries and commits therefore use the full history while routine progress estimates retain their even-frame schedule.

### Mutable hooks and zero-actuation preview

The framework temporarily replaces `task.take_action` to capture the model's first generated action. It calls `model.step(...)`, verifies zero native ACKs and exactly one temporary model step, restores `step_count`, and prepends the captured action to `pending_actions`. The prepared identity is `(native take_action_cnt, model step_count)`. The next ACK pops this action and executes it directly, without ingesting the same observation again.

Replanning temporarily replaces `_record_observation`, `_collect_completed_progress`, `_submit_progress`, and `_condition_for_replan` during `step()`. These hooks reuse the observation and committed condition. The session restores the original methods in `finally`.

## Monitor interface

Before the first reset, `enable_etg_language_gate()` activates `system05.language_generation="etg_first"` in the worker. The session records `mode`, `numeric_stride`, and `scheduled_language=false` in `system05_protocol.json`. The gate persists across resets.

The monitor evaluates progress and the transition signal every one or two frames. It retains the full visual history. `KEEP` preserves the active subtask. Initialization and `ADVANCE` invoke language generation. While a transition is pending, numerical estimates continue and the controller can request a successor through `propose_after_gpt_completion`.

The conditioner exposes `reset(batch_size=1)`, `enable_transactional_system05`, `commit_pending_transition`, and `pending_transition`. The latter contains a proposal or `None`.

```python
conditioner.sync_gpt_memory(
    expected_subtask=..., expected_committed_idx=...,
    completed_subtasks=..., memory_version=..., clear_pending=True,
)

proposal = conditioner.propose_after_gpt_completion(
    instruction=..., source_task_name=...,
    completed_subtasks=..., memory_version=...,
)

condition = conditioner.repair_semantic_state(
    instruction=..., source_task_name=...,
    patch={
        "expected_subtask": ...,
        "expected_committed_idx": ...,
        "approved_current_subtask": ...,
        "approved_completed_subtasks": ...,
        "advance": ...,
        "memory_version": ...,
    },
)

condition = conditioner.restore_executed_episode(
    instruction=..., source_task_name=..., frames=...,
    snapshot={
        "current_subtask": ...,
        "completed_subtasks": ...,
        "committed_idx": ...,
        "current_start_frame": ...,
        "transition_history_frames": ...,
        "last_frame": ...,
    },
    memory_version=..., pending_transition=...,
)

conditioner.close()
```

`restore_executed_episode` rebuilds features from recorded observations and restores the approved history and pending proposal.

A proposal contains `proposal_id`, `from_committed_idx`, `to_committed_idx`, `from_subtask`, `candidate_subtask`, `parse_valid`, `memory_update`, `completed_input`, `memory_version`, and `same_text_event_allowed`. Failed queries include diagnostic information in `parse_error` when available.

The controller checks the current index, proposed next index, completion record, and memory version against the request and physical step. Consecutive identical labels require `same_text_event_allowed=true`. History preserves repeated occurrences in order.

The session stores the provider ID in `system05_proposal_id` and appends `-review<N>` to form the ID for each review. Handoff commits the candidate associated with that ID. A requery invokes the conditioner again.

## Environment interface

`environment_factory` returns the session that supplies robot state, camera observations, and execution feedback.

| Interface | Members and behavior |
| --- | --- |
| Session lifecycle | `setup()`, `observation()`, `mosaic(obs)`, `close()`, `_close_physics_video()`. Setup initializes exactly once; close releases the active scene/recorders. |
| Optional observation reuse | `raw_observation()` returns a private copy of the current native-format observation, reused only while its physical identity is unchanged. Without it the framework uses `task.get_obs()`. `invalidate_observation()` is required after external camera/scene changes without a physics tick when reuse is enabled. |
| Session state | Writable `last_obs`, `task`, `robot`, `entity`, `ids`, `fks`, `offsets`, `root_transform`, and guarded `controller`. |
| Recorders | `video.append_data(frame)`, `video.close()` reuse action observations. `_close_physics_video()` is idempotent and does nothing when auxiliary recording is disabled. |
| Native task | Mutable `take_action(action, action_type=...)`; `get_obs()`, `get_instruction()`, `take_action_cnt`, `step_lim`, `eval_success`. Raw `get_obs()` is the provider's model input. |
| Counted scene | `physics_steps`, `get_timestep()`, `step()`, and mutable `after_step`; continuation temporarily disables the physics-video callback. |
| Robot FK | For each arm, `fks[arm].matrix(q)` and the fixed transforms used by `root_transform @ FK(q) @ offsets[arm]`. |
| Guarded controller | `propose(targets)`, `execute(task, action)`, `begin_eef_request(targets)`, `end_eef_request()`, plus measured `entity`, per-arm `ids`, `last_proposal`, `last_status`, and robot collision/FK data. |

The policy receives arm drive targets and gripper commands in `command_proprio`. `states` records measured joint positions and commanded gripper openings, left arm first. The observation also contains `eef_positions`, `eef_quaternions_wxyz`, `cam_high`, `cam_left_wrist`, `cam_right_wrist`, `instruction`, and `remaining_steps`.

Proposals contain `action`, `diagnostics`, `controller_status`, and an acceptance flag. `last_proposal` retains the attempted `targets`. Each ACK increments `take_action_cnt` by one. Execution records `executed`, `tracking_ok`, interruption status, physics substeps, duration, and the next observation.

The geometry checker computes `fk(qpos)` from `entity.get_qpos()` and the robot’s collision shapes. It exposes the joint names and the link, offset, center, and half-extents of each shape.

### EEF coordinates and physical execution

`target` contains `left` and `right`, each with `position: [x,y,z]`, `quaternion_wxyz: [w,x,y,z]`, and explicit boolean `gripper_closed`. The controller checks for finite values and a quaternion norm tolerance of `1e-4`. Positions are meters in the world frame at `native_eef`. Each target is bounded by `0.05 m` translation and `0.35 rad` rotation from the current measured EEF.

The nominal TCP is local `[0.12, 0, 0]` from native EEF: `p_tcp = p_eef + R(q) @ [0.12, 0, 0]`. Local `+x` points along the tool and opposing fingers move along local `+/-y`. Targets use the native EEF frame. The bridge audits FK against native measured EEF with `2e-5 m` / `2e-5 rad` thresholds.

The controller is `guarded_dls_synchronized_topp_v5`: DLS from measured joints, uniform joint scaling and FK backtracking, robot-only swept self-collision checks, native MPlib TOPP with synchronized dual-arm resampling, and measured tracking/interruption feedback. The DLS local task increments are capped at `0.02 m` / `0.1 rad`, damping is `0.05`, joint increments are uniformly bounded by `0.05 rad` and joint limits, and up to 12 scale-halving backtracks test FK descent and robot collision. Orientation-dominant position-hold requests (`position error <=0.0005 m`, rotation error `>=0.01 rad`) use the same request classification across ACKs and a `0.002 m` predicted position-error cap. Ordinary requests use a position-error cap of `max(initial_position_error, 0.0002 m)`. All descent proposals also require rotation error <=`max(initial_rotation_error, 0.003 rad)` (with numerical tolerance) and a decrease in the weighted position/rotation error score.

`steps` counts ACKs toward one absolute end-effector target. The controller recomputes inverse kinematics after each ACK. `tracking_ok` measures joint tracking. Endpoint arrival uses measured pose error, and the actor assesses interaction outcomes from camera observations.

## Host operations and decisions

The host exposes `robodojo_start(task, output_dir)` for initialization and
`robodojo_act(observation_path, response)` for completed structured decisions.
They run between model turns. The actor receives a phase-specific schema;
identifiers and current evidence paths are bound by the host.

| Phase | Allowed decisions |
| --- | --- |
| Ordinary event review | keep_system0, approve, edit, eef, takeover, complete_subtask, repair_semantics, stop |
| Interaction window | approve, edit, eef, keep_system0, takeover, repair_semantics, stop |
| Exclusive GPT control | eef, return_initial_joints, complete_subtask, stop |
| Successor approval, proposals 1–2 | handoff, retry_successor, stop |
| Successor approval, proposal 3 | handoff, correct_successor, stop |
| Pending successor | accept_transition, in addition to valid phase decisions |
| Terminal candidate | verify_completion, rejection |
| Task completion verification | eef, return_initial_joints, stop |

The phase schema includes `stop` for configured irreversible failure criteria. `approve` selects an aligned prefix of 1–32 commands, bounded by the candidate length, remaining episode horizon, and `mixed_control.policy_execution_limit` during interaction. `edit` and `eef` use 1–5 commands.

`press_review.withdrawal_prefix` gives the arm actions and maximum length of the unmodified withdrawal. `press_retreat` applies during a policy-controlled press. For a release, a full prefix defers outcome review until the next independent event. A shorter prefix returns the observation immediately.

Each prefix or correction discards the unused queue and triggers a new 32-step prediction.
Interaction `keep_system0` requires `steps` (1–32), the exact current proposal
binding and aligned intent. It executes that prefix before replanning. Event-only `keep_system0` and
non-motion transactions take no execution step count.
The phase schema omits `keep_system0` at an action cue outside the acquisition
window, and at window entry before any new execution. Action approval requires
`approve` with explicit steps or a permitted correction/takeover.
`edit` specifies explicit left/right world-frame delta_position,
delta_rotation_vector and gripper keep/open/closed. Zero/keep preserves that
arm's candidate motion and continuous opening. `eef` specifies both absolute
native-EEF poses and boolean gripper_closed values. Bounds are .05 m/.35 rad.

The full actor-authored assessment has the fields below. An ordinary approval
can use its offered compact variant, omitting task_progress, expected_next_intent
and predicted_next_intent.

```text
task_progress: {verified_completed: list[str], currently_attempting: str, remaining: list[str]}
current_subgoal: str
execution_status: not_started | progressing | failed | uncertain | recovered
execution_evidence: str
expected_next_intent: str
predicted_next_intent: str
intent_status: aligned | misaligned | uncertain
intent_evidence: str
```

`not_started` denotes step zero. A failed motion or misaligned intent triggers correction. An aligned recovery proposed by the policy can proceed under review. Acquisition handoff uses a new observation showing the grasp, a progressing or recovered execution status, and an aligned continuation.

A mixed review combines `approve`, `edit`, or `eef` with `interaction_outcome`. The controller records `acquired_arms` and `release_outcomes` for the previous interaction before evaluating the next motion. Pending progress or transition reviews take priority over the proposed action.

### Direct recovery criteria

The host offers `takeover` when the current intent is misaligned and the assessment supports one of three reasons.

| Reason | Evidence |
| --- | --- |
| `repeated_local_failure` | Two distinct executed corrections for the same subgoal, recurring misalignment, and an observed failure of an earlier repair. |
| `sustained_goal_recovery` | An unresolved goal failure followed by two distinct corrections whose motions can still be progressing. |
| `local_control_limit` | Failed execution with current `rejected_ik`, `rejected_self_collision`, or `tracking_failed` feedback and evidence that bounded correction is insufficient. |

A correction counts when an edit or end-effector command receives an ACK. Repeated commands toward the same pose within 1 mm and 0.01 rad with identical gripper commands count once. A reviewed policy prefix preserves unresolved evidence. Handoff, a new subgoal, or a stage transition clears it.

The action trigger scans the next 32 valid commands for gripper closure. A press declaration activates descent review. Each interaction is associated with the active controller and subtask occurrence. Accepted prefixes suppress duplicate action cues while progress and semantic events remain independent.

### Exclusive direct and completion transactions

`direct_input.pose_specs()` defines a boolean `gripper_closed` for each arm. Direct execution maps each value to `open` or `close`. Mixed control uses the booleans directly.

`takeover` clears the policy queue, assigns control to `gpt`, and locks the current subtask. Direct motions use 1–5 ACKs. With `until_target=true`, the controller allocates up to 32 ACKs to a waypoint and stops when both arms reach position error ≤1 mm and rotation error ≤0.01 rad, execution fails, or the episode horizon is reached.

`return_initial_joints` requires active takeover, current visual evidence, `entire_subtask_complete=true`, satisfied requirements, and both grippers open (`>=0.5`). The guarded controller returns both arms to their initial joints within 0.003 rad over at most 64 iterations. The journal records `GPT_RETURN_INITIAL_JOINTS`. A later direct motion invalidates the return check.

### Successor selection

`accept_transition` commits an existing monitor proposal and the completed history in one decision. The request includes the proposal ID, successor `press_arms`, and any per-arm interaction outcomes. The controller discards the pending policy candidate.

`complete_subtask` requests a successor when the existing proposal is unsuitable or absent. The request binds `evidence.instance_id` to the active stage, sets `entire_subtask_complete=true`, and includes the satisfied requirements. `completed` contains the approved history followed by the current canonical goal. Direct recovery also checks the locked stage instance.

The session collects pending progress estimates, synchronizes the approved memory, updates its version, and queries the monitor. Additional direct motion invalidates the pending completion and proposal. Handoff after direct control requires a verified return to the initial joints.

`retry_successor` queries the monitor again at the current observation. `handoff` commits the current published `proposal_id` and candidate text with the completed history. The controller filters repeated rejected proposals while the physical evidence is unchanged.

`repair_semantics` uses `advance=false`. A history correction preserves the number and order of previous occurrences. With System0 in control, a correction to an unfinished goal updates `current_subtask` and `press_arms` while preserving the completed list and stage index. The controller checks for unresolved interactions and pending completion, increments the memory version, discards old actions, and replans. `current_goal_corrections.json` records the change.

`successor_after_completion.query_attempts` counts returned proposals, including the initial one. After three proposals, `correct_successor` replaces `retry_successor`. The actor supplies `current_subtask`, `reason`, and `press_arms`. The controller records the correction in `successor_corrections.json`, appends the completed occurrence, advances the stage, and resets local progress before replanning.

### Terminal review

`verify_completion` binds the terminal proposal to the ordered history, current stage outcome, and `entire_task_complete=true`. The session enters `TASK_COMPLETION_REVIEW` with the current controller and final subtask intact. `repair_semantics` withdraws a completion claim while retaining the active goal and memory. The session stores the agent’s visual assessment separately from the environment’s success signal. Progress estimation and observation history continue through verification.

### Press detection and recovery

Each press attempt belongs to one arm and one subtask occurrence. `press_actions` assigns `load`, `unload`, `inspect`, or `retry_failed` to each participating arm. The first acknowledged loading command starts the attempt. `press_review.states` tracks the phase for each arm independently.

The first 2 mm of upward travel marks the start of unloading. The controller pairs the lowest point of the loading stroke with the end of the unload segment. `press_stroke` records the arm, ACKs, descent, rise, and orientation change. Its `reference` is `reviewed_load` for a declared load.

The actor reviews the fixed-camera images before, during, and after loading together with the wrist image at the lowest point. It compares the target with its support throughout the stroke. Initial displacement indicates progress. A visible response establishes actuation. A clearly visible stationary target indicates failure, while an occluded response remains unresolved.

For handoff, `press_actuation_steps` identifies the actuation ACK for each participating arm. The controller checks that the ACK belongs to the current interaction and falls between measured descent and retreat. `assessment.execution_evidence` records the visual outcome.

A failed attempt enables `retry_failed`. During loading, a correction can extend the same stroke. When the effect remains uncertain after unloading, `policy_continuation` accepts an aligned, unmodified policy prefix. The original attempt remains unverified until the new action is acknowledged.

After a policy press and retreat, `accept_policy_transition` can commit an aligned successor with `policy_trusted` and `unverified` status if the effect is unresolved. Observed failure blocks that path.

### History queries

`PATH --batch JSON` selects fields, ACK intervals, and camera strips from one manifest snapshot. Each range includes all ACKs unless a stride is specified. The limit per strip is 8,000,000 pixels including labels and layout. The reader reuses identical selections and rejects oversized strips.

`context/image_receipts.json` records accepted deliveries. Uncropped strips carry references to their original frames. A crop records only the selected region. The reader omits current and previously delivered images from automatic attachments and resets delivery receipts on context compaction. Raw observations remain available by path.

### Stop and error semantics

The `stop` decision uses the observable criteria in `agent.failure_contract.irreversible_conditions`. The default schema omits `stop`. When enabled, the decision cites the current ACK in `stop_observation_steps`, the latest observation, the matching criterion, and a reason. The host checks evidence paths against the active episode. The environment horizon, token limit, and task completion terminate runs independently.

Argument errors before execution return `InputError`. A missing assessment in the host mapping produces `ControllerContractError` with status `host_contract_error`. A physics failure or an unknown execution result ends the attempt. Transport timeouts and transient rate limits retain the scene and conversation.

A provider refusal suspends the pending request and records `private/codex/provider_blocked.json`. Resumption requires a provider-confirmed resolution in `provider_resolution.json` with matching `thread_id`, `turn_id`, `step_id`, and `request_id`, a `provider_reference`, a reason, and `resolution="provider_confirmed_cleared"`. `tools/diagnose_provider_block.py` extracts request IDs, statuses, hashes, and selection counts from the records.

## Delivered observations and records

An active public packet includes identity (`episode_id`, `request_id`, `step_id`, `observation_path`), native `instruction`, current measured state/EEF and images, current `system05` semantics, owner/stage decisions, remaining native horizon, and record paths. It may additionally supply the current proposal, mixed acquisition scope, takeover, successor, `previous_result`, and new executed segments. Direct packets foreground `history_path` and `same_episode_history`. `rollout_finished=true` returns `result`, empty images, and `next_call=null`.

The direct review packet includes the current robot state, three RGB images, `previous_result`, and `eef_control_feedback`. `images[].path` points to the recorded image. `history_path` indexes past actions. `same_episode_history.rgb_action_eef_manifest_path` maps each ACK to the preceding observation, executed action, and next observation.

| Record | Meaning |
| --- | --- |
| `observations/<index>/observation.json`, `latest.json` | Current public observation. |
| `observations/<index>/observation_full.json` | Full session packet recorded before actor projection. |
| `experience/manifest.json`, `experience/transitions/step_<id>/` | Every actual ACK in order, with before/after RGB, executed action, measured state/EEF, source, duration, and feedback. |
| `experience/transitions.jsonl`, `experience/chunks.jsonl` | Incremental ACK and candidate journals. The complete manifest is synchronized before actor observation publication and at shutdown. Live video consumes committed ACK lines directly. |
| `frames/`, `recording_metrics.json` | Episode-local immutable PNG content shared through public image hardlinks, and host-only capture/encoding/index-write metrics. |
| `experience/chunks/`, proposal's `proposal_path` | Unexecuted planned robot intent, separately marked from executed experience. |
| `original_policy_history.json` | Public command history in boolean EEF format; this is the public `history_path`. |
| `policy_history.json`, `execution_<index>.npz` | Stored execution segments and exact executed actions/states. |
| `history.json`, `reviews.json`, `segments.json` | Supervisor decisions, resolved reviews, and physical execution accounting. |
| `system0_prefix_replans.json`, `system0_action_reviews.json` | Discard/replan receipts and proposal-bound approvals. |
| `result.json`, `sensors.mp4` | Native outcome and the initial plus actual action observations, encoded at 25fps without extra physics-step captures. |
| `preview/current/rollout_so_far.mp4` | Annotated ACK replay at 25fps by default. Optional `preview/video_settings.json` sets an episode's positive integer `fps`; every actual frame and decision marker remains present. |
| Optional `physics.mp4` | Auxiliary physics-step recording, disabled by default. The result's `physics_video` is null when no such file was recorded. |

## Worker state and recovery

The actor observes the task instruction, episode images, robot feedback, action history, monitor memory, and the current candidate during policy control. Each accepted subtask occurrence uses a separate worker. Repeated labels retain distinct execution records.

`event-trigger provider-recovery` reports a pending transient error while the original episode router remains live and the worker ticket is unsubmitted. Recovery restores the existing worker’s tools and observations. A reviewed prefix preserves unresolved correction history until handoff or the next subtask boundary.

## Optional observation access

`evidence_access.stream_recording` identifies the enabled ACK, detail, and substep streams. `read_evidence` returns ordered observations, `image_paths`, and indexed errors for missing selections. The reader identifies detail images by ACK and substep images by the pair of ACK and physics tick.

The [observation interface](OBSERVATION_ACCESS.md) supports detail images, batch requests, RGB measurements, and a shared journal updated after each stage commit.

The campaign stores `--decision-mode` in `campaign.json`. The default `single` mode uses one actor. `delegated_v2` enables delegated review.

## Conditional press transaction

`after_press_successor` associates an `approve`, `edit`, or `eef` decision at the lowest point with a pending successor. It carries `proposal_id`, `reason`, `other_requirements_satisfied: true`, and the successor’s `press_arms`. The controller commits after the selected motion, confirmed effect, and retreat. `press_after_motion_transactions.json` records preparation, commit, and invalidation.

The targets `{"down_m": 0.02}` and `{"continue_loading": "plan_id"}` extend a loading stroke while keeping horizontal position, orientation, and gripper commands fixed. Each correction executes 1–5 ACKs.

`complete_subtask.rejected_successor_id` identifies a rejected proposal. The monitor retries identical responses within the three-query limit and submits changed proposals for review.
