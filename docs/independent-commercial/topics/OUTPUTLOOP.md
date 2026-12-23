# How fast can a joint control force? Backlash decides first, then where the damping runs

**In an ideal drive model, nothing here needs custom hardware.** On our stiff example joint, cutting backlash to a tenth cut the error on a reversing request about five times. Raising current bandwidth 25 times cut it by about a third.

**One job must run inside the drive: damping the motor's speed.** moteus does this: we ran its stock code, and it takes a torque request and adds its own damping. ODrive 0.5.6 has the same sum in its code, which we read but did not run. We did not check VESC or closed drives, so ask before buying one. If the gears stay loaded one way, correction from an output torque sensor can then come from a 2 kHz loop beside the drive. Reversing torque needs the faster loop inside it.

**No electronics we tried controlled small, reversing torque through 0.33° of backlash at 20 Hz.**

These are simulations. We have no motors, drives or instruments and measured nothing. *Corrected 2026-12-22 01:08 UTC after an outside review; changes are listed below.*

## Terms

- **Total error:** everything wrong with the delivered torque: size, lateness, friction and clatter. 100% is as bad as holding the steady torque and ignoring the change.
- **Correction bandwidth:** the highest frequency at which feedback reduces a disturbance, such as friction, by at least 30%. We also require a 90% reduction at 1 Hz.
- **Current bandwidth:** how fast motor current follows its request (−3 dB). It is not output torque.
- **Damping in the drive:** the drive resists motor speed at its own 30 kHz rate, using the motor's encoder.

## With friction and backlash

Stiff joint, output torque sensor, measured friction from a commercial actuator. Entries are total error. Every row uses the same kind of controller, with damping in the drive, tuned twice; the better result is shown.

| Backlash | Torque loop | Current bandwidth | ±1.9 N·m reversing, 10 Hz | ±7.7 N·m reversing, 20 Hz |
|---|---|---:|---:|---:|
| 0.33° | 30 kHz, in the drive | 200 Hz | 65% | 53% |
| 0.33° | 30 kHz | 1 kHz | 47% | 39% |
| 0.33° | 30 kHz | 5 kHz | 46% | 37% |
| 0.11° | 30 kHz | 1 kHz | 23% | 18% |
| 0.03° | 30 kHz | 200 Hz | 21% | 11% |
| 0.03° | 30 kHz | 1 kHz | 11% | 8% |
| 0.33° | 2 kHz | 1 kHz | 91% | 69% |
| 0.33° | Computer, 2 ms delay | 1 kHz | 100% | 94% |
| 0.33° | No output sensor | 1 kHz | 99% | 82% |

- **Backlash matters most.** It was varied on one joint, whose stiffness is the project's assumption.
- **About 1 kHz of current bandwidth is worth having.** 5 kHz added almost nothing at 0.33°.
- **A slow torque loop buys little when torque reverses.** From a computer it did no better than having no sensor.
- At 0.33°, ±1.9 N·m stayed under 50% error only to about 10 Hz. At 20 Hz the best result was 75%.

We scored each tuning on 12 varied joints it had not seen. The typical error was close to the table. At 20 Hz the worst was up to about 11 points higher in these rows.

## Revision E's own 50 Hz test

The project does define a test: 8.64 N·m steady with ±3.456 N·m at 50 Hz, and the same swing reversing ([test stand](../../rev-c/SHORTLIST.md), read at commit `e77d0b5`). We missed this at first. Results on the stiff joint with 0.33° backlash:

| Electronics, 1 kHz current unless stated | Loaded one way: size, lateness, total error | Reversing: total error |
|---|---:|---:|
| 30 kHz torque loop | 95%, 6°, 12% | 106% |
| 30 kHz torque loop, 200 Hz current | 77%, 13°, 31% | 102% |
| 2 kHz torque loop | 82%, 28°, 48% | 100% |
| Computer, 2 ms delay | 86%, 66°, 103% | 100% |
| No output sensor | 84%, 14°, 28% | 100% |

- **Loaded one way, every row meets 50 Hz within ±3 dB**, even without an output sensor. On the softer cable-leg joint, no sensor gives only 65% and fails.
- **Reversing, none does anything useful.** At 0.03° the 30 kHz loop reaches 26%.
- **Much of the slow loops' error is lateness.** If the motion is known in advance, sending the request early would cut the computer row to about 15% and the 2 kHz row to 19%. That does not help with surprises.

So 50 Hz is reachable only when loaded one way. We still found no task that needs it, and the project's [force study](../../rev-c/EFFORT.md) calls it a proposal.

## Where each part must run

Correction bandwidth in Hz, without friction or backlash. Current bandwidth is 1 kHz and the motor encoder 14 bits unless stated.

