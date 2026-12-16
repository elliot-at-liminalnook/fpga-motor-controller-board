# Advanced conventional control on cheap drives (Investigator 6, slug `control`)

**Status: final for this session, 18:00 EST 2026-12-16.** All numbers are simulation
(the frozen single-finger C++ bench, or my copy of it, which reproduces the
frozen bench bit for bit when the new fields are off) or calculation unless
labelled. There are no physical measurements of these designs. Only
train/tune/development devices were used; transfer and choice were not touched.

## Headline

1. **The one-gram gap on relaxing objects is a control-law gap, and a gated
   type-2 ("creep") term closes it on development devices for every drive that
   already has fine motion (direct drive, or a gearmotor with a motor-shaft
   encoder and a dither sized to its friction band).** Mode 4 integrates the
   force error once, so on an object that keeps relaxing it runs with a lag
   `move/(omega*comp)` (hand calculation matches the simulated window errors
   within 7 %). The lag shrinks from 0.57 to 0.17 gf between test windows as
   the relaxation slows, which the test reads as a 0.4 gf step error (limit
   0.25 gf). Integrating once more, but only while the slow mean of the
   commanded motion shows steady one-way travel (the gate), gives on
   development 0–63 (29 reference one-gram successes; chosen on tune only):

   | Drive (sensor) | One gram, ki 0 → gated creep | six-family mean retention |
   |---|---|---|
   | adversary candidate: N20 10:1 + 10:1 capstan, motor encoder, 3 N dither, Phidgets-like cell + tare | 20 → 28 (8 gains, 0 losses, p = 0.008) | 0.942 → 0.988 [0.971, 1.000] |
   | same with 5 mN output-hinge friction | 20 → 28 | 0.936 → 0.982 [0.965, 0.996] |
   | Pololu 150:1 + motor encoder + 10 N dither (bridge) | 20 → 26 (6/0, p = 0.03) | 0.942 → 0.976 [0.952, 0.994] |
   | FIT0483 100:1 + motor encoder + 8 N dither (bridge) | 20 → 24 (4/0, p = 0.13) | 0.942 → 0.965 [0.937, 0.987] |
   | GM2804 direct (bridge) | 18 → 24 (7/1, p = 0.07) | – |

   All other families unchanged (Squeeze 48/50; 1, 2, 4, 10 at 64/64; Fragile
   62/64 with a 5 mN hinge either way). The term costs no measurable heat or
   motion. Everything keeps the reference cable and face from `cheap()`, rigid
   gear stick unless stated, and is unconfirmed on transfer (I did not touch
   transfer; requested from adversary).
2. **The ungated creep term fails with any output-hinge friction** (5 mN:
   10 → 4 of 14 on development 0–31) because it winds up across the hinge dead
   band on non-relaxing objects. Error-band, leak and filtered-error
   anti-windup variants failed; the motion gate works. Worn gears still need
   friction and dither re-identification (x1.5 friction, old constants: 1 → 3
   of 14; re-identified: 10 → 13 of 14).
3. **No controller alone makes a non-backdrivable brushed gearmotor with its
   stock output-side encoder do the one-gram family.** Retuning mode 4 (24
   settings) never beat 1/8. A new event-triggered adaptive impulse controller
   (mode 5) keeps 9/29 (Pololu model) and 5/29 (FIT0483) of reference
   one-gram successes on development 0–63, versus 11/29 and 16/29 for the
   previous 112 mA, 239 Hz dither and 3/29, 6/29 for plain mode 4. Its
   advantage is operating cost, not capability: about a fifth of dither's
   hold copper loss (0.041 vs 0.196 W) and a fortieth of its rotor motion. It
   needs 4 kHz force samples with under 1 ms latency (dither does not). The
   finest correction a pulse can make on the bench gear is a 0.3–0.5 gf
   stick-slip quantum, as large as the ±0.25 gf tolerance; the hand 1-DOF
   pulse model predicts much smaller steps and is falsified for short pulses.
4. **Cogging feedforward** (requested by the integrator for motors) is
   implemented in my copy: with 4.7 N of cogging on the GM2804 model, an exact
   map lifts Hold 10 to 15/16 and Track 0 to 7/16; a 0.3 rad phase error
   loses most of that.

