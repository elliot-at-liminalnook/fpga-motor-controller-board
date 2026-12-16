# Advanced conventional control on cheap drives (Investigator 6, slug `control`)

**Status: in progress (updated 16:50 EST 2026-12-16).** All numbers are simulation
(the frozen single-finger C++ bench or my copy of it) or calculation unless
labelled. There are no physical measurements of these designs.

## Headline (provisional)

1. **Retuning an ordinary force loop cannot make a non-backdrivable brushed
   gearmotor do the one-gram family.** (simulation, 8 development devices) Across
   24 settings of friction compensation and correction rate on the FIT0483 and
   Pololu 5219 models, the best result was 1/8 (the reference passes 4/8).
   Calculation explains why: at 4.5 N the modelled gear friction band (5.8 N for
   FIT0483) exceeds the load, so current inside the band moves nothing and any
   integrating loop winds up and then lurches 2–5 gf.
2. **An event-triggered, adaptive impulse controller (new mode 5) is the
   conventional answer to stiction** and is under test. First screen: Pololu
   model 3/8 on one-gram (reference 4/8) with no continuous dither and a hold
   heat of about 0.04 W. Results below are being updated.

## Terms

- **Stiction / friction band**: a gear that is not moving resists any torque up
  to a breakaway level. Here the bench law is `dry + per_load*|load|`
  (revc/force/bench/tendon.hpp). If the band exceeds the load the gear is
  *non-backdrivable*: the load cannot turn the motor.
- **Stick-slip / hunting**: an integrating controller ramps current while stuck,
  breaks away, overshoots, sticks again. Produces a limit cycle.
- **Impulse (pulse-width) control**: fire a short current pulse just above the
  breakaway level; the moving distance grows with the square of its width. Adapt
  the width from the observed force change. Known since Yang and Tomizuka (1988,
  ASME J. Dyn. Sys. Meas. Control, adaptive pulse-width control for positioning
  under stiction; cited from the literature, not re-read in this session).
- **Dither**: continuous vibration added to the current (HOLD.md). Impulse
  control is not dither: between corrections the current is constant and the
  rotor is still.

## Setup

- Copy of the frozen bench in `revc/force/affordable/team/control/sim/`. Only
  changes: one include path in base.hpp, new law fields appended to law.def
  (`imp_*`), new file `impulse.inc`, two lines in control.hpp (call
  `impulse()` when mode>=5; diagnostics in unused readout fields
  learned/alert/guard/phase).
- Loader `team/control/bench.py` mirrors `lab.native()` and builds into
  `revc/out/affordable/team/control/build/<hash>/trial.so` (through `team/q`).
- `test_copy.py`: the copy reproduces the frozen bench **bit for bit** on mode 4
  (2 devices x gm28/micro/hpcb x families 1, 3(+1 gf), 5). Re-run after each
  rebuild.

## Baseline: the previous mode 4 controller on cheap drives

Simulation, 8 development devices, `common.cheap()` (keeps the reference
cable, face and bridge sensor; only motor, driver and controller change).
Successes per family (`revc/out/affordable/team/control/baseline.csv`):

| Profile | 1 Touch | 2 Fragile | 3 One gram | 4 Hold | 5 Squeeze | 10 Track |
|---|---:|---:|---:|---:|---:|---:|
| reference | 8 | 8 | 4 | 8 | 6 | 8 |
| FIT0483 (micro) | 8 | 8 | 1 | 8 | 6 | 8 |
| Pololu 5219 (hpcb) | 8 | 8 | 1 | 8 | 6 | 8 |
| FIT0522 (dc25) | 8 | 5 | 0 | 5 | 3 | 6 |
| GM2804 (gm28) | 8 | 8 | 4 | 8 | 6 | 8 |

Devices 0, 1 and 6 exceed 8 mm travel in family 3 for every drive, so they are
unwinnable in this bench; the reference passes 2, 4, 5, 7. With a force sensor
after the gearbox, the geared drives lose only the one-gram family. The
GM2804 holds 4.5 N with about 1.1–1.4 W of copper loss (simulation, last 400 ms
of the unchanged trial); the brushed gearmotors hold it with 0.05–0.13 W because
the gear friction carries the load.

## Experiment A: retune the existing loop (falsified)

`python3 -B -m revc.force.affordable.team.control.tune4 8` (frozen bench).
Friction-compensation scale (coulomb, traction) x0, 0.5, 1, 1.5 and correction
rate omega x0.5, 1, 2, both brushed models, family 3:

- best 1/8 for each motor (reference 4/8); 0/8 at 15 of 24 settings.
- No compensation: the gear sticks. Ripple 0.02–0.08 gf, step error ~1 gf
  (Pololu). Compensation: stick-slip, ripple 2–5 gf median, 18–19 gf at x1.5
  with fast rate.
- Hand calculation (handcalc.py): FIT0483 band at 4.5 N = 2.82 + 0.667*4.5 =
  5.82 N > 4.5 N, so non-backdrivable; forward breakaway needs (4.5+5.82)/90.4 =
  0.114 A; the simulated lurch occurs at 0.12–0.125 A (trace, device 2).
  Backward motion needs -0.015 A. Pololu: band 6.57 N, forward 0.117 A.

What it does not cover: other loop structures (a disturbance observer or LuGre
compensator still has to cross the same band; while stuck the output gives no
signal for an observer to use), refined time steps (simaudit reports geared
one-gram metrics move up to 1.8 gf with refinement).

## Experiment B: adaptive impulse hold (mode 5)

In progress.

## Failed hypotheses

- Retuned conventional loop (Experiment A): 0–1/8.

## Reproduce

```
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.control.bench   # build copy
python3 -B -m unittest revc.force.affordable.team.control.test_copy
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.control.scan --n 8
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.control.tune4 8
python3 -B -m revc.force.affordable.team.control.handcalc
```