| Joint | 30 kHz torque loop | 2 kHz alone | **2 kHz + damping in drive** | Computer, 1 ms + damping | Computer, 2 ms, alone | **2 ms + damping** |
|---|---:|---:|---:|---:|---:|---:|
| Heavy, stiff | 264 | 30 | **65** (117 with 17 bits) | 36 | 9 | **26** |
| Heavy, cable-leg stiffness | 197 | 87 | **112** | 63 | 24 | **37** |
| Heavy, printed gears | 318 | 82 | **101** | 56 | 29 | **40** |
| Series spring | 121 | 86 | **94** | 53 | 22 | **33** |
| Harmonic drive | 181 | 74 | **101** | 43 | 26* | **29** |
| Finger, stiff | 414 | 35 | **74** | 41 | 22 | **29** |
| Finger, soft tendon | 471 | 91 | **117** | 66 | 31 | **46** |
| Motor with no gears | 238 | 40 | 40 (84 with 17 bits) | 22 | 12 | 12 |

*Breaks our stability margin.

This table leaves friction out. Where this study does use finger tendon friction, it uses a projection that is probably about five times too low ([mechanics evidence](../EVIDENCE-MECHANICS.md)).

- **Revision E's 2 kHz local control is fast enough** for 50 Hz correction on geared joints, if the drive damps the motor. We earlier said it was too slow. That was wrong.
- **A computer with 2 ms delay stays below 50 Hz** even with damping in the drive.
- **Damping also makes contact safer.** We tried 80 combinations of contact stiffness and link weight. On the stiff joint, the 2 ms loop failed 25 alone and 8 with damping. The 2 kHz loop failed 25 alone, 15 with damping, and none with a 17-bit encoder. On the other geared joints no damped loop failed, except the stiff finger from a computer (2 at 1 ms, 10 at 2 ms). Those damped failures all had a link at 30% or less of normal weight, so a loop tuned with the leg on must be retuned for a bare output.
- **The motor with no gears is harder.** Damping barely helped it with a 14-bit encoder, and its loops still failed with many light links.
- **Current bandwidth:** in a 30 kHz loop without added damping, 200 Hz gave 89–279 Hz on geared joints and 5 kHz gave 128–653.

**Hand check.** Correction reaches about 0.073 divided by the total lag. With 2 ms of delay that gives 26 Hz. Every slow loop with damping on a geared joint landed within a factor of two.

## Simulated springs

Many robots make a motor act like a spring. This is the stiffest spring that stayed stable in every contact we tuned for (N·m/rad, 14-bit encoder).

| Where the spring runs | Current bandwidth | Stiff gears | Cable-leg stiffness |
|---|---:|---:|---:|
| Drive, 30 kHz | 200 Hz | 2,620 | 2,480 |
| Drive, 30 kHz | 1 kHz | 6,910 | 11,560 |
| Drive, 30 kHz | 5 kHz | 10,600 | 16,190 |
| 2 kHz, everything | 1 kHz | 829 | 1,160 |
| 2 kHz, damping in the drive | 1 kHz | 5,480 | 9,190 |
| Computer, 2 ms, everything | 1 kHz | 530 | 104 |
| Computer, 2 ms, damping in the drive | 1 kHz | 3,390 | 2,020 |

