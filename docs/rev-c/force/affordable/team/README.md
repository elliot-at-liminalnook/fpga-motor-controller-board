# Parallel affordable-finger study: report index

**Twelve investigators and twelve independent reviewers studied one question on December 16, 2026, 16:25–19:15 EST: can a finger costing $25–$500 keep at least 90% of the $805.02 reference's capability?** The [affordability plan](../../../../../AFFORDABLE-PLAN.md) sets the question and the frozen [test contract](../PROTOCOL.md) sets the scoring. The [handover](../PARALLEL-RESEARCH-HANDOVER.md) states the combined result. Read this page to find which report answers which part.

Every number below is a simulation or a calculation. Prices are source prices read on December 16 or labelled allowances. Nobody has built or measured any of these designs.

## Terms used on this page

- **Retention**: the fraction of the reference's successes that a candidate also completes, averaged over the scored families. The protocol requires at least 90% on average and 75% in each family.
- **Families**: the ten protocol tasks. Families 1–5 and 10 (Touch, Fragile, One gram, Hold, Squeeze, Track) run in the frozen single-finger bench. Families 6–9 (Lift, Slip recovery, Obstruction, Put down) run only in a new two-finger model.
- **Unresolved**: the protocol's label for a family in which the reference succeeded fewer than 24 times. Such a family cannot pass or fail.
- **Development, tune, transfer**: separate simulated device populations. Investigators tuned on development and tune. Transfer was reserved for the adversary and the reviewers. The final 128 pairs were drawn only after the candidates were frozen.
- **Leader**: an N20 10:1 gearmotor with a 10:1 printed capstan, a motor-shaft magnetic encoder, dither (a small deliberate vibration of the motor command), a small bridge load cell at the tip and a free-air tare (zeroing the sensor in free air before each approach).

## How to read a line

Each report line gives the investigator's conclusion. The review line beneath it gives what survived. **Where a review refuted or narrowed a claim, the review's version governs.** Interface, commands and job queue are in the [shared interface](../../../../../revc/force/affordable/team/README.md).

## Reports and reviews

