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


## Reference support and the dither comparison (frozen bench)

The reference passes family 3 on 29 of the first 64 development devices
(indices 2, 4, 5, 7, 11, 12, 13, 18, 19, 23, 25, 26, 27, 29, 33–36, 39, 42, 43,
45, 50, 51, 53, 55, 58, 60, 61), enough for the protocol's 24-success support
rule. Files `ref_0_32_*.csv`, `ref_32_32_*.csv`.

Previous dither (112 mA, 239 Hz) on the FIT0483 model, 16 development devices,
family 3, one plant or sensor change at a time with the controller constants
left nominal (`robust_frozen.py`, files `rf_micro_a.csv`, `rf_micro_b.csv`):

| Variant | mode 4, no dither | mode 4 + dither |
|---|---:|---:|
| nominal | 1/16 | 6/16 (retains 4 of 7 reference passes) |
| motor dry friction x0.5 / x2 | 3 / 0 | 4 / 3 |
| load-proportional friction x0.5 / x1.5 | 2 / 0 | 6 / 7 |
| sliding ratio 0.6 / 0.95 | 2 / 1 | 6 / 5 |
| Stribeck speed x0.3 / x3 | 1 / 1 | 6 / 6 |
| time step refined x2 | 2 | 5 |
| bridge noise x3 / 400 Hz rate / 5 ms latency | 2 / 0 / 0 | 6 / 6 / 6 |

Dither passes devices 3 and 15, which the reference fails, and misses 2, 11, 13
which it passes. Adversary reports dither keeps only 4 of 9 reference passes on
the transfer population.

## Experiment B: adaptive impulse hold (mode 5)

Design (`team/control/sim/impulse.inc`). Above `imp_min` = 2 N and after the
request has been steady for 50 ms, hold the current at the band middle
`set/newton_A` (the gear is then furthest from breakaway in both directions).
When the 25 Hz-filtered force error exceeds 0.15 gf, fire one rectangular pulse
of amplitude `1.05*(coulomb + traction*set)/newton_A` above or below the
middle, wait 15 ms, and measure the change. Adapt the width by
sqrt(desired/observed) (displacement grows roughly with width squared); if the
change is under a quarter of the desired one, raise the amplitude 15 %
(breakaway search, i.e. online friction identification). One pulse aims at
70 % of the error, capped at 0.6 gf (ripple budget). Only priced signals: the
bridge reading, own commands, nominal catalogue constants. Pulse
widths come out at 1–12 ms.

Results (simulation; build 261ecc, default fields):

| Population, family 3 | mode 4 | mode 4 + dither | mode 5 impulse |
|---|---:|---:|---:|
| development 0–15, FIT0483 | 1/7 retained (1/16 abs) | 4/7 (6/16) | 1/7 (1/16) |
| development 0–15, Pololu 5219 | 1/7 (1/16) | 4/7 (6/16) | 4/7 (6/16) |
| tune 0–31, FIT0483 | 2/18 | 6/18 (10/32) | 3–4/18 depending on settings |
| tune 0–31, Pololu 5219 | 3/18 (incl. dev 28) | 5/18 (9/32) | 4–6/18 depending on settings |

Heat, motion and wear proxies, family 3, development 0–15, medians
(hold = last 400 ms of the unchanged 4.5 N trial; rotor motion from the
encoder-sampled angle, so dither motion below one count is undercounted):

| Pololu 5219 model | hold copper W | rotor rad/s in hold | direction reversals/s | trial heat J |
|---|---:|---:|---:|---:|
| mode 4 | 0.121 | 5.2 | 6.9 | 0.124 |
| mode 4 + dither | 0.196 | 56.9 | 65.7 | 0.184 |
| mode 5 impulse | 0.041 | 1.3 | 7.7 | 0.082 |

So on the Pololu model impulse control matches dither's one-gram count on
development devices with about a fifth of the hold heat and a fortieth of the
rotor motion. It does not beat dither, and neither reaches the protocol's 75 %
family floor. On the FIT0483 model it is worse than dither.

