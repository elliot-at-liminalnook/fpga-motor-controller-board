# A $140–160 finger matched the $805 reference in simulation, if its force sensor sits at the contact and each unit is calibrated

**Status: 2026-12-16, 19:00 EST. Simulation and calculation only; nothing here is a physical measurement.**
A 12-investigator parallel study (16:25–19:15 EST) with independent reviewers produced the results
below. A final comparison then ran once on 128 never-seen device pairs. The previous agent can resume
from this document. The shared interface is [team/README.md](../../../../revc/force/affordable/team/README.md).
Every investigator report and its independent review is indexed in [team/](team/README.md). The
chronological record of discoveries is [team/BULLETIN.md](team/BULLETIN.md).

All hardware release gates stay open. No PCB, purchase, programming, fabrication or powered test took place.

## 1. Executive summary

1. **A cheap finger met every protocol floor in the frozen final comparison (simulation).** The
   nominated design `P_priced` kept **95.6% [94.1, 97.0]** of the $805.02 reference's successes on the
   six single-finger bench families. The run used 256 never-seen devices (128 pairs, seed derived from
   freeze commit `d1eea37`) and had 0 exceptions and 0 trips. Every family stayed at or above 75%. The
   hardest family, the ±1 gram-force adjustment at 4.5 N ("One gram"), kept 83.1% of the reference's
   130 successes. In absolute terms the cheap design completed One gram on 161 devices against the
   reference's 130. The [protocol](PROTOCOL.md) labels this a model match, not evidence that either
   device is reliable enough to use. The run gave every unit exact calibration constants; item 5 shows the
   deployable recipe brings One gram to the edge of its floor.
2. **The design costs $140–$159 per accepted hinge** in a batch of eight on the protocol's full
   boundary (econ calculation; labor, station and printed parts are allowances). The reference costs
   $923.23 on the same boundary. The design uses an N20 10:1 gearmotor ($27.45, Pololu 3071), a printed
   10:1 capstan, a 12-bit magnetic encoder on the motor shaft and a Phidgets 3132 bar load cell at the
   fingertip on a shared converter. It also has a 2 kN/m catalogue linear spring and a steel
   crossed-strip flexure output pivot. Its software adds dither sized to the gear's friction band, a
   free-air tare before each approach, and learn's per-contact relaxation predictor. The $150 primary
   target is met only with a cheap calibration station: $139.69 dead-weight or $149.17 gain-only,
   against $159.14 with the basic station.
3. **The force sensor at the contact, not the motor, decides capability.** Once a force sensor
   sits after the transmission, motor friction, backlash below about 0.3 mm and unit spread barely
   matter. Six different dithered drives passed and failed One gram on exactly the same tune devices. No estimate from
   current and encoder works. Gear stiction sets a 0.08–0.12 N floor, temperature alone shifts current
   by about 7% of load, and contact location changes a joint-torque reading by 2.9% per mm. No neural
   network beat that floor.
4. **The one-gram gap was a control-law gap, and the predictor that closed it is a two-parameter
   fit, not a large neural network.** An ideal motor failed the same one-gram cases. The losses
   clustered on slowly relaxing objects. Learn's relaxation predictor fits an exponential to the
   controller's own commanded velocity for 150 ms, then feeds it forward. It lifted One gram from 58%
   to 92% on tune devices. Control's gated type-2 "creep" integrator nearly matched it. Large learned
   models added little. A population neural network without per-device calibration had 4.6 times the
   force error of a three-coefficient per-device calibration.
5. **Calibration needs one station point per unit.** Each unit needs its sensor gain to about 1%
   (one ~1 s step against a reference weight), a free-air tare before every approach and a power-up
   breakaway test for geared drives. Without the gain point, retention fell to about 30% under
   realistic sensor spread. Storing the constants in the actuator matters: a swapped calibration file
   performed as badly as no calibration. The frozen comparison gave every candidate ideal per-unit
   constants (gain error +0.5%). **With realistic unit spread and only the priced recipe, the result
   is borderline.** On 96 transfer devices the [spread attack](team/SPREAD.md) gave 94.0% [91.2, 96.5],
   against 96.7% for the same devices with ideal constants. One gram kept 37 of 50 reference successes
   (74%), one case under the 75% floor. Perfect identification of the same spread units scored 94.8%,
   so the recipe loses only 0.8 points; the spread itself costs about 2 points. The spreads are calib's
   assumed allowances, not measured N20, capstan or cell variation.
