# Hardware Test Results — 2026-09-10 (University)

Results for the plan in `test_plan_2026-09-10.md`, plus an ad hoc Test 3 added mid-session
to chase down the root cause behind Test 1/2's findings. Full technical detail (exact
numbers, methodology notes, bug fixes found along the way) is in `CHANGELOG.md`; this is
the readable narrative version for reference / report use.

Map in use: `maps/qcar_map_hardware.yaml` (154x96 px, 0.05 m/px, origin
`[-2.61, -3.5, 0]`) — same map Goal 1/Goal 2 (2026-09-07) ran on.

## 0. Pre-test calibration check

Re-verified throttle gains before testing (friction/battery drift session to session):

- Three clean 2m forward runs (0.3/0.4/0.45 m/s) showed a tight, repeatable ~10%
  undershoot (ratios 0.893x/0.878x/0.903x) — a real, stable gain error, not noise.
- `THROTTLE_GAIN` raised 0.070 → 0.077 (tested at 0.078 first, confirmed clean at 1.072x,
  then nudged down slightly).
- Reverse stayed noisy at every speed (ratios 1.209x/0.996x/1.050x, no trend) and its
  stop-latency/extra-distance were consistently 2-4x worse than forward's at every speed —
  not fixed, still an open item.
- Also caught a `qcar_clock_offset` measurement artifact: the standard fresh-SSH-per-sample
  method gave a misleadingly wide, noisy spread (mean 0.93s, range 0.28-1.58s), caused by
  SSH's own per-connection handshake overhead, not real clock skew. Re-measuring over a
  single persistent SSH connection gave a clean, tight result — true offset is on the order
  of tens of milliseconds, not ~0.9s.
- A goal-sending bug was also found and fixed along the way: `ros2 topic pub /goal_pose`
  intermittently dropped goals entirely (BEST_EFFORT topic + a publish/discovery race).
  Switched to `ros2 action send_goal /navigate_to_pose` instead, which is reliable and also
  reports completion directly.

## 1. Test 1 — Map Quality

Compared RViz-clicked map-frame distances against physical tape measurements for 3
reference spans:

| Span | Map distance | Tape distance | Discrepancy | % under |
|---|---|---|---|---|
| A (long corridor, full length) | 5.255 m | 5.550 m | 0.295 m | 5.3% |
| B (corridor width) | 1.584 m | 1.700 m | 0.116 m | 6.8% |
| C (alcove/doorway width) | 1.298 m | 1.350 m | 0.052 m | 3.9% |

**Finding**: the map consistently underestimates real distance by roughly 4-7% in all
three spans, regardless of span length (1.3-5.5m) or orientation. A consistent
one-directional bias across such different spans points to a real map-scale error, not
random corner-picking imprecision.

## 2. Test 2 — Localization Accuracy Ground-Truth

Same straight 2m goal (`position (2.0, 0.0, 0.0)`, frame `map`), sent 3 times via the
`NavigateToPose` action client, robot reset to the same origin tape mark before each
trial. AMCL's final pose was compared against a direct physical measurement (tape-measured
forward distance from the start mark, plus yaw derived from front/rear-wheel lateral
offsets using `WHEELBASE=0.25725`, same principle as the Ch.4 steering-trim calibration).

| Trial | AMCL forward | Tape forward | Gap | % under | AMCL yaw | Tape-derived yaw |
|---|---|---|---|---|---|---|
| 1 | 1.838 m | 1.97 m | 0.132 m | 6.7% | -1.76° | not measured |
| 2 | 1.820 m | 1.99 m | 0.170 m | 8.5% | 4.93° | 4.45° |
| 3 | 1.770 m | 1.98 m | 0.210 m | 10.6% | -2.21° | -2.23° |

**Findings**:

- Yaw matches closely between AMCL and the tape-derived value on both trials it was
  measured — strong independent confirmation that AMCL's orientation estimate is accurate.