## Terms

- **Stiction / friction band**: a gear that is not moving resists any torque up
  to a breakaway level. Here the bench law is `dry + per_load*|load|`
  (revc/force/bench/tendon.hpp). If the band exceeds the load the gear is
  *non-backdrivable*: the load cannot turn the motor.
- **Stick-slip / hunting**: an integrating controller ramps current while stuck,
  breaks away, overshoots, sticks again. Produces a limit cycle.
- **Impulse (pulse-width) control**: fire a short current pulse just above the
  breakaway level; in a simple 1-DOF model the moving distance grows with the
  square of its width (on this bench it does not, see Experiment B). Adapt
  the width from the observed force change. Known since Yang and Tomizuka (1988,
  ASME J. Dyn. Sys. Meas. Control, adaptive pulse-width control for positioning
  under stiction; cited from the literature, not re-read in this session).
- **Dither**: continuous vibration added to the current (HOLD.md). Impulse
  control is not dither: between corrections the current is constant and the
  rotor is still.
- **Type-1 / type-2 loop**: a type-1 loop integrates the error once and
  follows a constant target with zero error but a moving (ramping) target
  with a constant lag. A type-2 loop integrates twice and also follows a
  ramp with zero lag. An object that keeps relaxing under a held force is a
  ramp disturbance.
- **Creep term**: my name for the extra integrator that makes mode 4 type-2.
- **Gate**: a condition that switches the creep integrator on only while the
  controller is steadily moving one way, the signature of a relaxing object.
- **Anti-windup**: any rule that stops an integrator building up while the
  plant cannot respond (here, while a hinge or gear is stuck).
- **Retention**: the fraction of the reference's successes a design keeps, per
  family; the protocol floor is 75 % per family.

## Setup

- Copy of the frozen bench in `revc/force/affordable/team/control/sim/`. Only
  changes: one include path in base.hpp, new law fields appended to law.def
  (`imp_*`, `creep_*`), new file `impulse.inc` (mode 5), the creep term in
  motion.inc (about 25 lines after the seek clamp), and in control.hpp: call
  `impulse()` when mode>=5, the cogging feedforward line (law `wave`,
  `wave_order`, `wave_phase` used as a per-device map), diagnostics in unused
  readout fields learned/alert/guard/phase. Every new field defaults to off.
- Loader `team/control/bench.py` mirrors `lab.native()` and builds into
  `revc/out/affordable/team/control/build/<hash>/trial.so` (through `team/q`, or
  `team/run` for single-core rebuilds under 30 s as the integrator approved).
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
tailoring. The principled fix, handing errors above `imp_big` = 0.03 N back
to the continuous loop, restores 12/14 (development 0–15, family 5).

**Final mode 5 numbers, development 0–63** (29 reference one-gram successes,
`imp_big` 0.03, other fields default; `fin5_f3_*.csv`, frozen-bench dither and
mode 4 from `dither_ref_development_*.csv`):

| Drive, family 3 retained | mode 4 | mode 4 + 112 mA dither | mode 5 impulse |
|---|---:|---:|---:|
| Pololu 5219 model | 3/29 | 11/29 | 9/29 |
| FIT0483 model | 6/29 | 16/29 | 5/29 |

None reaches the 75 % floor (22/29). Settings tried on tune that did not
help: drift-predictive firing (`imp_drift`), split pulses (`imp_split`),
earlier entry (`imp_quiet` 10 ms), lower starting amplitude
(`imp_margin` 0.7–0.9), smaller step cap (`imp_step`).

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

## Experiment C: second integrator for relaxing objects (`creep_ki`)

**Mechanism (calculation, checked).** Mode 4 turns force error e into a
contact-side velocity `move = omega*comp*e` (motion.inc; omega = 95 or 78 /s,
comp = nominal compliance at the request). On an object that keeps relaxing
the loop must keep moving, so it carries a lag e = move/(omega*comp). On
GM2804 development devices 2, 18, 26 (all "delayed" material) the measured
window errors match this within 7 % (0.57, 0.17, 0.16 gf on device 2;
`test_creep.py`, tolerance 10 % + 0.03 gf). The lag shrinks between the
pre-step and step windows because the relaxation slows, and the one-gram test
reads that change as step error (0.38–0.45 gf > 0.25 gf).