6. **Real mechanics, both hazards and opportunities, were missing from the reference model.** The
   frozen bench gives both fingers a frictionless output hinge. Realistic ball-bearing friction
   (about 4 mN at the pad, a calculation from published bearing data) cut the reference's own One-gram
   successes from 130 to 84 of 256. It cost the cheap design less, 174 successes against 161. A plain
   linear series spring beat the reference's progressive cable.
7. **Price tiers.** The **$25 and $50** tiers are impossible with a force sensor at batch eight. The
   zero-labor floor is $54.82; a production what-if reaches $40.64 only at zero labor. **$75 and
   $100** are reachable only as production what-ifs ($91.80 for the leader, $74–$115 for a weaker
   FIT0483 route). **$150** is met in simulation with a cheap station. **$250 and $500** fit with
   margin. Labor is the largest lever: each 10 minutes per hinge costs $8.44.
8. **Lift, slip, obstruction and release (families 6–9) need little extra sensing.** In a new
   reduced-order two-finger model, the lead design kept 95.8% [93.7, 97.7] over 128 fresh objects with
   a single normal-force sensor per finger. The fingers tilt about 22° so the carried load reaches that
   sensor, and a 30 ms step detector recognises placement. No shear sensor was needed. Obstruction
   alone needs reference-class noise: about 2 mN rms or less, with an output period of 2 ms or less.
   This model's slip family never credits a detected-and-recovered slip, so it tests squeeze margin,
   not slip sensing.
9. **The biggest remaining unknowns are physical and cheap to measure.** The open properties are the
   gear's presliding compliance and friction band, the load cell's hysteresis, creep and per-unit gain,
   and the flexure pivot's stiffness. The dither and the one-gram result depend on them. A $265
   dead-weight fixture and a dial indicator would answer most of them ([section 11](#11-next-experiments-ranked-by-expected-information)).

## Final comparison on never-seen devices (frozen commit d1eea37)

Each figure is mean retention over the six single-finger bench families with a 95% interval from
resampling whole device pairs. One gram lists the candidate's absolute successes against the
reference's. "Meets" means a mean of at least 90%, a lower bound of at least 90% and every family at or
above 75% with at least 24 reference successes. Run time was 723 s. Evidence:
[report.json](../../../../revc/force/affordable/team/final/evidence/report.json),
[nomination written before the run](../../../../revc/force/affordable/team/final/NOMINATION.md).

| Design | Frozen generator ("bench", headline) | Rigid gear stick | 4 mN hinge on both | Gear wear ×1.35, constants stale |
|---|---|---|---|---|
| **P_priced** (primary) | **95.6% [94.1, 97.0] meets**; One gram 83% (161 vs 130); Squeeze 94% | 99.3% meets | 97.0% meets (One gram 174 vs 84) | 95.7% meets |
| P_leader_relax (reference cable and hinge) | 95.0% [93.6, 96.5] meets; One gram 78% | 98.8% meets | 96.3% meets | 95.6% meets |
| C_creep (gated creep instead of relax) | 94.6% [93.2, 96.1] meets; One gram 75% | 98.4% meets | 95.7% meets | 95.0% meets |
| C_fit0483 ($11.90 gearmotor, 12-bit motor encoder, 10 N dither) | 93.4% [91.5, 95.1] meets; Squeeze 84% | 95.7% meets | 92.9% meets | 91.6% **fails** (One gram 72%) |
| C_gm28 (GM2804 gimbal, 0.3 N dither) | 93.5% [91.8, 95.0] **fails** (One gram 65%) | 98.1% meets | 96.8% meets | 93.3% fails |
| C_bench_cheap (session start: GM2804 + reference sensor and mechanics) | 91.4% [89.9, 92.7] **fails** (One gram 52%) | 91.5% fails | 90.0% fails | 90.5% fails |

- **Hazards.** P_priced overshot the 0.15 N Fragile peak limit on 3 of 256 devices where the reference
  did not. It lost 5 Fragile and 3 Track cases. No trips or exceptions occurred.
- **What this does not cover.** The design's own compliant face was not modelled; every candidate kept
  the reference face. Sensor and friction constants were exact per unit, with only a fixed +0.5% gain
  error. Families 6–9 ran in a different model than families 1–5 and 10. The 22° tilt was never checked
  in families 1–5. The rigid and wear conditions change the candidate's gear only. Gear presliding,
  which sets the best dither, is unmeasured. Families 6–9 used manip's development object generator
  with the commit seed, not a separate final namespace.

<!-- Sections 2–12 follow. -->