Side effect found: mode 5 entered the 4 N plateau of family 5 and lost the
squeeze (development 0–15: 8–9/14 retained versus 13/14 for mode 4): pulses
capped at 0.6 gf cannot close a 0.1–0.25 N plateau error in time
(`grip_worst_N` 0.17–0.25 N > 0.08 N). Raising `imp_min` to 4.2 N restores
13/14 but only because it sits between two test levels; rejected as test
tailoring. The principled fix (hand large errors back to the continuous loop,
`imp_big`) is in build 3.

Why the remaining one-gram failures (trace analysis, tune devices 1, 2, 9,
10): the relaxing materials (wu_b, delayed) lose 10–45 gf/s while the gear is
stuck; 0.6 gf pulses every ~20 ms slew at most ~30 gf/s, so the force runs
away (window means −8 to −44 gf). Also the motors investigator reports that
even an ideal frictionless motor with mode 4 keeps only 7/13 tune one-gram
cases; relaxation is a controller gap shared by all drives.


### Robustness of the impulse hold (Pololu model, development 0–15, family 3)

One plant or sensor property changed at a time; controller constants stay
nominal (friction changed after calibration). `robust.py`, files
`rb_hpcb_a.csv`, `rb_hpcb_b.csv`. Absolute passes out of 16:

| Variant | mode 4 | mode 5 impulse | mode 4 + dither (FIT0483, for scale) |
|---|---:|---:|---:|
| nominal | 1 | 6 | 6 |
| motor dry friction x0.5 / x2 | 2 / 0 | 4 / 4 | 4 / 3 |
| load friction x0.5 / x1.5 | 2 / 1 | 4 / 1 | 6 / 7 |
| sliding ratio 0.6 / 0.95 | 0 / 1 | 4 / 4 | 6 / 5 |
| Stribeck speed x0.3 / x3 | 0 / 1 | 4 / 5 | 6 / 6 |
| time step refined x2 | 1 | 5 | 5 |
| bridge noise x3 (3.1 mN rms) | 0 | 3 | 6 |
| bridge rate 400 Hz | 1 | 2 | 6 |
| bridge latency 5 ms | 0 | 1 | 6 |

The amplitude search absorbs friction changes up to x2 except a 50 % rise in
load-proportional friction (the band then exceeds the 1.05 x nominal starting
amplitude by too much to recover in the 250 ms before the test window).
Impulse control is a sampled-feedback method: it needs the bridge at about
4 kHz with under 1 ms latency. Dither does not.

### The smallest correction is a stick-slip quantum, not a pulse width

Hand calculation (1-DOF, `handcalc.pulse`): a 1.05 x half-band pulse should
move the contact force by 0.003 gf at 0.5 ms and 0.3 gf at 5 ms (roughly
width^2.3). The bench disagrees: every completed pulse moved 0.2–1.9 gf,
and pulses of 0.5–1.2 ms still moved a median of about 0.5 gf
(`test_handcalc.test_pulse_scaling` pins this gap). So on this gear model the
finest controllable step is about 0.3–0.5 gf, comparable to the one-gram
tolerance of ±0.25 gf. Success then depends on where the last quantum lands,
which matches simaudit's report that geared one-gram metrics are chaotic under
time-step refinement. Probable unmodelled causes in the hand model: PWM
current ripple acting as micro-dither and the static-to-kinetic friction drop
releasing stored spring energy. Not resolved.

## Experiment C: second integrator for relaxing objects (GM2804, mode 4 + `creep_ki`)

A relaxing object is a ramp disturbance; an integrating loop follows a ramp
with a constant lag. `creep_ki` integrates the velocity correction once more
(type-2 loop), active above 0.5 N on a steady request, clamped to 0.3 mm/s.
Chosen on the tune population (values 0, 100, 400, 1600; 1600 best at 9/18
vs 7/18, others 6–8/18, noisy). Then evaluated once on development 0–63
(`cr_dev_0.csv`, `cr_dev_32.csv`): reference passes 29; mode 4 keeps 18 (62 %),
mode 4 + creep keeps 21 (72 %): 5 gains (devices 2, 26, 29, 50, 58), 2 losses
(53, 61). A sign test on 5 vs 2 is far from significant (two-sided p ≈ 0.45,
calculation), so this is a lead, not a result. On the FIT0483 model creep makes
one-gram worse (2/18 to 0/18 on tune): it adds wind-up to stick-slip.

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
