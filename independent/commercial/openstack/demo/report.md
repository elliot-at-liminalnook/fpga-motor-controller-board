# Demonstration report

Made by `demo/run.py`, 2026-12-22 04:15 UTC, in 32 s. **Simulation only, one nominal unit.** Runs passed: 19 of 19. Short model against the maker's code, comparisons within limits: 6 of 9 (one knee 3 of 3, leg 2 of 3, robot 1 of 3; in the robot only the left knee of 24 joints runs the maker's code). Leg against robot, both on the short model: 3 of 3 the same, which checks the bookkeeping and not the model.

`joint`: our short drive model. `switch`: the maker's control source on a switched motor. `mixed`: left knee at `switch`, 23 joints at `joint`.

## Runs

| Robot | Test | Drives | Result | Ended | Peak knee gear torque | More | Time |
|---|---|---|---|---|---:|---|---:|
| one knee | step | joint | pass | finished | 3.76 N·m |  | 0.4 s |
| one knee | step | switch | pass | finished | 3.77 N·m |  | 1.2 s |
| one knee | touch | joint | pass | finished | 5.91 N·m | push 9.3 N steady, 32 N peak | 0.5 s |
| one knee | touch | switch | pass | finished | 5.90 N·m | push 9.2 N steady, 32 N peak | 2.1 s |
| one knee | slip | joint | pass (left_knee at its torque ceiling 6% of the time: outside the short model’s trusted range) | aborted | 8.52 N·m | stopped after 25 ms, reached 0.71 rad | 0.2 s |
| one knee | slip | switch | pass | aborted | 8.50 N·m | stopped after 25 ms, reached 0.72 rad | 1.0 s |
| leg, 3 joints | step | joint | pass | finished | 1.70 N·m |  | 0.5 s |
| leg, 3 joints | step | switch | pass | finished | 1.70 N·m |  | 3.1 s |
| leg, 3 joints | touch | joint | pass | finished | 3.28 N·m | push 2.9 N steady, 38 N peak | 0.7 s |
| leg, 3 joints | touch | switch | pass | finished | 3.28 N·m | push 3.0 N steady, 38 N peak | 4.1 s |
| leg, 3 joints | slip | joint | pass | aborted | 7.64 N·m | stopped after 15 ms, reached 0.59 rad | 0.5 s |
| leg, 3 joints | slip | switch | pass | aborted | 7.62 N·m | stopped after 15 ms, reached 0.61 rad | 1.4 s |
| robot, 24 joints, on a stand | step | joint | pass | finished | 1.70 N·m |  | 1.9 s |
| robot, 24 joints, on a stand | step | mixed | pass | finished | 1.69 N·m |  | 3.2 s |
| robot, 24 joints, on a stand | touch | joint | pass | finished | 3.28 N·m | push 2.9 N steady, 38 N peak | 2.3 s |
| robot, 24 joints, on a stand | touch | mixed | pass | finished | 3.32 N·m | push 2.7 N steady, 38 N peak | 3.5 s |
| robot, 24 joints, on a stand | slip | joint | pass | aborted | 7.64 N·m | stopped after 15 ms, reached 0.59 rad | 1.0 s |
| robot, 24 joints, on a stand | slip | mixed | pass | aborted | 7.67 N·m | stopped after 15 ms, reached 0.61 rad | 1.4 s |
| robot, 24 joints, on its feet | stand | joint | pass | finished | 5.33 N·m | floor carries 159.0 N of 158.9 N, tilt 1.5° | 2.1 s |

## Where runs overlap

Angle: worst joint, RMS. Knee torque: left knee peak. Other joints: the worst one's peak torque, as a share of what is allowed, which is 10% or 0.05 N·m, whichever is more. For `slip`, all count up to the fault only.

| Compared | Test | Joints | Angle, mrad (limit 1) | Knee torque, % (10) | Other joints (1) | Impulse, % (5) | Time to stop, % (20) | Travel after the fault differs by |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| knee1/joint and knee1/switch | step | 1 | 0.018 | 0.057 | – | – | – | – |
| knee1/joint and knee1/switch | touch | 1 | 0.0033 | 0.14 | – | 0.14 | – | – |
| knee1/joint and knee1/switch | slip | 1 | 0.0092 | 0.22 | – | – | under 1e-6 | 0.015 rad |
| leg3/joint and leg3/switch | step | 3 | 0.037 | 0.068 | 1.1 **over 1** | – | – | – |
| leg3/joint and leg3/switch | touch | 3 | 0.71 | 0.077 | 0.074 | 1.1 | – | – |
| leg3/joint and leg3/switch | slip | 3 | 0.058 | 0.048 | 0.93 | – | under 1e-6 | 0.026 rad |
| robot24/joint and robot24/mixed | step | 24 | 0.02 | 0.19 | 1.5 **over 1** | – | – | – |
| robot24/joint and robot24/mixed | touch | 24 | 0.13 | 1.2 | 1.5 **over 1** | 2.3 | – | – |
| robot24/joint and robot24/mixed | slip | 24 | 0.15 | 0.42 | 0.062 | – | under 1e-6 | 0.028 rad |
| leg3/joint and robot24/joint | step | 3 | under 1e-6 | under 1e-6 | under 1e-6 | – | – | – |
| leg3/joint and robot24/joint | touch | 3 | under 1e-6 | under 1e-6 | under 1e-6 | under 1e-6 | – | – |
| leg3/joint and robot24/joint | slip | 3 | under 1e-6 | under 1e-6 | under 1e-6 | – | under 1e-6 | 0.000 rad |

**Known miss.** leg3/joint and leg3/switch, step: the lightly loaded ankle's gear teeth cross their play and hit once, for 2 ms. The height of that hit differs by 0.05 N.m, while the ankle's RMS torque agrees within 3 %. The short model does not predict such single hits.
**Known miss.** robot24/joint and robot24/mixed, step: the lightly loaded ankle's gear teeth cross their play and hit once, for 2 ms. The height of that hit differs by 0.08 N.m, while the ankle's RMS torque agrees within 3 %. The short model does not predict such single hits.
**Known miss.** robot24/joint and robot24/mixed, touch: the lightly loaded ankle's gear teeth cross their play and hit once, for 2 ms. The height of that hit differs by 0.11 N.m, while the ankle's RMS torque agrees within 3 %. The short model does not predict such single hits.

## Against a calculation by hand

Steady push on a smooth pad, with gears that have no friction or play.

| | Simulated | By hand |
|---|---:|---:|
| one knee | 11.34 N | 11.09 N |
| leg, 3 joints | 5.48 N | 5.51 N |

## Through the maker's Python library

The slip test on the leg, 3 joints, with a simulated robot in memory instead of a cable: ended aborted, largest difference in any value the program saw: 0. Hidden values are not available there, so checks that need them say: cannot tell.

## With message delays

All runs above deliver messages at once. With the modelled delays of the maker's USB adapter and four drives per cable, the 24-joint robot: `step` pass, knee shifted by 2.2 mrad RMS; `slip` pass, knee shifted by 1.6 mrad RMS, stopped after 13 ms.