The [HyQ leg study](https://arxiv.org/abs/1406.4047) treats 1–2,000 N·m/rad as the useful range. **All but the two "everything" routes cover it, including 200 Hz current.** Encoder bits matter as much as current bandwidth: 12 and 17 bits gave 2,720 and 24,140 on the stiff joint at 1 kHz.

## Can a bought drive do this?

- **Torque request plus damping: yes on moteus** (vendor code executed). With position gain zero, a free simulated motor settled within 3% of torque divided by damping on c1, n1 and x1. The sum is at `fw/bldc_servo_control.h:1352-1363`. ODrive 0.5.6 has the same sum in velocity mode (`controller.cpp:359-381`, read, not run). We did not check VESC or closed drives.
- **Reading an output torque sensor:** our [force sensor study](FORCESENSOR.md) ran stock moteus in an emulator. A small added processor can run the torque loop at 2 kHz and send requests over serial. The drive can also close the loop itself by treating force as position, but its damping then acts on force, not motor speed, and the motor runs away if contact is lost.
- **Current bandwidth depends on the size of the swing.** The moteus 200 Hz setting gave 643–652 Hz for a 1 A swing on 3 A, but 451 Hz for 2 A and 207 Hz for 0.3 A around zero. A default limit of 10,000 A/s would also hold a 12 A swing (7.7 N·m here) to about 133 Hz. It can be raised ([adapter notes](../../../independent/commercial/adapters/moteus/README.md)).

## What published joints reach

Published figures, read 2026-12-21.

| Joint | Output bandwidth | Note |
|---|---:|---|
| [MIT Cheetah leg](https://fab.cba.mit.edu/classes/865.18/motion/papers/mit-cheetah-actuator.pdf) | 104 Hz | **Estimated by its authors** from the rise time of one step |
| [Stanford Doggo](https://arxiv.org/abs/1905.04254) | about 150 Hz | Light 3:1 belt drive |
| [Hip exoskeleton, 8:1](https://arxiv.org/abs/2004.00467) | 58–62 Hz | Authors' model said 73; they name damping and backlash |
| [Valkyrie elbow, series spring](https://sites.utexas.edu/hcrl/wp-content/uploads/sites/3888/2016/01/jfr-valkyrie-actuator-control-final.pdf) | 13 Hz, 70 with torque feedback | Motor power rose from 27 to 97 W between 30 and 82 Hz |
| [ANYdrive, series spring](https://echord.eu/public/wp-content/uploads/2018/01/D3.3-Integrated-Electronics-MODUL.pdf) | 70 Hz small, 24 at 10 N·m | Motor saturation |
| [RMD-X8](https://arxiv.org/abs/2605.24127) | 10 Hz as bought, 8 with an added spring, 28–30 with feedback | About three times the original motor |
| [Cycloidal gear](https://arxiv.org/abs/2410.16591) | 34 Hz at 5 N·m | – |
| [Rope capstan](https://www.osti.gov/biblio/1340266) | 28 Hz | Rope and shaft stiffness |
| [Blue arm](https://arxiv.org/abs/1904.03815) | 14 Hz | Belts; current control ran at 20 kHz |

In the passages we read, none names current bandwidth as the limit.

**Against these, our model** gives 73 Hz for the exoskeleton, so smooth models read high. It gets four of four stability outcomes right in the [UT delay experiment](https://arxiv.org/abs/1811.11573). For the RMD-X8 with its spring it is poor: 12–22 Hz without feedback and 13–25 with it.

## What the review changed

| Objection | Our check |
|---|---|
| Damping in the drive was never tried | **Right.** Added, with a two-rate model and tests |
| It lifts a 2 ms computer to 35–50 Hz | **Partly rejected.** We repeat 46–50 Hz, but those settings leave 71% of a disturbance at 1 Hz, so friction stays. Requiring 90% removal gives 26–46 Hz. With backlash and reversing torque, the gain vanishes |
| 2 kHz is not too slow | **Right**, without backlash. A 14-bit encoder is too coarse for the reviewer's best setting on the stiff joint (65, not 117 Hz) |
| 200 Hz current holds 2,580 N·m/rad, not 1,200 | **Right.** Our search stopped early. We now find 2,620 |
| "Tracking" counted only the matching sine | **Right.** The old 43 Hz figure had an error worse than doing nothing. Replaced by total error |
| The 50 Hz test already has a size and load | **Right.** Now run |
| Backlash and current rows used different controllers and a hidden 80 Hz cap | **Right.** One controller, no cap. The ranking holds |
| moteus current figures lacked conditions | **Right.** Given above |
| Cheetah figure is an estimate; RMD-X8 baseline missing | **Right** |
| Correction figures ignored slow errors | **Right.** The old rows left 65–71% at 1 Hz. A 90% rule was added |
| Ideal model; erratic cable-leg rows not mentioned | **Right.** The old 31, 12, 51 Hz rows were a tuning failure. New rows improve steadily with current bandwidth |

Old results are kept in `results/before_review/`. *Corrected on 2026-12-23:* the summary said that bought drives in general damp the motor's speed. We ran only moteus.

## What this does not show

- **Nothing was measured, and no bought drive was shown doing the whole job.** Vendor code was run only for torque plus damping, on a free motor.
- The drive is ideal: no torque ripple, current noise or heat. Sensor drift, bending of the robot, impact and torque sensors slower than 2 kHz are also missing.
- Several joint values are estimates, marked in [`mech.json`](../../../independent/commercial/studies/outputloop/mech.json). Backlash was studied on the heavy joint only, with a locked output.
- moteus filters motor speed differently from our model. We did not match the two at high frequency.
- Searches find good settings, not proven best ones. Stability was tested on a grid of contacts, not proven for all.
- The first physical test should be mechanical: lock one geared motor against a torque sensor, then measure backlash, friction, stiffness and torque response, both loaded one way and reversing.

## Reproduce

From `independent/commercial`. The sweeps are short single-thread parts, about 20–30 minutes in all.

```
studies/outputloop/run.sh
bin/light python3 -B -m unittest tests.test_outputloop
```

Results are in [`studies/outputloop/results/`](../../../independent/commercial/studies/outputloop/results/): `joint` feeds the backlash and 50 Hz tables, `linear` the correction table, `stiffness` the springs, `vendor_damping` the moteus check and `checks` the published cases.