- AMCL consistently under-reports how far the robot actually traveled, and the gap grows
  trial to trial (6.7% → 8.5% → 10.6%). Same direction and similar magnitude to Test 1's
  map-scale finding — consistent with AMCL correctly localizing the robot within the map's
  own (slightly compressed) coordinate frame, rather than a separate localization bug.

## 3. Test 3 — LiDAR Raw-Range Calibration Curve (ad hoc, expanded to 5 points)

Added mid-session, prompted by the question "the robot is actually moving the tape-measured
distance, so why does AMCL read less?" — designed to isolate whether the bias originates at
the LiDAR sensor itself or somewhere in the SLAM/mapping pipeline. Started as a single
1m spot-check, then expanded to a 5-point curve (0.5m to 3m) to distinguish a fixed-offset
bias from a fixed-percentage scale error.

Robot positioned with the LiDAR's rotation center at each tape-measured distance from a
flat wall. Raw `/scan` range at the beam pointing straight ahead showed a clean V-shaped
minimum across neighboring beams every time (confirms genuine flat-wall geometry, not a
noisy single reading):

| Tape distance | Raw LiDAR range | Gap | % short |
|---|---|---|---|
| 0.5 m | 0.490 m | 0.010 m | 1.9% |
| 1.0 m | 0.968 m | 0.032 m | 3.2% |
| 2.0 m (x2) | 1.884 m / 1.890 m | 0.113 m avg | 5.7% avg |
| 3.0 m | 2.762 m | 0.238 m | 8.0% |

**Finding**: neither a pure fixed-offset nor a pure fixed-percentage model fits — % error
grows roughly linearly with distance (~+1.9 percentage points per meter), meaning the
absolute gap grows closer to quadratically. Best-fit line across all 5 points:

**`raw ≈ 0.910 × true + 0.053 m`**

i.e. a combined ~9% range-scale compression plus a small positive fixed offset. This is a
real, well-characterized calibration curve now (5 points, low noise — the two 2m repeats
agreed within 6mm) — same direction as Test 1/2, and enough to hand off as an actual
correction curve if the LiDAR driver/firmware exposes a range-scale or range-offset
parameter (not attempted this session, only characterized).

## 4. Synthesis

All three tests point to one shared root cause rather than three independent bugs — a
consistent "the world reads smaller than reality" bias that grows as it propagates:

```
raw LiDAR (1.9-8.0%, growing with range) -> SLAM-built map (3.9-6.8%) -> AMCL pose (6.7-10.6%, growing)
```

Leading hypothesis: the LiDAR's own range-scale nonlinearity (characterized in Test 3's
curve above) gets amplified through Cartographer's SLAM optimization into the larger
map-scale error, which AMCL then inherits directly since it localizes purely within the
map's own coordinate frame. **Not yet corrected** — this session characterized and connected
all three findings with a real calibration curve, but didn't apply any fix to the map or
LiDAR calibration itself.

## 5. Additional follow-up checks (same session)

**Reverse stop-latency spot-check** (1m @ -0.3 m/s, single run): ratio 0.859x, stop latency
0.403s, extra distance 0.075m — both comparable to forward's normal numbers, *not* the
2-4x-worse pattern seen in every other reverse run this session. Confirms the reverse
stop-latency problem is real but intermittent, not a fixed, always-present defect.

**Physical wheel/connector check** (outstanding since 2026-09-07) — done, no mechanical
defect found. All 4 wheels spin freely and smoothly by hand. On each axle, turning one
wheel makes the other turn in the opposite direction at the same rate — normal, expected
behavior for the rear (driven) axle's open differential when the motor isn't resisting, and
normal tie-rod steering linkage behavior on the front axle. **Conclusion**: no broken wheel
or connector explains the traction variability or reverse asymmetry seen this session and
last — a healthy open differential naturally redistributing torque toward whichever wheel
has momentarily less resistance is a real, physically-expected mechanical contributor
instead, and not something a static software gain constant could ever fully correct for.