**Fix.** A type-2 term: `creep += creep_ki*comp*e*dt`, clamped to
±`creep_max` m/s and added to the velocity correction; active only on a steady
request ≥ 0.5 N (reset if the request moves > 0.02 N or on opening). Defaults
off; with `creep_ki` = 0 the copy is bit-identical to the frozen bench.

**Selection on tune only** (32 tune devices, 18 reference one-gram passes):

| Drive (cheap() cable/face) | ki 0 | 400 | 1600 | 3200 | 6400 |
|---|---:|---:|---:|---:|---:|
| GM2804 mode 4, max 0.3 mm/s | 7 | 7 | 9 | – | – |
| GM2804 mode 4, max 1 mm/s | 7 | 10 | 10 | – | 10 |
| motors n20_10x10 + 3 N dither, bridge | 9 | 10 | 13 | 12 | 10 |
| adversary candidate (+ Phidgets-like cell, tare) | 10 | 14 | 15 | – | – |
| FIT0483 + 112 mA dither, stock encoder | 6 | 3 | 5 | – | – |
| Pololu 5219 + 112 mA dither, stock encoder | 5 | 4 | 6 | – | – |

Chosen: `creep_ki` = 1600, `creep_max` = 0.001 m/s.

**Evaluation on development 0–63** (reference successes 64, 64, 29, 64, 50,
64; `pairs.py`, whole-device bootstrap):

| Drive | One gram ki 0 → 1600 | gains / losses | six-family mean, 95 % interval |
|---|---|---|---|
| GM2804 mode 4 | 18 → 21 of 29 | 6 / 3 (p = 0.51) | 0.930 → 0.947 [0.918, 0.975] |
| n20_10x10 + 3 N dither, bridge | 16 → 24 of 29 | 8 / 0 (p = 0.008) | 0.919 → 0.965 [0.939, 0.987] |
| adversary candidate | 20 → 27 of 29 | 7 / 0 (p = 0.016) | 0.942 → 0.982 [0.962, 0.997] |

Other families were unchanged in every row (Squeeze 48/50; 1, 2, 4, 10 at
64/64). The gains are the delayed-relaxation objects (devices 2, 18, 26, 34,
42, 50, 58) plus one wu_b (33).

**Stress tests of the candidate + creep** (one change at a time):

| Change | population | One gram ki 0 → 1600 |
|---|---|---|
| time step refined x2 / x4 | dev 0–31 | 10 → 13 of 14 / 10 → 13 of 14 (converged) |
| inherited gear presliding (not rigid) | dev 0–31 | 7 → 10 of 14 (Squeeze 24 → 25 of 26) |
| gear friction x1.5, constants and dither re-identified x1.5 | dev 0–31 | 10 → 13 of 14 |
| gear friction x1.5, old constants | dev 0–31 | 1 → 3 of 14 (worn gear fails either way) |
| output-hinge dry friction 5 mN | dev 0–31 | 10 → 4 of 14 |
| output-hinge friction 2 mN / 5 mN | tune | 10 → 8 / 9 → 5 of 18 |
| hinge return stiffness 100 / 200 N/m | tune | 10 → 14 / 9 → 9 of 18 |

With hinge friction the creep term fixes the relaxing objects (wu_b, delayed
pass) but the hard, medium and index objects now fail with 0.3–0.4 gf step
error: the second integrator winds up across the hinge dead band. Three
anti-windup variants failed on tune (ki 1600): integrate only errors under
0.2/0.5 gf (frictionless 10/18, 2 mN 0–1/18), leak 2 or 8 /s (frictionless
16/18 but 2 mN 6–7/18, 5 mN 6/18), integrate a 2 or 6 Hz filtered error
(frictionless 9 and 4/18; with friction 0/18, the added lag destabilizes the
type-2 loop). An adaptive scheme that turns the term on only for objects
that are measurably relaxing is the next thing to try.


