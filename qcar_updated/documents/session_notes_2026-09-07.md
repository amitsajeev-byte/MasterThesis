# Hardware Session Notes — 2026-09-07

First hardware-testing day for the 2026-09-02 sim-only Nav2 batch (BT recovery structure,
`EarlyCommitCritic` redesign, plugin-collision fix, MPPI tuning). Full technical detail for
every item below is in `CHANGELOG.md`; this is the readable narrative version for reference /
report use.

## 1. Throttle/reverse gain calibration

- Started by re-verifying `THROTTLE_GAIN`/`REVERSE_GAIN` (0.070 / 0.04 from 08-17/09-01) still
  held. They didn't — traced to a battery-sag artifact (old battery), confirmed by swapping to a
  fresh battery: forward was robust to battery state, reverse was not.
- Re-fit `REVERSE_GAIN` under the fresh battery: **0.04 → 0.070**, matching `THROTTLE_GAIN`
  exactly — the original asymmetric gains had been compensating for battery state, not a real
  mechanical difference.
- Committed as `4cd9dc0`.

## 2. Steering rate limiter bench test

- `STEERING_RATE_LIMIT=2.0 rad/s` (added 09-02, never tested on hardware) bench-tested with
  wheels off the ground: smooth steering sweeps, no snapping, steady wheel spin. **Passed.**

## 3. Nav2 goals on the original map

- **Goal 1** (~1m straight): clean, 3.65s, no failures.
- **Goal (K-turn, real obstacle)**: succeeded but took ~156s with 2 real recoveries — traced to
  an actual physical obstacle at the turn, confirmed by the user.
- **Goal (5-cusp, near a wall)**: **failed outright** — the robot got wedged against a wall,
  its own position read as "lethal space," `BackUp` hit "Collision Ahead." Confirmed by the user
  as a real wall-proximity issue, not investigated further.
- **2m straight goal (first)**: succeeded but rough — 115.8s, 1 TF-extrapolation exception, 2
  `Failed to make progress`, `BackUp` failed twice.
- **2m straight goal (second, fresh relaunch)**: succeeded, 93.75s, 2 failures but `BackUp`
  succeeded once.

## 4. STALL guard discovery — likely root cause of the "Failed to make progress" pattern

- Found `qcar_bridge.py`'s `STALL` safety cutoff (cuts throttle after 3s of commanded duty with
  no encoder motion) firing repeatedly at duty values matching low-speed MPPI commands and the
  `BackUp` recovery's `backup_speed=0.05` — both sit right at/below the vehicle's documented
  static-friction floor (~0.25-0.3 m/s).
- Added a timestamp to the `STALL` message so it can be correlated against Nav2 log timestamps.
- Direct correlation on a real goal confirmed the theory precisely: MPPI commanding its normal
  ~0.29 m/s cruise speed, hitting the stall guard every ~3.1s, repeating for ~88s (2 full
  progress-checker timeouts + 1 failed `BackUp`) before finally gripping and completing the last
  leg in 7.7s.

## 5. Fully instrumented clean goals (velocity charts + full run reports)

Two goals were captured end-to-end (given goal, planned path, final AMCL pose, goal error
margin, velocity trace) and published as standalone report pages:

- **Goal 1 — straight 2m**: 8.47s, 1.874m path (0 cusps), peak 0.310 m/s, position error 0.214m
  (outside `xy_goal_tolerance`).
  https://claude.ai/code/artifact/3d2a2592-3b51-48cc-9c11-15315c34a832
- **Goal 2 — curved, -90° turn, on the new map**: 21.87s, 3.185m path (0 cusps, real curve),
  peak 0.276 m/s, position error 0.129m (at the tolerance boundary), yaw error 8.6° (well inside
  tolerance).
  https://claude.ai/code/artifact/396727a6-fb2d-46bf-9721-e08f0847fc4e

Both reports include a hover-interactive commanded-vs-actual velocity chart with the exact
"Reached the goal!" moment marked.

## 6. New map scan

- Re-scanned the test area with Cartographer SLAM, saved as `qcar_map_hardware_20260907.pgm/.yaml`
  without touching the existing map, then promoted it to the default
  (`qcar_map_hardware.pgm/.yaml`) once confirmed safe (the old map was already backed up as
  `qcar_map_hardware_20260901`).

## 7. Goal 3 — repeated failures, near-180° turn

- Multiple attempts on a demanding near-180°-turn goal (forces a 2-cusp K-turn). Several
  attempts failed; one full 8-minute trace was captured showing:
  - **Every one of the 10 recovery retries was exhausted** — `NavigateRecovery`'s
    `number_of_retries=10` hit exactly, goal ultimately **failed**.
  - `BackUp` failed **every single time** it was tried (5 times).
  - The robot got pinned near the K-turn reversal point for most of the run.
  - A new symptom appeared in the back half: increasing `Control loop missed its desired rate`
    warnings, a `Behavior Tree tick rate exceeded` warning, and message-queue-full drops —
    possible real performance/CPU pressure on the dev PC after a long session. Not yet
    investigated.

## 8. Post-reconnect calibration instability

- After reconnecting the QCar mid-session (prompted by the user noticing forward felt weaker),
  forward calibration regressed and did not recover with a fresh battery or warm-up driving.
- Extensive incremental re-tuning (`THROTTLE_GAIN` 0.070 → 0.085 → 0.10 → back to 0.085 → back to
  0.070) revealed the real finding: **forward's ratio ranged 0.582x-1.165x and reverse's ranged
  0.611x-0.890x across clean runs at fixed gains** — more run-to-run noise than a static gain
  constant can meaningfully correct.
- One apparent "bad stall" during this (a 4m reverse test) turned out to be a real collision with
  an obstacle, not a traction issue — confirmed by the user.
- Session ends with gains back at the original baseline (`THROTTLE_GAIN=0.070`,
  `REVERSE_GAIN=0.070`). The physical check (wheels/connectors) recommended during this
  investigation was never completed — flagged as the top open item for next time.

## Open items for next session

1. **Physical check of wheels/connectors** — recommended after the post-reconnect calibration
   instability, never done.
2. **Dev PC performance check** — the late-session control-loop-rate misses and BT tick-rate
   warning during the goal-3 failures haven't been investigated.
3. **`BackUp` recovery reliability** — failed in essentially every real-hardware test today.
   `backup_speed=0.05` sitting at/below the friction floor is the leading theory, not yet fixed.
4. **AMCL goal-error margin** — both fully-instrumented clean goals showed position error at or
   outside `xy_goal_tolerance` (0.12m) despite the controller reporting success — worth deciding
   whether this needs tightening or is an acceptable AMCL/reporting-lag artifact.