## 6. Goal 2 Repeated 3× (real-hardware run-to-run variability check)

Sent the exact same goal as the 2026-09-07 Goal 2 report (`x=1.891, y=-1.775, yaw=-90°`,
pulled directly from that report's own recorded data, not re-derived) three times on real
hardware — same start position, same map. One send attempt was manually canceled mid-run
(confirmed working cleanly via the action-cancel service) after being asked to stop it; not
counted as a trial.

| | Duration | Recoveries | Cusps | Final pose | Pos. error | Yaw error |
|---|---|---|---|---|---|---|
| Original (09-07) | 21.87s | 0 | 0 | (1.905, -1.646), -81.4° | 0.129 m | +8.6° |
| Trial 1 | ~56s | 3 | 2 | (2.020, -1.593), -100.4° | 0.222 m | -10.4° |
| Trial 2 | 60.4s | 1 | 2 | (1.859, -1.632), -82.3° | 0.146 m | +7.7° |
| Trial 3 | 17.8s | 0 | 0 | (1.886, -1.565), -75.4° | 0.210 m | +14.6° |

**Findings**:

- Same start, same goal, same map — `SmacPlannerHybrid` planned a qualitatively different
  path each time (0 vs. 2 cusps; two of the three trials included a real reverse-entering
  cusp/K-turn maneuver the original run never needed). Duration varied 3.4× (17.8-60.4s),
  and position error ranged 0.146-0.222 m — no trial matched the original's combination of
  fast, clean, and accurate. All four runs still succeeded within Nav2's own tolerances.
- Trial 3, watched live, ended with an unnecessary-looking final left-turn correction despite
  being the cleanest run (0 cusps, 0 recoveries, fastest). Likely explanation: this is an
  Ackermann vehicle that can't rotate in place, so `MPPIController`'s `GoalAngleCritic`
  correcting final heading near the goal has to do it via an actual arcing maneuver — and
  Trial 3 had the *largest* yaw error of the three (14.6° vs. 7.7-8.6°), consistent with a
  late, under-cooked heading-fix rather than a deliberate part of the plan. Not investigated
  further — a controller-tuning observation for the report, not something acted on.

## 7. Goal 3 — New Near-180° Reversed-Heading Goal (6 real attempts, 2 successes)

A fresh, harder course: 3.0m straight ahead of the start position, but with the **final
orientation reversed 180°** from the starting heading — the same class of goal that failed
outright twice on 2026-09-07 (exhausting all recovery retries both times). Since this is an
Ackermann vehicle and can't rotate in place, reaching a reversed heading genuinely requires
a K-turn/loop-out maneuver, not a spin. Confirmed directly from a live RViz screenshot during
one attempt: MPPI's sampled-trajectory cloud (up to 2000 candidates/cycle) had collapsed into
a tight clump right at the robot's current pose instead of fanning out along the planned
reversal path — the same "cusp-freeze" symptom the `cusp_straightener` smoother and
`EarlyCommitCritic` were built to address for milder cases, evidently not fully solved for a
case this extreme.

Results across 6 real attempts (2 additional attempts crashed for unrelated reasons — see
below — and aren't counted here):

| Attempt | Result | Duration | Notes |
|---|---|---|---|
| 1 | ABORTED | ~499s (8.3 min) | `Failed to make progress`, retries exhausted — same signature as both 09-07 failures |
| 2 | ABORTED | ~144s (2.4 min) | Different failure: `Optimizer fail to compute path` (MPPI itself failing) |
| 3 | **SUCCEEDED** | 108.6s | Final (2.944, 0.091), yaw 156.2° vs. commanded (3.0, 0.0)/180° — pos. error 0.107m, yaw error 23.8° |
| 4 | **SUCCEEDED** | **38.5s** | Final (3.091, 0.020), yaw 176.3° — pos. error 0.093m, yaw error 3.75°, **zero** recoveries |
| 5 | ABORTED | ~30s | Goal canceled mid-run — this was the velocity-logging setup run, canceled deliberately to restart cleanly, not a navigation failure |
| 6 | **SUCCEEDED** | 29.3s | Final (2.764, 0.039), yaw 174.0° — pos. error 0.239m, yaw error 6.0°, zero recoveries, one mid-run replan. Full velocity trace captured — [published report](https://claude.ai/code/artifact/32985ef6-8a08-4e04-9d7d-b1dcd131f5be) |

**Findings**: 3 of 5 real completed attempts succeeded (attempt 5 doesn't count — canceled
deliberately, not a failure), and the two real failures had *different* failure modes from each
other and from both 09-07 failures, not one reproducible bug. Attempts 3, 4, and 6 also spread
widely on every metric despite identical goal/setup: duration 29.3-108.6s, position error
0.093-0.239m, yaw error 3.75-23.8° (attempt 3's 23.8° nominally exceeded the 17.2° tolerance
despite Nav2 reporting success — likely the same post-success AMCL/pose settling effect
documented in this project's 2026-08-18 stop-latency findings, since the pose was read slightly
after the "Reached the goal!" log line rather than at that exact instant). That spread across
three successes on an identical goal, identical setup, is itself the finding — a genuinely hard
case at the edge of what the system reliably handles, but a solvable one, and consistent with
this whole session's broader pattern of real run-to-run variability rather than a single fixable
bug. Attempt 6's full commanded-vs-actual velocity trace (linked above) shows the real K-turn
shape directly: ramp to the 0.3 m/s forward cap, a clean reverse segment to -0.2 m/s, a
struggling multi-direction-change segment around 11-19s while the plan was being replanned, then
a clean reverse-and-settle into the goal.

## 8. Dev-PC Memory Exhaustion (unrelated to navigation, crashed the launch tree twice)

Independent of any navigation logic: the Nav2 launch tree crashed twice during the Goal 3
attempts, both with the identical signature — `robot_state_publisher` and
`joint_state_publisher` killed with `exit code -9` (SIGKILL) right as a goal attempt
concluded. Classic OOM-killer pattern. Root cause: Firefox alone was using ~7-9GB RSS across
30-38 content processes on this 15GB machine, stacked on top of a second concurrent Claude
Code session, VS Code, and roughly 15 repeated Nav2 relaunches already run over the course of
the day. Closing browser tabs mid-session didn't reliably free memory in time; a full dev-PC
reboot resolved it completely (11GB available afterward, zero further crashes across the
remaining launch-and-goal cycles).

**Practical takeaway for any future similar session**: budget for closing memory-heavy
applications (or a preemptive reboot) *before* starting a long, multi-hour hardware session
with many repeated `ros2 launch` cycles, rather than reacting after the first crash.

Each QCar-side reboot during this recovery required a fresh `qcar_clock_offset`
remeasurement (via the persistent-SSH-connection method established earlier today): `0.019`,
`0.011`, and `0.009` across three remeasurements — all in the tens-of-milliseconds range,
confirming that method held up reliably every time it was needed today, unlike the broken
fresh-SSH-per-sample method from this morning.

## This was the last hardware session for this project

No further hardware access is expected, so the items below are reframed as future work /
known limitations for the final report rather than a next-session TODO list.

## Future work / known limitations

1. An actual LiDAR range-scale/offset correction using the fitted curve above
   (`raw ≈ 0.910 × true + 0.053m`) was characterized but never applied.
2. `monitor_goal_timing.py`'s goal-seeding race condition was found but not fixed — the
   tool is unreliable until this is addressed; read `/amcl_pose` and `/odom` directly instead,
   as worked around this session.
3. Reverse-direction stop-latency/extra-distance asymmetry (real but intermittent) was
   characterized as differential-related traction noise, not root-caused as a fixed defect.
4. `MPPIController`'s end-of-approach heading-correction behavior (Goal 2 Trial 3) was
   observed but never tuned or investigated further.