### Gated creep (`creep_vfc`, `creep_vmin`)

Integrate creep only while a 1.5 Hz low-pass of the commanded motion `move`
exceeds 0.2 mm/s. Hand rule: the delayed objects need 0.37–0.45 mm/s early
in the plateau (lag test above); hunting in a hinge dead band averages near
zero. Selection on tune, adversary candidate, One gram of 18:

| gate (mm/s) | hinge 0 | 2 mN | 5 mN |
|---|---:|---:|---:|
| no creep | 10 | 10 | 9 |
| ungated | 15 | 8 | 5 |
| 0.05 (3 Hz) | 14 | 10 | 7 |
| 0.1 | 15 | 15 | 11 |
| 0.2 (chosen) | 15 | 15 | 14 |
| 0.4 | 16 | 16 | 15 |
| 0.8, 1.6 | 10 | – | 9 (gate never opens) |

**Hand check of the gate signal** (`test_creep.GateSignal`). A delayed
object with a 0.57 gf lag needs move = omega*comp*e = 95 /s x 0.678 mm/N x
0.57 gf = 0.36 mm/s of steady motion (calculation). On the candidate with a
5 mN hinge and creep off, the median of the gate signal over the steady hold
is 0.39–0.43 mm/s on delayed devices 2, 18, 26 (gate open 81–88 % of the
time), 0.69–0.70 mm/s on wu_b devices 1, 9, and 0.02–0.04 mm/s on hard,
medium and index devices 13, 7, 11 (open 8–28 % of the time, in short
bursts). The test fails if the delayed medians leave x0.5–2.5 of the hand
value or the non-relaxing ones exceed 0.1 mm/s.

Tune, all six families, candidate with the chosen gate: One gram 10 → 15
of 18; Touch, Fragile, Hold, Squeeze, Track all 100 % with and without
(`cand_tune_gate.csv`).

**Cost for embedded (calculation).** Per control tick the gated term adds two
first-order filter updates, one comparison and one clamped accumulate: about
eight multiply-adds and two state variables at 20 kHz, plus a reset rule on
request changes. Four law constants. No new sensor.

0.2 was chosen over 0.4 because it sits a factor of two from both the
friction-sensitive (0.1) and the never-open (0.8) settings. The gate makes the
term mostly an early, one-time estimate of the relaxation rate that is then
held (no leak), which is why it survives the hinge dead band. Development
results are in the headline table (`gate_od*_*.csv`, `gm_gate_*.csv`,
`geared_dev_*.csv`). Heat/motion proxies, candidate, family 3, median: hold
copper 0.279 W both ways, hold rotor motion 0.1 rad/s both ways, trial heat
0.223 vs 0.220 J.

### Gate under combined wear and hinge friction (development 0–31)

Adversary's failing combination (dither x1.35, gear friction x1.35 with the
old constants, 4 mN hinge friction), One gram of 14 reference successes:
no creep 7, ungated creep 3, gated creep 9. Squeeze 25/26 and Track 32/32 in
all three. The gate turns the ungated term's abrupt collapse into a fallback
that was never worse than no creep in any case I ran. (Other investigators'
results, for context, not mine: adversary ran the ungated term on transfer,
48–96 devices, 97.05 % mean with dither x1.35; motors recommends a 4 N
dither, 1.3x the band, and band re-measurement before x1.3 wear.)

### The reference design does not use this loop

The $805 reference runs controller mode 1 (law.def default); the creep term
lives in the staged loop (mode 4) and has no effect on it: the reference with
the gated law set keeps exactly its 29/64 one-gram passes and all other
families (`refcreep_*.csv`). The reference passes the delayed objects with
its own loop. In absolute counts the candidate with gated creep passes 40 of
64 development one-gram trials against the reference's 29; the protocol's
retention counts only the reference's successes, so it reads 28/29.

### Leader configuration checks (development 0–63, gated creep, six families)