| Report | Conclusion | Independent review |
|---|---|---|
| [MECH](MECH.md) · mechanics | With a force sensor at the tip, friction in the finger's own output hinge decides the mechanics. An efficient backdrivable transmission and a 2–3 kN/m linear catalogue spring keep capability. A sliding joint after the spring does not. | [Review](MECH-REVIEW.md): direction supported, magnitudes overstated. The headline tune numbers were chosen in sample. On 32 transfer devices the linear 2 kN/m spring scored 0.941 against 0.919 for the reference cable. |
| [MOTORS](MOTORS.md) · drive | The leader's drive (about $32 of motor, encoder and capstan) matches the $39 GM2804 gimbal motor, but only with a force sensor after the transmission. | [Review](MOTORS-REVIEW.md): main claim survives on 96 transfer devices, 0.971 against 0.968 with rigid gear stick. The ranking above the FIT0483, the encoder rule and "matched in every check" are overstated. |
| [SENSING](SENSING.md) · sensor | A contact-side force sensor is the minimum: gain error ≤1%, free-air tare, hysteresis ≤0.2 gf, creep ≤0.1%. Sensorless, force-sensing resistor, 80 samples/s converter and magnetic skin options fail. | [Review](SENSING-REVIEW.md): mostly supported. On 48 transfer devices the bar sensor kept 89.7% and failed the One-gram floor. "3 gf quantization cost nothing" is a unit error: the test used 0.31 gf. |
| [CALIB](CALIB.md) · calibration | One per-unit constant matters: the force-sensor gain to about 1%. One station step raised retention from 33.1% (tare only) to 92.5% on 96 devices with hidden unit variation. One gram stayed at 53–60%. | [Review](CALIB-REVIEW.md): main result holds. The claim that the series spring biases the breakaway friction test is refuted; the test sequence causes it. The test also uses more travel than the finger has. |
| [LEARN](LEARN.md) · learning | Nothing learned replaces a force sensor. A two-parameter relaxation predictor, fitted per contact, closes most of the One-gram gap on the leader. | [Review](LEARN-REVIEW.md): the predictor reproduces on 48 transfer devices, One gram 17 → 23 of 25. Its claimed robustness advantage over the gated creep term shrinks to 1–3 devices and ties at 5 ms latency. |
| [CONTROL](CONTROL.md) · control | The One-gram gap on relaxing objects is a control-law gap. A gated second integrator (the "creep" term) closes it on development devices. | [Review](CONTROL-REVIEW.md): holds on 64 transfer devices, 0.940 → 0.976. "No losses at every friction level" is overstated: a 5 mN hinge loses 3 cases. Nearly all the gain comes from one simulated material. Two explanations are refuted. |
| [ADVERSARY](ADVERSARY.md) · attacks | The leader with the relaxation predictor survives most attacks: 98.3% on 96 transfer devices with a 4 N dither (98.6% with 3 N), and 99.8% with the priced spring and flexure pivot. A stale zero of 0.3 gf or gear wear ×2 still breaks it. | [Review](ADVERSARY-REVIEW.md): both headlines hold on 64 fresh devices, 99.0% and 99.5%. "Passes every protocol floor" is overstated: four families are missing and there were 96 devices, not 128. |
| [SIMAUDIT](SIMAUDIT.md) · realism | The bench is numerically sound and an independently written model agrees on the verdicts. Geared One-gram results rest on gear presliding, which nobody has measured. | [Review](SIMAUDIT-REVIEW.md): numerics reproduce. Damping as the cause of the model disagreement is refuted. The independent model's One-gram counts ignored the 8 mm travel limit (GM2804 24/32, not 29/32). |
| [ECON](ECON.md) · price | The leader costs $139.69–$159.14 per accepted hinge at a batch of eight, against $923.23 for the reference on the same boundary. $25 and $50 (with paid labor) are impossible. $150 is met only with a cheap calibration station. | [Review](ECON-REVIEW.md): prices reproduce to the cent. "Passes every floor" is overstated: the price and the pass came from different builds, and families 6–9 were not passed. Over the allowance uncertainty, the chance of staying at or under $150 is 0.36 with the dead-weight station. |
| [MANIP](MANIP.md) · families 6–9 | A new two-finger model runs Lift, Slip, Obstruction and Put down. A fixed 5 N squeeze passes Lift and Slip without sensing. Obstruction needs a quiet, fast force reading. Put down needs a placement signal. | [Review](MANIP-REVIEW.md): model and numbers hold. "Put down needs a placement signal" is overstated: blind over-travel passes 78/96 through a protocol loophole. Slip recovery is never credited, so "sensing gains nothing" is built in. |
| [EMBEDDED](EMBEDDED.md) · firmware | Computing does not limit price: under $0.40 per finger on an FPU microcontroller. Only the encoder loop is time-critical. Protection catches gross faults, not precision faults. | [Review](EMBEDDED-REVIEW.md): mostly supported. Five points are overstated, including a fix that is switched off in the recommended configuration and a compute price that ignores peripheral limits. |
| [WILD](WILD.md) · unconventional | No unconventional idea closes One gram. A coil "trim" beside the gearmotor (about $13.6) tolerates tripled gear friction. Wrist-only sensing, vision skins at 60 frames/s, SMA and vibration motors are killed by one number each. | [Review](WILD-REVIEW.md): trim robustness at friction ×3 reproduces. Its tie with dither plus creep on the leader is refuted: −4.3 points on 48 transfer devices. The "spare driver, $0" price is wrong. |

## Records shared by all investigators

- [BULLETIN](BULLETIN.md): timestamped discoveries in the order they were posted. Later posts and reviews supersede earlier ones.
- [SPREAD](SPREAD.md): an attack after the freeze. It adds hidden per-unit variation to the frozen primary candidate. Read its status line before using any number. On 96 transfer devices (simulation, unreviewed) the station gain point and breakaway test keep 94.0%, but One gram falls to 74%, under the 75% floor.
- Final results (untracked): `revc/out/affordable/team/final/d1eea37268e6d24d068f19f23954c09b400c797d/report.json` and `manip.json`, written 18:44 EST. The primary kept 95.6% [94.1, 97.0] of the reference's successes in families 1–5 and 10 on 256 devices (simulation).
- [Final nomination](../../../../../revc/force/affordable/team/final/NOMINATION.md): the six frozen candidates and the primary, written before the final population existed.

## What this index does not cover

The lines above compress each report to its conclusion. They omit conditions, intervals and failed experiments that the reports keep. No line establishes physical performance, a purchase or a board.