| Gear model, dither | mean retention ki 0 → gated creep | One gram of 29 |
|---|---|---|
| rigid stick, 3 N | 0.942 → 0.988 [0.971, 1.000] | 20 → 28 |
| rigid stick, 4 N (motors' 1.3x band rule) | 0.942 → 0.982 [0.962, 0.997] | 20 → 27 |
| inherited presliding, 3 N | 0.915 → 0.959 [0.930, 0.982] | 16 → 23 (8 gains, 1 loss) |
| inherited presliding, 4 N | 0.892 → 0.933 [0.899, 0.964] | 12 → 19 (below the 75 % floor) |

With the presliding gear model the larger 4 N dither costs one-gram passes
with or without creep (16 → 12 without). So the "bigger dither for wear
margin" rule and the presliding model pull in opposite directions; which gear
model is right is a measurement question (presliding stiffness of a real N20
gear train), not one this bench can answer. Files `lead_*.csv`.

### Reduced sensing with the gated creep (candidate, development 0–31)

- Bridge noise x3 (3.1 mN rms): One gram 10 → 13 of 14 (same as nominal);
  Squeeze 25/26 both ways.
- Force rate 400 Hz (force_period 50): One gram 10 → 12 of 14, but Squeeze
  falls to 17/26 without creep and 15/26 with it. The 3 N dither runs at
  239 Hz, above the 200 Hz Nyquist limit of a 400 Hz reading, so a dithered
  geared design needs the force reading well above the dither frequency
  (calculation; not swept further). The GM2804 results from sensing/embedded
  (400 Hz costs nothing) do not transfer to dithered drives.

## Methods in the brief that I did not build, and why

- **Disturbance observer, LuGre friction model, Kalman filter.** While the
  gear is stuck the output does not move, so an observer sees no signal to
  estimate friction from; on the drives where the gear does move (motor
  encoder plus dither) the remaining error was a ramp from object
  relaxation, which the type-2 creep term removes more simply. A Kalman
  filter on the bridge reading would help only if noise limited the result;
  bridge noise x3 changed nothing (one gram 13/14 either way). Not tested,
  so not ruled out.
- **MPC.** Not attempted; the 20 kHz loop and the time available made it
  the lowest priority. Not ruled out.
- **Hysteresis inversion.** The Phidgets-like cell hysteresis (±0.195 gf)
  was present in the candidate runs; the creep term reached 28/29 without
  inverting it. Not tested separately.
- **Impedance and series-spring force control.** Mode 4 is already a
  series-compliance force loop (it moves the end of a virtual spring); I
  kept it rather than build a second.
- **Controlled dither.** Used as the baseline (112 mA, 239 Hz on stock
  drives; motors' 3–10 N dither on encoder drives); mode 5 is the
  no-dither alternative.

## Failed hypotheses (kept with numbers)

- Retuned mode 4 (friction compensation x0–1.5, rate x0.5–2) on brushed
  gearmotors with stock encoders: at most 1/8 one-gram (Experiment A).
- Adaptive impulse hold beats dither: no. Development 0–63: 9/29 (Pololu)
  and 5/29 (FIT0483) vs dither 11/29 and 16/29. Only cheaper to run.
- Pulse displacement scales with width squared (hand 1-DOF): falsified for
  pulses under ~3 ms; bench steps have a 0.3–0.5 gf floor.
- Drift-predictive impulse firing (`imp_drift`): no gain (tune Pololu 6 → 6,
  FIT0483 4 → 3 of 18).
- Pulse splitting as input shaping (`imp_split`, 5 ms gap): no gain.
- Starting the impulse regime early (`imp_quiet` 10 ms): worse.
- Lower starting pulse amplitude with breakaway search (`imp_margin` 0.7–0.9):
  no gain.
- `imp_min` = 4.2 N fixes the squeeze regression but only by sitting between
  two test levels: rejected as test tailoring; `imp_big` = 0.03 N
  (hand large errors to the continuous loop) used instead (12/14 vs 13/14).
- Ungated creep with hinge friction; creep with error band, leak, or
  filtered error as anti-windup (numbers in Experiment C).
- Creep on stock-encoder brushed drives with the 112 mA dither: no gain.

## Candidate architectures (installed $ from econ, not mine)

| Architecture | installed $/hinge (econ, allowances) | evidence here (development 0–63, sim) |
|---|---|---|
| N20 10:1 + 10:1 capstan + MT6701 motor encoder + 3 N dither + Phidgets 3132 cell, **gated creep law** | $159.14 full boundary, $149.17 with gain-only station (econ 17:15 post) | 0.988 [0.971, 1.000]; 0.982 with 5 mN hinge; every family ≥ 93 % |
| Pololu 150:1 + motor encoder + 10 N dither + bridge, gated creep | not priced by me | 0.976 [0.952, 0.994] |
| FIT0483 + motor encoder + 8 N dither + bridge, gated creep | not priced by me | 0.965 [0.937, 0.987] |
| Stock brushed gearmotor (output encoder) + impulse hold, no dither | cheapest drive, no encoder change | one gram ≤ 9/29: fails the 75 % floor |

All rows keep the `cheap()` reference cable and compliant face and a
frictionless output hinge unless stated; the price rows must include those.

## What these checks do not cover

- Families 6–9 (not in this bench). Transfer and choice populations
  (untouched). Physical hardware of any kind.
- Gear presliding is rigid unless stated (inherited presliding: 7 → 10 of
  14 on development 0–31 with creep).
- Relaxation models other than the bench's materials; temperature drift of
  the cell; the real dither's acoustic and brush-wear cost.
- The creep gate threshold is a single number tuned on one population; its
  margin is a factor of two on tune.

## Items for the integrator

- Confirm the gated creep law on transfer for the leading candidate,
  including the combined wear + hinge cell (adversary's 17:46 transfer run
  used my build, apparently without the gate fields). If confirmed, the law fields are `creep_ki=1600,
  creep_max=0.001, creep_vfc=1.5, creep_vmin=0.0002` in my copy; the frozen
  `sim/control.hpp` would need the same lines (motion.inc, ~20 lines).
- A dithered geared design needs its force reading well above 2 x 239 Hz.

## Reproduce

```
# build my copy (single core, ~5 s; integrator approved team/run for <30 s)
RTIMEOUT=60 revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.control.bench
# tests (bit-for-bit copy, hand calculations, creep lag, gate signal and gate regression)
python3 -B -m unittest revc.force.affordable.team.control.test_copy \
  revc.force.affordable.team.control.test_handcalc revc.force.affordable.team.control.test_creep
# reference successes per device (development 0-63, tune 0-31)
for s in 0 32; do revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.control.refpass 32 $s; done
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.control.refpass 32 0 3 tune
# baseline and Experiment A
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.control.scan --n 8
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.control.tune4 8
# Experiment B (impulse), e.g. final setting on development 0-63
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.control.sweep5 32 3 hpcb,micro "{'imp_big':[.03]}" fin5_f3_0 "{}" development 0
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.control.robust 16 0 hpcb 3 rb_hpcb_b nominal,noise_x3,rate_400Hz,latency_5ms
# Experiment C (gated creep on the candidate), then paired statistics
for s in 0 32; do for k in 0 1600; do RTIMEOUT=118 revc/force/affordable/team/run python3 -B -m \
  revc.force.affordable.team.control.creep_cand 32 $s development 1,2,3,4,5,10 $k gate_od0._${s}_$k 1 \
  "{'world':{'output_dry':0.},'law':{'creep_vfc':1.5,'creep_vmin':.0002}}"; done; done
python3 -B -m revc.force.affordable.team.control.pairs gate_od0._0_0.csv,gate_od0._0_1600.csv,gate_od0._32_0.csv,gate_od0._32_1600.csv 1600
for m in micro hpcb; do for s in 0 32; do RTIMEOUT=118 revc/force/affordable/team/run python3 -B -m \
  revc.force.affordable.team.control.creep_geared 32 $s development $m 1,2,3,4,5,10 0,1600 geared_dev_${m}_$s; done; done
# cogging feedforward check
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.control.cogff 16 0 3,4,10 25 cog_k25
```

Outputs: `revc/out/affordable/team/control/*.csv`. Builds:
`revc/out/affordable/team/control/build/<hash>/trial.so` (current 590fea37…).
