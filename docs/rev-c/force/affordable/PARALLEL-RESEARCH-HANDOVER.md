# A $140–160 finger matched the $805 reference in simulation, if its force sensor sits at the contact and each unit is calibrated

**Status: 2026-12-16, 20:12 EST. Simulation and calculation only; nothing here is a physical measurement.**
A 12-investigator parallel study (16:25–19:15 EST) with independent reviewers produced the results
below. A final comparison then ran once on 128 never-seen device pairs (v1, 18:31). Six round-two
investigators and one reviewer then closed the gaps it left (18:47–20:05, §2.6). A second frozen
comparison ran once on 128 new pairs with the design's own face, unit spread and deployable
calibration (v2, 19:42, §2.5). The previous agent can resume
from this document. The shared interface is [team/README.md](../../../../revc/force/affordable/team/README.md).
Every investigator report and its independent review is indexed in [team/](team/README.md). The
chronological record of discoveries is [team/BULLETIN.md](team/BULLETIN.md).

All hardware release gates stay open. No PCB, purchase, programming, fabrication or powered test took place.

## 1. Executive summary

**Bottom line at 20:12 (simulation only).** A finger that costs about one sixth of the
reference ($139.69–$159.14 per hinge at batch eight, plus up to about $4 of face casting) kept 90% or
more of the $805.02 reference's capability in two frozen comparisons. The second comparison
included its own cast face, assumed unit-to-unit spread, and only calibration a real unit could
measure. It scored **96.2% [95.0, 97.3]** on 256 new devices, with every family above 75% (§2.5). It
needs no exotic hardware, but it does need five things that cost almost nothing:

- a force sensor at the contact, normal to the pad;
- a two-stage soft face;
- a tare before each approach, in the pose and at the temperature of use;
- one station gain point and a self-test per unit;
- a guarded microcontroller form of the relaxation predictor.

Cheaper routes fail: the $114.54 FIT0483 design failed One gram once unit spread was added. The
biggest open question is physical: whether the load cell's listed hysteresis is a total width or a
half-width. If it is a half-width, the design still meets (92.9% [91.3, 94.3] on the same 256
devices), but Squeeze clears its 75% floor by two devices. Under gear wear as well, the result is
INCONCLUSIVE (90.6% [88.9, 92.2]) (§2.6 X1). Nothing has been
measured.

1. **A cheap finger met every protocol floor in the frozen final comparison (simulation).** The
   nominated design `P_priced` kept **95.6% [94.1, 97.0]** of the $805.02 reference's successes on the
   six single-finger bench families. The run used 256 never-seen devices (128 pairs, seed derived from
   freeze commit `d1eea37`) and had 0 exceptions and 0 trips. Every family stayed at or above 75%. The
   hardest family, the ±1 gram-force adjustment at 4.5 N ("One gram"), kept 83.1% of the reference's
   130 successes. In absolute terms the cheap design completed One gram on 161 devices against the
   reference's 130. The [protocol](PROTOCOL.md) labels this a model match, not evidence that either
   device is reliable enough to use. The run gave every unit exact calibration constants; item 5 shows the
   deployable recipe brings One gram near its floor.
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
   constants (gain error +0.5%). **With realistic unit spread and only the priced recipe, One gram sat near its
   floor on transfer devices. The v2 final run (§2.5) added the self-test below and settled the question:
   on 256 new devices One gram kept 85%.** The frozen recipe is one station gain point, a power-up breakaway test and the fixed
   3 N dither. Over 192 transfer devices with calib's assumed spread it keeps 94.2% [92.3, 96.0],
   but One gram keeps 77.8% [69.2, 85.9] of the reference's successes. The chance that One gram is
   truly under 75% is about 0.24 ([SPREAD.md](team/SPREAD.md), [CALIB2.md](team/CALIB2.md)). Scaling
   dither to each unit's band does not help (74% on the first 96). A 1.4 s station self-test lifts
   One gram to 81.8% [73.6, 89.0], with about a 0.05 chance of being under the floor. The self-test
   runs the unit's own law at 4.5 N against the station stop and drops the load-friction
   feed-forward if ripple exceeds 5 gf. It costs about $0.02 per hinge. Most remaining losses are a
   marginal 2.3–3.6 gf ripple that true constants do not fix either. The spreads are calib's assumed
   allowances, not measured N20, capstan or cell variation.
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
   not slip sensing. **Round two corrected this.** The 95.8% variant lacked P_priced's spring and
   dither. With them, Lift fails under manip's default law. With a gear force law (GEAR_LAW) the
   design keeps 99.7% on the v2 final objects. The slip detector that passes has a p95 latency of
   100–186 ms, not 4 ms. The tilt needs a cell normal to the pad (§2.6).
9. **The biggest remaining unknowns are physical and cheap to measure.** The open properties are the
   gear's presliding compliance and friction band, the load cell's hysteresis, creep and per-unit gain,
   and the flexure pivot's stiffness. The dither and the one-gram result depend on them. A $265
   dead-weight fixture and a dial indicator would answer most of them ([section 11](#11-recommended-next-experiments)).
10. **Round two turned four hidden assumptions into requirements, at almost no cost in parts**
    ([§2.6](#26-round-two-what-the-first-final-comparison-did-not-cover-sim-calc-reviewed); one
    reviewer reproduced 13 of 26 headline claims, found 5 overstated and refuted 1).
    - **Face.** A single soft pad or a rigid tip loses 13–25 points. A two-stage cast silicone drum matches the reference face (96.9% against 96.7%).
    - **Tare.** The cell's zero tolerates only −0.19 to +0.4 gf. A tare at another pose (2 g at 22°) or across +20 K drops retention to 54%. So does a slower 1 kSPS force path, which gave 91.9%, inconclusive.
    - **Microcontroller.** The relaxation predictor must be rewritten for the microcontroller. The rewrite costs about 2% of the mode-4 budget and reproduces the frozen result exactly. It still needs a slip-in-fit-window guard and a NaN guard, and one large wrong fit escapes the present guard.
    - **$100 tier.** Nothing at or under $100 passes.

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
- **Second final run (v2, commit `93d2ec0`, 256 new devices).** The own face, unit spread and
  deployable calibration were added. V2_priced: **96.2% [95.0, 97.3] meets**, One gram 85% (143 vs 137).
  The $114.54 FIT0483 route with the same additions **fails** (One gram 69%). Full table in
  [§2.5](#25-second-final-run-the-deployable-design-on-256-new-devices-sim-freeze-93d2ec0).

## Labels and terms used below

**Labels.** Every number is one of: *sim* (simulation on the frozen single-finger C++ bench,
a copy of it, or manip's new two-finger model), *calc* (hand or script calculation), *pub*
(published figure, cited) or *price* (source price read on 2026-12-16). **Nobody has
physically measured any of these designs.** Allowances in the economics are engineering
estimates, not quotes.

**Terms used throughout.**

- **Retention:** the protocol score. For each family, the fraction of the reference's
  successes that the candidate also completes; then the mean over families. "Kept a/b" means
  the candidate completed a of the reference's b successes.
- **Families:** 1 Touch, 2 Fragile, 3 One gram (a ±1 gf step at 4.5 N), 4 Hold, 5 Squeeze,
  10 Track are in the frozen C++ bench. 6 Lift, 7 Slip recovery, 8 Obstruction, 9 Put-down
  exist only in manip's new reduced two-finger model.
- **Floor:** the protocol's 75 % minimum per family. It applies only to a family with at least
  24 reference successes; below that the family is *unresolved*, not failed.
- **Populations:** `train`, `tune`, `development` (optimisation allowed), `transfer` (reserved
  for adversary and verifiers; used for selection by the end, so no longer clean), `choice`
  (integrator selection) and **final** (128 never-seen device pairs = 256 devices, seeded from
  the freeze commit).
- **Plant conditions in the final run:** `bench` (frozen generator; cheap gears inherit the
  reference gear's *presliding*, the micrometre elastic motion before gross sliding),
  `rigid` (no presliding, rigid gear stick), `hinge4mN` (4 mN of output-hinge friction on
  both reference and candidate), `wear135` (candidate gear friction ×1.35, controller
  constants not re-identified).
- **Dither:** a small fast oscillating motor current that keeps the gears from sticking.
- **Tare:** reading the force sensor in free air, with zero force asked, and subtracting it.
- **gf:** gram-force, 0.00980665 N.

---

## 2. Comparison of candidate architectures

**Takeaway: on 128 never-seen device pairs the primary candidate, P_priced (a $139.69–$159.14
N20 gearmotor + capstan + load-cell finger with priced spring and flexure), keeps 95.6 %
[94.1, 97.0] of the $805.02 reference's successes over the six bench families, and every
family stays above the 75 % floor (sim, `bench` condition).** It costs about one sixth of the
reference on the same boundary ($923.23). The weakest family is One gram (108 of 130 kept,
83 %). The result does not include per-unit sensor and friction spread: with that spread,
a one-point station and a breakaway test, the same design keeps 94.0 % but One gram falls to
74 %, just below the 75 % floor ([SPREAD.md](team/SPREAD.md), transfer, sim). **A second frozen run
(§2.5) answers that:** with that unit spread, its own cast face and a 1.4 s station self-test added,
V2_priced keeps **96.2 % [95.0, 97.3]** on 256 new devices, and One gram keeps 85 %. Families 6–9 were
first scored for the leader family in a separate, unverified model (95.8 % [93.7, 97.7]). That
variant lacked P_priced's spring and dither. With them and a gear force law, the score is 99.7 % (§2.3, §2.5).

### 2.1 Final run: 256 never-seen devices, four plant conditions (sim)

Source: [report.json](../../../../revc/out/affordable/team/final/d1eea37268e6d24d068f19f23954c09b400c797d/report.json)
(out of git) from `run_final.sh d1eea37…` started 18:31, finished 18:44 EST, 723 s, 6,656
device-runs, **0 simulator exceptions, 0 trips**, builds `sim` 98b282da… and `sim_creep`
2074b231… Candidates are defined in [NOMINATION.md](../../../../revc/force/affordable/team/final/NOMINATION.md)
and [candidates.py](../../../../revc/force/affordable/team/final/candidates.py).
The 95 % interval resamples whole device pairs. "MEETS" means the lower bound is ≥ 0.90 and
no supported family is below 75 %. Reference One-gram successes: 130 (bench, rigid, wear135),
84 (hinge4mN, because the reference loses One gram with a real hinge).

| Candidate | `bench` (headline) | `rigid` | `hinge4mN` | `wear135` |
|---|---|---|---|---|
| **P_priced** | **0.956 [0.941, 0.970] MEETS**; OG 108/130 | 0.993 [0.988, 0.997] MEETS; OG 130/130 | 0.970 [0.955, 0.982] MEETS; OG 79/84 | 0.957 [0.946, 0.968] MEETS; OG 114/130 |
| P_leader_relax | 0.950 [0.936, 0.965] MEETS; OG 101/130 | 0.988 [0.980, 0.995] MEETS | 0.963 [0.947, 0.977] MEETS | 0.956 [0.942, 0.968] MEETS; OG 104/130 |
| C_creep | 0.946 [0.932, 0.961] MEETS; OG 98/130 (75.4 %) | 0.984 [0.975, 0.992] MEETS | 0.957 [0.941, 0.972] MEETS | 0.950 [0.935, 0.965] MEETS; OG 100/130 (76.9 %) |
| C_fit0483 | 0.934 [0.915, 0.951] MEETS; Squeeze 166/197 | 0.957 [0.942, 0.970] MEETS | 0.929 [0.906, 0.950] MEETS; OG 64/84 | **0.916 [0.898, 0.933] FAILS**; OG 93/130 (71.5 %) |
| C_gm28 | **0.935 [0.918, 0.950] FAILS**; OG 84/130 (64.6 %) | 0.981 [0.971, 0.990] MEETS | 0.968 [0.953, 0.982] MEETS | **0.933 FAILS**; OG 82/130 |
| C_bench_cheap | **0.914 [0.899, 0.927] FAILS**; OG 67/130 (51.5 %) | 0.915 FAILS; OG 68/130 | 0.900 FAILS; OG 36/84 | 0.905 FAILS; OG 60/130 |

OG = One gram kept of the reference's successes.

P_priced, per family under `bench`: Touch 256/256, Fragile 251/256 (98.0 %), One gram
108/130 (83.1 %), Hold 256/256, Squeeze 185/197 (93.9 %), Track 253/256 (98.8 %).
Unconditioned, it completes One gram 161 times against the reference's 130.

What the final run adds, and what it does not:

- **The priced mechanics cost nothing measurable.** P_priced minus P_leader_relax is
  +0.6 points [−0.5, +1.7] under `bench` and +0.5 [−0.2, +1.3] under `rigid` (calc: paired
  bootstrap over consecutive device pairs from `rows.csv`, my scratch script, 2,000 resamples;
  it reproduces the report's means to 4 decimals).
- **The relaxation predictor beats gated creep by a small margin:** P_leader_relax minus
  C_creep is +0.4 points [0.0, +0.85] under `bench` (calc, same method).
- **Gear presliding is worth 3.7 points and 22 One-gram cases to P_priced** (`bench` 0.956 vs
  `rigid` 0.993). Presliding of a real N20 gearbox has never been measured, so the true score
  lies somewhere in this range or outside it (section 9, item 2).
- **P_priced produced 3 new Fragile peak hazards under `bench` and 2 under `hinge4mN`:** peaks
  over the 0.15 N Fragile limit where the reference stayed under. The reference had none.
  This is a safety-relevant regression the retention score hides.
- **Under wear ×1.35 the weak families move to Fragile and Track** for P_priced (Fragile
  241/256, Track 242/256), as adversary predicted (BULLETIN 18:21).
- **C_gm28's `bench` failure is probably a bench artefact.** The frozen generator gives the
  direct-drive GM2804 the reference *gear's* presliding (MOTORS-REVIEW claim 8). Without it
  (`rigid`) C_gm28 meets the bar at 0.981.
- **The reference's One gram depends on a frictionless hinge.** With 4 mN on both, reference
  One-gram successes fall from 130 to 84 and P_priced completes 174 (unconditioned).
- Not covered: unit-to-unit spread (2.4), families 6–9 per candidate (2.3), the cheap face,
  physical hardware.

### 2.2 Architecture comparison table

Installed cost is ECON's **full boundary** (per accepted hinge, batch of 8, $45/h labour,
yield 0.9, shared station over 80 hinges, robot infrastructure per 24 hinges, host share)
with the **basic station** unless marked; "dw" is calib's $265 dead-weight station. DIY cash
is ECON's hobbyist cash for a working pair (and for eight), with one rejected build and the
dead-weight station; personal time not charged. Sources: [ECON.md](team/ECON.md),
[ECON-REVIEW.md](team/ECON-REVIEW.md) (all prices reproduced to the cent; gain-station share in
econ's JSON is wrong at $9.59, the code and the table use $13.81).

| Design (sim name / econ name) | What it is | Installed $ per accepted hinge | DIY cash pair / eight | Six-family retention [95 % CI] (population, condition) | Families 6–9 (manip model) | Key failure modes |
|---|---|---|---|---|---|---|
| Reference | $805.02 hinge: reference gearbox, progressive cable, compliant face, bridge sensing package | **$805.02** original boundary (COST.md); **$923.23** full; $883.17 with the dead-weight station (review) | $1,732 / $5,335 | 100 % by definition | 1.0 by definition; completes F6 121, F7 95, F8 82, F9 122 of 128 (final draw) | One gram needs a frictionless hinge (130 → 84 successes at 4 mN); F8 latency 11–16 ms against a 15 ms limit (manip) |
| C_bench_cheap / `cheap_bench` (`common.cheap(case,'gm28')`) | GM2804 direct drive, mode 4 law, **reference** cable, face and perfect bridge | $420.14 ($334 original) | $1,069 / $2,366 | **final 0.914 [0.899, 0.927] FAILS** (One gram 51.5 %); adversary transfer 48: 91.5 % [87.9, 94.9] | Not run as such. GM2804 + 2 mN sensor + tilt: 0.993 (dev 96); GM2804 sensorless: 0.721 (F8 fails) | Relaxing "delayed" objects in One gram (a control-law gap, not hardware) |
| **P_priced** / `n20_capstan_cell` | Pololu 3071 N20 10:1 + 10:1 printed capstan + MT6701 motor-shaft encoder, 3 N dither, Phidgets-3132-like cell + free-air tare, **2 kN/m linear spring, 60 N/m steel flexure pivot**, mode 4 + relaxation predictor | **$159.14**; $149.17 gain-only weights; **$139.69 dw**; production what-if $91.80 | **$539 / $837** | **final 0.956 [0.941, 0.970] MEETS (bench)**; 0.993 rigid; adversary transfer 96 with 4.05 N dither and rigid stick: 99.83 % [99.48, 100]; fresh T96–T159: 99.5 % (review) | Leader family (`lead_tilt`, final 128): **0.958 [0.937, 0.977]**; does not model relax, spring or flexure | One gram set by unmeasured gear presliding; 3 Fragile peak hazards; unit spread drops One gram to 74 % (SPREAD); stale tare of 0.3 gf kills Squeeze; wear moves losses to Fragile/Track |
| P_leader_relax | Same drive, sensor and law as P_priced; **reference** cable, face and hinge | Not priced as simulated (bill is `n20_capstan_cell`, whose mechanics differ) | — | final 0.950 [0.936, 0.965] MEETS; adversary transfer 96 (3 N, rigid): 98.6 % [97.2, 99.7], One gram 94 %; fresh 64 with 4.05 N dither (ADVERSARY-REVIEW): 99.0 % | Same `lead_tilt` row | One gram 77.7 % under bench, close to the floor |
| C_creep | Same as P_leader_relax with control's **gated creep** (second integrator) instead of the predictor | As above | — | final 0.946 [0.932, 0.961] MEETS, One gram 75.4 % (at the floor); control-review transfer 64: 0.976 [0.955, 0.992] | Same `lead_tilt` row | Hinge friction: 3 One-gram losses at 5 mN on transfer (review); gains come almost entirely from one material ("delayed") |
| C_fit0483 / `micro_lean_enc` | DFRobot FIT0483 100:1 + retrofitted 12-bit motor-shaft encoder, 10 N dither, cell, reference mechanics, relax | $134.00; **$114.54 dw**; production $74.19 | $488 / $684 | final 0.934 [0.915, 0.951] MEETS (bench); **0.916 FAILS under wear ×1.35** (One gram 71.5 %); motors-review transfer 96 with creep: 0.969 rigid / 0.933 presliding | Not run (a geared drive needs a slow ki ≈ 5/s + 0.3 N deadband law in F6) | Friction band 1.3× load, so wear margin is thin (×1.4 fails a fixed dither); Squeeze 84 %; encoder retrofit fit unverified; kt disagrees with DFRobot page by 1.4–3× |
| C_gm28 (nearest econ row `bench_cell`) | GM2804 direct + AS5048A, 0.3 N dither, Phidgets-like cell + tare, relax, reference hinge kits | `bench_cell` $300.74 (keeps reference hinge and press kits) | $870 / $1,740 | final 0.935 FAILS bench (One gram 64.6 %), 0.981 MEETS rigid; adversary transfer 48 (`bench_cell`): 91.2 % [87.7, 94.6] | GM2804 rows above | Inherited gear presliding on a direct drive (artefact); cogging 0.19 N; no cheaper than P_priced |
| Hall-sensor variant / `n20_capstan_hall2` | P_priced drive with two MLX90393 Hall sensors on a 15 N/mm steel spring instead of the load cell | $158.27 (saves $0.87) | $548 / $847 | adversary transfer 48: 89.4 % [85.7, 92.9], One gram 68 %, Squeeze 71 % → **fails**; sensing tune 48 (gm28): 82.6 % [78.3, 86.8] | Not run | Spring hysteresis must be ≤ ±0.1 gf (review: ±0.1 and ±0.2 indistinguishable on transfer); magnet tempco 0.12 %/K; travel; MLX noise figure was for a gain that cannot read the field used |
| Servo-only / `servo_cur`, `servo_cell`, `xl330_cur` | STS3215 or XL330 smart servo as sold, current only or with a cell | $80.03 (`servo_cur`); $139.30 (`servo_cell`); $86.22 (`xl330_cur`) | $294 / $470 (`servo_cur`) | Current only: 0 % (sensorless). With a bridge: STS3215 0.52–0.64, XL330 0.55–0.59 (rigid / presliding; motors, 24 dev, not re-run by reviewer) | Not run | Output-side encoder (4096 counts, 54 µm at a 35 mm horn); STS3215 band/load 2.56; current measured at the input supply |
| Sensorless N20 / `n20_cur` | N20 drive with current + encoder, no force sensor | $95.70 | $441 / $570 | **0 %** on families 1–5, 10 (sensing, sim) | GM2804 sensorless 0.721: F8 0/96 (35–40 ms detection) | A stuck gear holds any force within its friction band: ±12.3 gf at 1 N on the gm28 (calc), 32–72 gf on geared motors (sim) |
| FIT0483 + trim (wild) | Stock FIT0483 + gearless magnet-and-coil "trim" closed on the force reading, reference bridge and cable | ≈ $140.7 (calc: `micro_lean` $125.12 + $14.91 trim labour/parts + $0.61–0.80 half a DRV8833, review) | not computed | transfer 48: 90.2 % [85.7, 94.2] vs dither 89.9 % (tie); friction ×3: 71.3 % vs 57.6 %; One gram ≈ 60 % → **fails floor** | Not run | Delay-sensitive (5 ms: 80.2 % at frozen gain); on the leader drive it **loses** to dither + creep by 4.3 points [−8.1, −1.0] (review) |
| Stock FIT0483 / `micro_lean` | FIT0483 with its stock output-referred 16 µm encoder, 8 N dither, priced spring and pivot | $125.12; $106 dw | $476 / $646 | econ dev 24, no creep: 92.8 % [87.0, 97.5]; with creep One gram falls 8 → 4; predictor does not rescue (tune 17/26) | Not run | Encoder too coarse once the One-gram ceiling rises |
| `hpcb_lean` | Pololu 150:1 + stock encoder, 10 N dither | $145.31 | $538 / $831 | econ dev 24: 90.6 % [84.3, 95.7] | — | Squeeze 16/20 |
| `n20_cell` (150:1 N20 class) | $6.99 N20 150:1 + cell | $139.36 | — | adversary transfer 48: 88.9 %, One gram 52 % → fails | — | Low efficiency |
| `gimbal_lean` | Bare GM2804 + 5:1 capstan + cell | $160.28 | $567 / $832 | Not simulated as priced | — | 5:1 capstan multiplies cogging stiffness ×25: One gram 10 → 1 of 10 development references (motors; MOTORS-REVIEW claim 10) |

### 2.3 Families 6–9 (sim, manip's new reduced model)

**Takeaway: the leader family of designs keeps 95.8 % [93.7, 97.7] of the reference on 128
fresh objects, with every family above 75 %, but only if the fingers tilt about 22° and a
30 ms step detector marks placement.** **Correction from round two (MANIP2, reproduced): `lead_tilt`
did not carry P_priced's 2 kN/m spring and 3 N dither. With them and manip's default law, Lift fails
(F6 0.60). With manip's GEAR_LAW it passes: 0.988 development, 0.990 transfer, and 99.7 % on the v2
final objects (§2.5, §2.6).** Source:
[manip.json](../../../../revc/out/affordable/team/final/d1eea37268e6d24d068f19f23954c09b400c797d/manip.json),
variant `lead_tilt`, final commit seed, `development` object namespace (manip's `objects()`
has no final namespace).

| Family | Reference successes /128 | `lead_tilt` kept | Retained |
|---|---:|---:|---:|
| 6 Lift | 121 | 120 | 99.2 % |
| 7 Slip recovery | 95 | 87 | 91.6 % |
| 8 Obstruction | 82 | 82 (completes 128) | 100 % |
| 9 Put-down | 122 | 113 | 92.6 % |

Limits (MANIP-REVIEW): the model does not represent relax, creep, the priced spring or
flexure, or dither; the controllers and detectors were tuned on 96 development cases; F7
never credits a detected-and-recovered slip, so "sensing gives no gain in F6/F7" is built
into the implementation; the F9 failure of an untilted finger is a controller choice
(blind over-travel passes 78/96 with no observable), not proof that tilt is needed; the
effect of 22° tilt on families 1–5 and 10 has not been checked.

### 2.4 Unit spread on the primary (sim, SPREAD, unreviewed; summary written 18:48, conclusion 18:55)

**Takeaway: with calib's assumed per-unit spread, P_priced needs the station gain point
(tare alone keeps 32 %), and even with the station and breakaway test One gram sits at
74–76 %, on either side of the 75 % floor.** 96 transfer devices, `bench` condition, results in
[summary_0_96.json](../../../../revc/out/affordable/team/spread/summary_0_96.json):

| Arm | Retention [95 % CI] | One gram kept /50 | Fragile /96 | Track /96 |
|---|---|---:|---:|---:|
| oracle (frozen, no spread) | 0.967 [0.946, 0.985] | 43 (86 %) | 96 | 94 |
| tare only | 0.323 [0.286, 0.364] | 1 (2 %) | 63 | 9 |
| + one station gain point | 0.918 [0.887, 0.948] | 37 (74 %) | 89 | 89 |
| + breakaway Coulomb ID, dither scaled to band | 0.940 [0.912, 0.965] | 37 (74 %) | 93 | 94 |
| + breakaway ID, dither fixed 3 N | 0.943 [0.917, 0.969] | 38 (76 %) | 93 | 94 |
| spread with the TRUE drive and sensor constants (no identification error) | 0.948 [0.924, 0.971] | 40 (80 %) | 93 | 94 |

Station gain error after one point: sd 0.16 %, max 0.62 % (sim). Breakaway estimate / true
Coulomb: median 1.08 (5–95 %: 0.94–1.27), one fallback to nameplate. Even with true constants One gram keeps only 80 %, so the loss comes from the spread itself, not from the identification procedure (SPREAD). Transfer was already used
for selection elsewhere; the spreads are allowances, not measurements.

**Superseded at 19:55:** on 256 never-seen devices, with the station self-test added and the
drum face, One gram kept 85.4% (V2_priced, [§2.5](#25-second-final-run-the-deployable-design-on-256-new-devices-sim-freeze-93d2ec0)).

### 2.5 Second final run: the deployable design on 256 new devices (sim, freeze `93d2ec0`)

**Takeaway: V2_priced still meets every floor at 96.2% [95.0, 97.3] once it has its own cast face,
unit-to-unit spread and only the calibration a real unit can measure. One gram keeps 85% (143
successes against the reference's 137).** V2_priced is v1's P_priced made deployable, with three
changes:

- **Face.** It has its own cast Dragon Skin 30 drum face ([§2.6](#26-round-two-what-the-first-final-comparison-did-not-cover-sim-calc-reviewed)) instead of the reference face.
- **Unit spread.** Each simulated unit draws its own motor, friction, spring, sensor and face constants from calib's assumed tolerances.
- **Calibration.** The controller gets only four constants, each the output of a procedure a real unit could run: a station gain point, a power-up breakaway test, calib2's 1.4 s station self-test and a free-air tare.

The cheaper FIT0483 route, with the same additions, **fails** One gram (69%).

The integrator froze the four candidates and wrote the nomination at commit `93d2ec0`. That happened
before the final population existed: its seed is 211201216, derived as sha256('final2-' + commit)
and different from v1's. The run used 128 pairs (256 devices) per design, from 19:42 to 19:55 EST.
It used the same pinned builds as v1 (`sim` 98b282da…, `sim_creep` 2074b231…) and all 9 freeze
tests passed first. There were **0 simulator exceptions** in any row. Evidence:
[report.json](../../../../revc/force/affordable/team/final2/evidence/report.json),
[manip.json](../../../../revc/force/affordable/team/final2/evidence/manip.json), per-case rows and logs
with [SHA256SUMS](../../../../revc/force/affordable/team/final2/evidence/SHA256SUMS); nomination
[NOMINATION.md](../../../../revc/force/affordable/team/final2/NOMINATION.md).

| Design (condition) | Retention [95% CI] | Verdict | One gram kept (cand./ref.) | Squeeze kept | Fragile kept | Track kept | Trips | New peak hazards |
|---|---|---|---|---|---|---|---:|---:|
| **V2_priced** (bench, headline) | **96.2% [95.0, 97.3]** | **MEETS** | 85.4% (143/137) | 95.3% | 98.0% | 98.4% | 0 | 1 (Fragile) |
| V2_priced (wear ×1.35, constants not re-identified) | 94.0% [92.7, 95.3] | MEETS | 80.3% (130/137) | 96.4% | 94.9% | 93.0% | **1** (One gram) | 0 |
| V2_priced_refface (same, reference face) | 95.3% [93.9, 96.6] | MEETS | 82.5% (155/137) | 95.3% | 96.5% | 98.0% | 0 | 1 |
| V1_P_priced (v1 design, unchanged anchor) | 95.5% [93.8, 97.1] | MEETS | 81.0% (155/137) | 95.3% | 98.0% | 99.2% | 0 | 2 |
| V2_fit0483 ($114.54 FIT0483 route, same additions) | 91.8% [90.1, 93.2] | **FAILS** | **69.3%** (120/137) | 91.1% | 92.6% | 97.7% | 0 | 1 |

Touch and Hold kept 99.6–100% in every row. Families 6–9 used manip's reduced two-finger model,
which is not the C++ bench and not the V2 candidates (it has no relaxation predictor, spread,
station or face). On 128 objects from the v2 seed, MANIP2's faithful P_priced finger with GEAR_LAW kept
**99.7% [99.2, 100]**: Lift 127/123, Slip 109/98 (1 loss), Obstruction 128/90, Put-down 127/124.

What the table shows:

- **The face cost nothing.** With unit spread and the same calibration, the drum face scored 96.2% and the reference face 95.3%. The intervals overlap, so the cast face is at least as good in this model.
- **Unit spread with the deployable recipe cost about nothing at 256 devices.** V1_P_priced had exact constants and no spread, and scored 95.5%. Round one's worry was that One gram might fall below its floor. With the self-test it kept 85% (V2_priced) and 82.5% (V2_priced_refface), well above 75%.
- **The FIT0483 route fails, so $114.54 is not a passing price on this evidence.** It passed in TIER100 without unit spread (97.9%), but spread plus the recipe drops One gram to 69%. The cheapest design that passed both finals is the N20 capstan route, at $139.69 to $159.14 plus the face.
- **Hazards.** The wear condition tripped protection once, in One gram, where the reference did not. That is a protection event during the test, not a pass. V2_priced at bench had 1 new Fragile peak over 0.15 N; v1 P_priced had 3 in the v1 final and 2 here.

**What this run does not cover.**

- It uses the frozen sensor model (hysteresis half-width 0.195 gf). If the listed 390 mg is a half-width, the Squeeze margin may be close to the floor (X1, §2.6).
- The spreads are calib's assumed allowances, not measured.
- The tare is taken as used, so pose and temperature changes after the tare (ATTACK2) are not in this run.
- Silicone creep, families 6–9 with the V2 finger, and the hinge-friction condition were not run.
- The 1.4 s self-test and breakaway test are simulated procedures; nobody has built the station.

### 2.6 Round two: what the first final comparison did not cover (sim, calc; reviewed)

**Takeaway: round two found four conditions a built P_priced must meet that the v1 final run never
tested, and one datasheet ambiguity that could put its Squeeze pass on the floor.** These are the
conditions:

- a two-stage compliant face;
- a tare taken in the pose and at the temperature of use;
- a different force law for lifting;
- a microcontroller form of the relaxation predictor, with a guard.

None of them needs an extra part. Six investigators ran from 18:47 to 19:40 EST. One independent
reviewer then re-ran slices of each study and recomputed every headline figure from the stored
per-case rows ([ROUND2-REVIEW.md](team/ROUND2-REVIEW.md)). Of 26 headline claims, the review
reproduced 13, found 7 plausible but did not re-run them, found 5 overstated and refuted 1. All 79
round-two unit tests pass. The table gives each claim with the reviewer's verdict.

| Topic | Result | Reviewer's verdict |
|---|---|---|
| **Face** ([FACE.md](team/FACE.md)) | A cast Dragon Skin 30 drum has two stages: a 0.5 mm membrane at 2% pre-stretch over a 0.25 mm printed gap (104 N/m, calc), then a 1.5 mm cushion (7.2 kN/m, calc). On frozen P_priced it kept **96.9% [94.5, 98.8]** against 96.7% with the reference face. It was run on transfer devices 160–223 and had 0 new hazards. Under wear ×1.35 it kept 95.9% and with 4 mN of hinge friction 97.9%. Single-layer faces kept 75–87% (rigid printed tip 75.6% with 23 new Touch and Fragile peak hazards; silicone dome 87.3%, with Squeeze at 35%). The silicone costs about $0.02, and casting is allowed about 5 minutes of labour. | Main result **reproduced**. "Only if two stages" is **overstated**: only a finite set of faces was tried, and the cushion was the best of three drum variants on the same transfer devices. The tolerance claim is also **overstated**, because One gram has only 14 reference successes on development 0–31. |
| **Face requirement** (calc and sim sweep) | The stiffness at first contact must stay at or below about 450 N/m over at least 0.15–0.25 mm. A firm stage of at least 5 kN/m must follow within about 0.5 mm. On a hard object the Touch peak was 17.1 gf with a rigid tip and 1.0 gf with the reference face. | Hand model gives 843 N/m against about 450 N/m simulated. The test only requires agreement within a factor of 2, so this is weak agreement. |
| **Tare** ([ATTACK2.md](team/ATTACK2.md)) | After the tare, the cell's zero tolerates only about −0.19 to +0.4 gf. Each of the following used that up. A 2 g sensing-side mass tared at one pose and used at 22° kept **54.4%**. A tare taken before a cell temperature change failed at −5 K (92.2%) and at +20 K (54.0%). Embedded's lean 1 kSPS converter with 2 ms latency kept 91.9% [88.6, 94.9], INCONCLUSIVE, with 5 new peak hazards. All the mild impairments together kept 79.1%, which FAILS. Three fixes need no parts: tare before every approach in the pose and at the temperature of use; subtract gravity when the pose changes in contact; and keep the frozen force path (at least 4 kSPS, at most 1 ms). A thermistor using the listed 39 mg/K coefficient does not fix temperature: it kept 80.0% when the unit's coefficient was half the listed value. | Pose result and lean converter **reproduced**. Temperature cases **plausible, not re-run**; the hand calculation (0.78 gf at +20 K) checks. The −0.19 gf edge is decided by one Squeeze case. |
| **Families 6–9 with the true P_priced values** ([MANIP2.md](team/MANIP2.md)) | The first-round score for families 6–9 (95.8%) used manip's lead_tilt, which did not have P_priced's spring and dither. With them, and manip's default force law, Lift failed: F6 kept 0.60 and the mean was 0.872. The 2 kN/m spring pushed the squeeze over 6 N. With manip's GEAR_LAW it kept **0.988** [0.976, 0.998] (development) and **0.990** [0.980, 0.998] (transfer). Slip recovery needs a new position-step reflex. The reference's force-ramp reflex recovers 0 slips on the N20 gear. | F6 and GEAR_LAW **reproduced**. "Detects slip in 4 ms with no false alarms" is **overstated**: that holds for the variant that fails Lift. The passing variant has a p95 latency of 100–186 ms and gave 1 false alarm. Recovery is **plausible, not re-run**: the success metric was changed after the first results, and the family is unresolved by protocol. |
| **Tilt** (MANIP2) | The 22° tilt that carries the load onto the normal sensor needs a cell that measures normal to the pad, with under about 1% cross-talk. A cell aligned with the finger motion loses families 1–5. | The need for a pad-normal cell **survives**. "Retention about 0.3" is **overstated**: the model applies one constant, uncalibrated gain error that the station would remove. The part that depends on the surface (0.97–1.29, calc) remains. |
| **Relaxation predictor, independent model** ([INDEP2.md](team/INDEP2.md)) | In a separately written model, the predictor's One-gram gain survived: +13 −0 per drive on held-out relaxing objects, with no losses on elastic objects or in Hold. Its one weakness is a 0.1 mm support slip during the 150 ms fit window. That dropped One gram to 6/18, against 12/18 for the bare controller. A residual guard (residual / Σv² > 0.10 falls back to mode 4) restored the bare result. INDEP2 proposed this guard; it is not adopted. | **Reproduced**. The model is independent in its solver and friction law, not in its parameters or law structure, so it rules out solver artefacts only. The guard is **plausible, not re-run**. |
| **Relaxation predictor on a microcontroller** ([EMBED2.md](team/EMBED2.md)) | As coded, the predictor costs about 15 Mcyc/s on a Cortex-M4F, more than mode 4's whole budget (calc, with assumed libm costs). A float32 rewrite that uses a decay table at 1 kHz costs about 0.17 Mcyc/s (about 2% of mode 4) and 180 B. It reproduced frozen P_priced exactly: 0 differences in 288 transfer and 240 development rows. An unguarded NaN crashes the predictor. Switching the dither off during holds keeps One gram only if the dither fades out over at least 0.5 s. | Exact reproduction **reproduced**. "The guard and the 2 mm/s clamp limit every wrong fit to plain mode 4" is **overstated**: EMBED2's own fault (τ = 5 s with A × 5) escapes, and One gram falls from 20 to 15. The fade was designed after a first transfer run on the same devices. |
| **$100 tier** ([TIER100.md](team/TIER100.md)) | Nothing at or under $100 passes at batch eight. The nearest design is F1 at **$114.54** with the dead-weight station. It pairs a FIT0483 100:1 gearmotor with a 12-bit encoder on the motor shaft, and uses P_priced's spring, flexure and cell. F1 kept 97.9% on the bench, 93.6% under wear ×1.35 and 96.6% with 4 mN of hinge friction (transfer 160–223). Every cheaper hardware change failed: a printed pin pivot kept 32.6%, and a 2204 gimbal drive cost $125.68 and failed One gram. | F1 **reproduced** (8-device slice, prices to $0.01). The commodity-cell failure is **refuted** (finding X1). Even if that cell worked, it would save only $2.31, and $112.23 still misses $100. |

**X1: the load cell's hysteresis figure can be read two ways, and P_priced's Squeeze margin depends
on which reading is right** (review, sim). The frozen model reads the Phidgets 3132's "hysteresis
390 mg" as a total width, so its half-width is 0.195 gf. TIER100 read the TAL220F's "± 0.05%FS" as a
half-width. 390 mg is exactly 0.05% of the 3132's 780 g capacity, so the two cells carry the same
class figure. What differs is how each investigator read it. Suppose the 3132 figure is also a
half-width (0.39 gf). Then P_priced's Squeeze keeps 36/50 on development (72%, below the floor) and
37/49 on transfer (76%). Over all six transfer families it still keeps **93.3% [90.7, 95.7]**, which
meets, by one Squeeze case. The datasheets cannot settle the question. One measured up-and-down
loop on one cell would ([§11](#11-recommended-next-experiments), item 2).

**X1 on the v2 final devices (integrator, 20:08, sim).** The integrator re-scored the frozen V2_priced
with only the cell's hysteresis changed to the half-width reading (390 mg × g = 3.825 mN). It used
the same 256 v2 final devices, paired against the stored rows. Before the run, the harness
reproduced 36 stored V2_priced rows exactly. The run took 118 s and had 0 exceptions and 0 trips.

| V2_priced, bench, 256 devices | Retention [95% CI] | Verdict | Squeeze kept | One gram kept |
|---|---|---|---|---|
| hysteresis half-width 1.95 mN (frozen) | 96.2% [95.0, 97.3] | MEETS | 95.3% (9 losses) | 85.4% |
| half-width 3.825 mN (pessimistic) | **92.9% [91.3, 94.3]** | **MEETS** | **76.0%** (146 of the reference's 192 successes kept, 46 losses) | 84.7% |
| frozen, gear wear ×1.35 (the v2 final row) | 94.0% [92.7, 95.3] | MEETS | 96.4% | 80.3% (1 trip) |
| pessimistic, gear wear ×1.35 (20:17) | **90.6% [88.9, 92.2]** | **INCONCLUSIVE** | 77.6% (43 losses) | 79.6% (1 trip); Track 94.1%, Fragile 92.6% |

At bench every other family is unchanged within one case. Under the pessimistic reading, the
design still meets, but Squeeze clears its floor by only two devices (it needs 144). Add gear wear
as well, and the lower bound drops below 90%, so the verdict is INCONCLUSIVE, not a pass. No family
fails its floor. So the hysteresis loop
measurement decides whether the ≤ $150 verdict has margin or rests on a coin flip. This
post-hoc sensitivity used a spent population. It does not replace the v2 verdict and no choice
follows from it. Script and test:
[x1.py](../../../../revc/force/affordable/team/x1/x1.py),
[test_x1.py](../../../../revc/force/affordable/team/x1/test_x1.py); evidence
[report_256.json](../../../../revc/force/affordable/team/x1/evidence/report_256.json).

**X3: the transfer devices 160–255 are now spent.** Four studies evaluated on them. FACE and EMBED2
made choices after seeing results there. Any later selection needs new devices.

**What round two does not cover.**

- Silicone creep is not modelled. The face law has no relaxation memory. By calculation, 5% creep at 4.5 N would be about 2.2 gf of slow drift, which is an open risk.
- The face's loss factor is an assumption.
- Families 6–9 were not run with the new face.
- No study combined the tilt with families 1–5 in the C++ bench.
- The reviewer re-ran slices of 6 to 24 devices per study, not full populations.

---

## 3. What calibration, modelling or learning can compensate

**Takeaway: with a force sensor after the transmission, almost every imperfection that
remains is fixed by a declared procedure or a physics-structured model, not by learning.** The
large levers are the free-air tare (zero), one station gain point (gain), and a relaxation
model in the force law (One gram). Learning added at most a few points and once made the
finger worse.

| Imperfection | Method | Evidence (sim unless marked) | What it does not cover |
|---|---|---|---|
| Sensor zero offset and drift | **Free-air tare** in the pose of use before each approach (60 ms; discard the first 20 ms of conversions) | Tare removes a 10 gf offset ([ADVERSARY.md](team/ADVERSARY.md)); learn's first-2–10 ms re-tare removed a 15 K offset completely (touch 4 → 16/24); idle tare error 0.17 mN rms ([CALIB.md](team/CALIB.md)) | A stale tare 0.3 gf off loses Squeeze (7/13); 0.6 gf loses Touch (0–1/16). At 39 mg/°C (Phidgets page, unverified) 0.3 gf is 7.7 K between tare and use |
| Sensor gain | **One station step-and-hold** against a reference weight (1 s) | gm28 bench: tare only 33.1 % → 92.5 %, equal to the oracle ([CALIB.md](team/CALIB.md), 96 dev); P_priced with spread: 32.3 % → 91.8 % (SPREAD); gain error after one point 0.19 % rms (calib), 0.16 % sd (SPREAD). Hand: Hold passes when \|gain error\| < 2 % | Needed unless the cell ships trimmed to ≈1 % (1 sd); whether the Phidgets 3132 does is unresolved (0.1 % on its page vs 15 % on its siblings) |
| Geared Coulomb friction, including wear | **Power-up free-air breakaway test** (own encoder and current; ramp 1.2 s, cut at 3,000 motor counts, population correction where needed) | hpcb model: 82.1 → 85.8 % new, 66.2 → 78.5 % worn ×2 (calib); P_priced with spread: +2.2 points, Track 89 → 94 (SPREAD); estimate median 1.08 of true | calib's first explanation of the 0.54 bias (series spring) is **refuted**: the reverse leg started while the finger still coasted (CALIB-REVIEW). Geared accuracy is median 1.2 (0.88–2.62) in the runs that produced the retention numbers, with one NaN written into a controller. Load-proportional friction is never identified |
| Dither amplitude vs friction band | **Size dither to ≈1.0–1.35× the measured band** and re-size as gears wear | N20 capstan passes at 0.98× band and 1.006× band, fails at 0.93× (MOTORS-REVIEW); wear tolerance ≈ dither/band = 1.31 (hand), bracketed by ×1.3 pass / ×1.4 fail; relax + 4.05 N dither tolerates wear ×1.5 (97.5 %) but not ×2 (82.2 %) | The best dither depends on unmeasured presliding: 4 N costs One gram under inherited presliding (19/29, 66 %) while 3 N keeps 23/29 (control 17:53). SPREAD found scaled and fixed dither equal (0.940 vs 0.943) |
| Object relaxation during One gram | **Relaxation predictor** (`law.relax = 1`, learn): a 2-parameter exponential fitted once per contact to the controller's own commanded velocity, then fed forward | Tune 48: One gram 15/26 → 24/26; transfer 48 (review, held out): 17/25 → 23/25; adversary transfer 96: 98.6 %, One gram 94 %; final: P_leader_relax beats C_creep by 0.4 points [0.0, 0.85] | Needs ≈0.2 s of settled contact; tested only on the simulator's materials; advantage over **gated** creep is 1–3 devices, and a tie at 5 ms latency (LEARN-REVIEW) |
| Same, alternative | **Gated creep** (second integrator active only while commanded motion is steady and one-way; control) | Dev 64: One gram 20 → 28/29; transfer 64 (review): 0.940 → 0.976, 8 gains 0 losses | With a 5 mN hinge on transfer it loses 3 cases (review); nearly all gains are one material; ungated creep collapses with any hinge friction (5 mN: 10 → 4 of 14) |
| Cogging (GM2804 and capstan gimbals) | **Cogging feedforward map** in the controller (control's copy) | Exact map with 4.7 N cogging: Hold 10 → 15/16, Track 0 → 7/16 ([CONTROL.md](team/CONTROL.md)) | A 0.3 rad phase error loses most of it; calib's stop-ramp map recovered only 48–66 % of the amplitude; the bench gives every unit the same cogging phase, which flatters any population map |
| Cheap distorted sensor (±20 % gain, offset, square law, hysteresis, creep) | **Per-device memory bank** (9-coefficient fit with hysteresis/creep memory states from a 3.2 s station run) | Offline contact error 0.288 → 0.0165 N; closed loop 34.7 % → 79.6 % ([LEARN.md](team/LEARN.md)) | Still far below the 95.8 % a reference-quality bridge gives on the same motor |
| Motor constants (kt, R, friction) on a direct drive | Station identification | +11/576 successes over the gain point alone, inside the interval (calib); ±40–60 % unknown friction changes ≤ 2/48 outcomes (simaudit) | Not worth station time on a direct drive; matters on geared drives (above) |
| Spring rate | None needed | Linear 2 kN/m spring with plant ×0.9 or ×1.1 and controller nominal: 0.931–0.941 on transfer 32 (MECH-REVIEW) | Only while the spring is not also the force sensor |
| Gear friction drift ×3 | **Trim coil** (wild) closed on the force reading | FIT0483 transfer 48: 71.3 % vs 57.6 % for dither (review, paired +13.7 [+9.9, +17.7]) | Costs ≈ $15.5–15.7 per hinge (calc: econ's $14.91 parts and labour + $0.61–0.80 for half a DRV8833, WILD-REVIEW; wild's own figure $13.6 assumed a spare bridge); loses to dither + creep on the leader drive at nominal friction (−4.3 points) |

**Marginal value of learning vs physics models** ([LEARN.md](team/LEARN.md), [LEARN-REVIEW.md](team/LEARN-REVIEW.md)):

- **Sensorless:** a neural network reduced the GM2804 contact-force error from 0.121 N (best
  physics estimator) to 0.074 N (39 % better, interval 33–44 %), but 0 of 24 devices met the
  Hold or Touch tolerance. With plant-only inputs the review gets 0.080 vs 0.134 N. Learning
  cannot remove the friction band.
- **Population vs individual:** a population network was 4.6× worse (3.7–5.5) than a
  three-coefficient per-device fit. Unit gain spread is invisible without a reference force.
- **Learned residual on the per-device bank:** offline error ratio 0.59 (0.52–0.69), but in
  the loop it **lowered** retention 79.6 → 75.3 % (Fragile 24 → 17/24) because it was trained
  off-policy. On-policy retraining gave +3.1 points [−3.1, +9.5]: unresolved.
- **With a sensor of the quality the candidates assume (±5 % spread),** the bank reaches
  0.0038 N and a learned residual 0.0026 N, with no task-level change.
- **Shifts with no information:** learning did not repair a 15 K temperature shift (ratio
  1.00) or ageing (6 %); recalibration did. A 4-network ensemble's uncertainty did not notice
  stale calibration (coverage fell to 10–25 %).
- **The One-gram fix is physics, not learning:** the relaxation predictor is a two-parameter
  exponential fit. Learning only showed offline that the drift is close to one exponential.
- **Conclusion:** the marginal value of learning, after tare, a station gain point and the
  relaxation model, is unresolved and at most a few points. Calibration is worth about +59
  points on the gm28 bench (33.1 → 92.5 %, calib) and +60 to +62 points on P_priced with spread
  (32.3 → 91.8–94.0 %, SPREAD).

---

## 4. What needs better physical hardware

**Takeaway: five things cannot be calibrated or learned away in these simulations — a force
sensor after the transmission, an output hinge with no sliding friction, a backdrivable
transmission, fine motor-side position sensing, and a placement observable for put-down.**
Each row gives the threshold the simulations support, the source, and what the review changed.

| Limitation | Quantitative threshold | Source | Review status |
|---|---|---|---|
| **Contact force sensor** at the tip, after the transmission | Required by every bench family. Sensorless error: 16–19 gf rms (gm28), 32–72 gf (geared) against 0.5 gf Touch, 1 gf Fragile, 2.5 gf rms Track, 5 gf Hold; per-unit identified current model 0.14–0.16 N rms (≈30× Touch tolerance) | [SENSING.md](team/SENSING.md) E2, [CALIB.md](team/CALIB.md), [LEARN.md](team/LEARN.md), adversary twins | Reproduced; a richer estimator halves the error but stays far above tolerance (SENSING-REVIEW) |
| Sensor **gain** | ≤ 1 % (1 sd) after calibration and over temperature; Hold fails above 2 %; 3 % kills One gram, Hold, Squeeze, Track (0/24). Adversary allows ≤ 1.5 % | sensing E1; calib tolerance; adversary | Reproduced (8 devices, one field at a time) |
| Sensor **hysteresis** | ≤ ±0.2 gf for a bar cell (±0.5 gf kills Squeeze 19 → 1); adversary ≤ ±0.3 gf; Hall reading ≈ ±0.1 gf | sensing, adversary | Hall "only if ±0.1" overstated: ±0.1 and ±0.2 indistinguishable on transfer |
| Sensor **creep** (0.35 s term) | ≤ 0.1 % of load change (0.3 % halves One gram, 1 % kills One gram and Squeeze); adversary ≤ 0.3 % | sensing, adversary | Supported |
| Sensor noise, rate, latency (families 1–5, 10) | ≤ ≈1×10⁻⁴ N/√Hz; ≥ 400 Hz; latency ≤ 5 ms is harmless for the plain law but costs Squeeze with relax (80.5 %) and One gram with ungated creep (≤ 1 ms needed) | sensing, adversary, embedded | "5 ms and 400 Hz cost nothing" overstated: each costs 2 of 11 One-gram cases (SENSING-REVIEW) |
| **Output-hinge friction** (contact side of the series spring) | Without dither 1–2 mN removes reference One-gram successes (7 → 6 → 4 of 7); 0.02 N removes the gm28's One gram; 0.3 N loses Track. Ball bearings ≈ 3.5–5.3 mN (calc from Koyo μ 0.0010–0.0015 under ≈41 N); printed bushing ≈ 0.44 N. Remedy: steel crossed-strip flexure with ≤ 50–100 N/m and no Coulomb friction (≥ 500 N/m scores 0.784) | [MECH.md](team/MECH.md) §1, simaudit issue 4, adversary | Direction supported; the flexure result only shows "a frictionless hinge works", which the bench assumes anyway (MECH-REVIEW) |
| **Backdrivable, efficient transmission** | Clear loss at η ≤ 0.5 (0.786 [0.744, 0.821]); η ≤ 0.4 (non-backdrivable) 0.58–0.73 and loses Squeeze. Motors: band/load ≲ 0.7 without dither; Pololu 1000:1 (band/load 2.0) fails with any dither | mech §2, motors §6 | **"η ≥ 0.9" is overstated:** η 0.6 and 0.8 both score 0.917, inside the baseline interval (MECH-REVIEW) |
| **Encoder resolution at the contact, direct drives** | GM2804 with 1,024 counts (23 µm) scores 0–1/6 in One gram. 1.46 µm: 5/6; 5.8 µm: 3/6 | motors §6 | "≈1.5 µm needed" overstated: a 2204 at 4.6 µm keeps 8/10 dev and 10/13 tune with creep (MOTORS-REVIEW) |
| Encoder on **geared** drives | A motor-shaft encoder (≈0.03 µm at the pad on the N20 capstan) is needed once creep or relax raises the One-gram ceiling: stock 16 µm encoder keeps 3–4 of 10–13; relax does not rescue it (tune 17/26) | motors §4.11, learn H12 | Reproduced |
| **Servo output encoders** | 4,096 counts on the output = 54 µm at a 35 mm horn; STS3215 0.52–0.64, XL330 0.55–0.59 retention even with a bridge | motors | Plausible, not re-run; STS3215 also has band/load 2.56, so the encoder is not its only problem |
| Encoder data age (embedded) | ≤ ≈400 µs; 800 µs → 0.847, 1.6 ms → 0.10 | [EMBEDDED.md](team/EMBEDDED.md) §4 | Reproduced |
| Cogging stiffness | Below the controller's virtual spring (≈16 kN/m) or mapped; a 5:1 capstan on the GM2804 gives 105 kN/m and One gram 1/10 | motors | Reproduced |
| **Obstruction (F8) sensing noise** | ≈ 2 mN rms, ≤ 2 ms output period, ≤ 4 ms delay for ≈100 %; 5 mN rms keeps 16 of 62 reference passes; sensorless 0/96 | [MANIP.md](team/MANIP.md) | **Overstated for the floor:** 3.6 mN keeps 0.871, a 4 ms period keeps 96/96, 7 ms delay keeps 93/96 (MANIP-REVIEW). Whether the Phidgets cell reaches 1–2 mN rms at 1 kHz is unverified |
| **Placement observable (F9)** | Dead reckoning drops every carried delayed-support object (92/92 reproduced in MANIP-REVIEW; the report says 96/96); 22° tilt + 30 ms step detector restores 88/96 | manip | Overstated as a hardware need: blind over-travel passes 78/96 (protocol loophole) |
| **Contact-location ambiguity** for joint-torque sensing (current, cable tension, hinge flexure) | 1 mm shift = 2.9 % gain error, which removes One gram, Hold, Squeeze and Track; a location estimate within 0.5 mm repairs it; published skins resolve 1–4 mm | adversary Attack 8 | Not challenged |
| **Temperature ambiguity of current** | Hot motor (kt −7 %) vs cold: 8.6–10.3 gf at 1 N (7–9 % of load) hidden from current and encoder | adversary twin A | 0.4 points of the current ratio unexplained (adversary's open question) |
| **Non-backdrivable or stock-encoder brushed gears** | No controller tried made a stock-encoder gearmotor do One gram: retuned mode 4 ≤ 1/8; impulse hold 9/29 and 5/29; F6 overshoots to 6.9 N with ki 30/s | control, manip | "Cannot" overstated in wording (2 parameters, 8 devices); observers and MPC not tried |
| Gear presliding (geared + dither) | Dither rescue disappears at ≥ 2 µm contact-referred presliding in the bench (4/8 → 1/8); 5–20 µm in the independent model | [SIMAUDIT.md](team/SIMAUDIT.md) | Damping explanation refuted; the two models still disagree on the threshold, unexplained |
| Hall magnet temperature | 10 K costs 3 points, 20 K collapses four families uncompensated (0.12 %/K) | adversary, calib | Compensation is calc only |

---

## 5. Cheapest promising complete architectures

**Takeaway: one complete architecture is supported by the final run (P_priced, $139.69–$159.14
per accepted hinge); a cheaper FIT0483 variant ($114.54–$134.00) meets the bar nominally but
fails under modest wear.** Both are proposals, not owner commitments, and neither has been
built.

### 5.1 P_priced (`n20_capstan_cell`): the primary

**Bill of materials summary** (ECON `bom.csv`; prices read 2026-12-16; per start, then × 9/8
for yield):

| Part | Price | Basis |
|---|---:|---|
| Pololu #3071 10:1 HPCB micro gearmotor with extended motor shaft | $25.25 (5+), $27.45 at 1 | price |
| MT6701 magnetic encoder + magnet + sensor PCB | $1.64 + $1.00 + $1.50 | price / allowance |
| Printed 10:1 capstan, Dyneema tendon, print | $1.00 + $0.50 + $1.50 | allowance |
| Linear catalogue series spring, 2 kN/m (±10 % is tolerated) | $1.50 | allowance |
| Crossed-strip spring-steel flexure output pivot, ≤ 60–100 N/m (feeler stock) | $1.50 | allowance |
| Phidgets 3132_0 780 g bar load cell | $6.00 | price |
| Pad, fasteners, harness | $1.00 + $1.00 + $4.00 | allowance |
| **Hinge parts per accepted hinge** | **$53.32** | calc |
| Labour 70 min build + 10 min calibration | $67.50 | allowance |
| Shared 8-channel board (4 × DRV8833, STM32G431, MSPM0 monitor, ADS131M08 for cells) | $5.22 | price + allowance |
| Robot supply, cutoff, board order, host ($235 / 24) + bring-up | $9.79 + $3.75 | allowance |
| Station: basic $1,565 / 80; gain-only weights $1,105 / 80; dead-weight $265 / 80 | $19.56 / $13.81 / $3.31 | calc |

**Price:** $159.14 full boundary with the basic station, $149.17 with a gain-only weight set,
$139.69 with calib's dead-weight station (a Kern 200 g M1 weight, $60.06 at an assumed 1.27
USD/GBP, + $25 fixture + 4 h). Allowance Monte Carlo: median $162, P(≤ $150) = 0.36 with the
dead-weight station; median $188, P(≤ $150) = 0.17 with the basic station.
**Production what-if** (batch 48, 48 hinges per robot, station over 800, half the minutes,
yield 0.95): **$91.80**. Labour is the largest lever: each 10 minutes per hinge costs $8.44.
DIY cash: $539 for a working pair, $837 for eight. Batch 8 → 48 moves the total by under $4.

**Calibration recipe** (CALIB.md, SPREAD.md, ADVERSARY.md items for the integrator):

1. Once, at the station: one 1 s step-and-hold gain point through the idle zero (gain error
   0.16–0.19 % rms in sim). Store in the actuator's own memory.
2. At install: a self-test push that checks gain **and** zero against the motor model, to catch
   swapped calibration files.
3. At every power-up: free-air breakaway Coulomb test (forward and reverse ramps 0 → 3×
   nameplate current over 1.2 s, cut at 3,000 motor counts = 90 µm at the tip, wait 50 ms
   standstill, estimate = nameplate N/A × (i_fwd − i_rev)/2, fall back to nameplate outside
   0.25–4×). Size the dither from the band.
4. Before every approach: free-air tare in the pose of use.

**Controller:** frozen mode 4 force law + relaxation predictor (`relax = 1`) + 3 N dither
(≈0.98× the 3.055 N nominal band; motors and adversary recommend 4 N for wear margin; control
found 4 N costs One gram if the gear preslides). Lean schedule: 10 kHz current loop, 5 kHz
encoder loop, 1 kHz force shaping, 1 kSPS force sensor, float32, ≈10 Mcyc/s per finger
(calc). An independent supervisor ("Guard") inhibits the drive on gross faults; enable its
3 ms identical-encoder-code check, which is **off by default** in the lean configuration
(EMBEDDED-REVIEW). For families 6–9: 22° finger tilt, fixed 5 N squeeze, 30 ms step
placement detector.

**Maintenance rule:** repeat the breakaway test at power-up; alarm and re-size the dither when
the band exceeds 1.3× its commissioning value (adversary); a motor replacement allowance of
50 % per year ($19.35 per hinge-year, allowance, no field data).

**What remains unproven:** every physical property. In order of consequence: N20 gear
presliding (worth 3.7 points and 22 One-gram cases in the final run); the Phidgets 3132's
per-unit gain spread, hysteresis at 0.1–0.4 gf reversals, creep and zero tempco; the
relaxation behaviour of real objects; the flexure's stiffness and hysteresis; whether the cell
reaches ≈2 mN rms at 1 kHz for F8; whether the bar's own compliance eats the 8 mm travel (the
bench bar is rigid); whether an MT6701 and magnet fit the 3071 back shaft; the cheap face
(every run kept the reference face); the 3 Fragile peak hazards; tilt on families 1–5 and 10.
Also: the DRV8833 is rated 2.7–10.8 V (11.8 V absolute maximum) while the priced robot supply
is 12 V, and the 3071 stalls at 1.5 A (extrapolated), so a regulator and current limit are
needed (ECON-REVIEW, under $1 per hinge).

### 5.2 C_fit0483 (`micro_lean_enc`): cheaper, weaker

- **Bill:** DFRobot FIT0483 100:1 ($11.90) with a retrofitted 12-bit motor-shaft encoder
  (4,096/turn), 10 N dither, load cell on the link, no capstan.
- **Price:** $134.00 basic station, **$114.54** dead-weight station, $74.19 production what-if;
  P(≤ $150) = 0.70 with the dead-weight station. DIY $488 per pair.
- **Capability:** final 0.934 [0.915, 0.951] MEETS under `bench`, but **fails under wear ×1.35**
  (0.916, One gram 71.5 %); Squeeze 84–87 % in every condition. Motors-review transfer 96 with
  creep: 0.969 rigid / 0.933 presliding.
- **Unproven:** the encoder retrofit's mechanical fit; the FIT0483's torque constant (frozen
  model vs DFRobot page disagree by 1.4–3×); wear rate. With its friction band at 1.3× the
  load, it needs the maintenance rule more than P_priced.

### 5.3 Add-ons that were not complete architectures

- **Trim coil** (wild): ≈ $15.5–15.7 per hinge (calc: econ's $14.91 + $0.61–0.80 for half a
  DRV8833, WILD-REVIEW) for robustness to large friction growth; not a
  nominal gain.
- **Dual-range force pickup** (wild): splits hysteresis at 0.2 N; "removes the hysteresis
  cliff" is true by construction of the model (WILD-REVIEW); its compliance cost is unknown.

---

## 6. Reproducible experiment scripts and automated tests

**Takeaway: every investigator left tests, and all 179 tests in the 11 investigator suites plus SPREAD that I ran pass; the
motors suite (15 tests, ≈65 s) was not re-run by me and passed in its review.** I ran each
suite once through `revc/force/affordable/team/run` (one thread, 120 s limit) between 18:41
and 18:44 EST, while the final run was finishing. `make check` was not run.

| Investigator | Main modules (`revc/force/affordable/team/<slug>/`) | Test command (from repository root) | Result |
|---|---|---|---|
| mech | `sweep.py` (one plant property at a time), `candidate_hinge.py`, `handcalc.py`, `sideload.py`, `refout.py`, `summarize.py` | `team/run python3 -B -m unittest revc.force.affordable.team.mech.test_mech` | 15 OK (19.5 s) |
| motors | `drives.py` (catalogue, screen), `sweep3.py`, `candidates.py`, `creep_check.py`, `creep_tune.py`, `checks.py`, `tune3.py`, `tables.py` | `team/q python3 -B -m unittest revc.force.affordable.team.motors.test_motors` (heavy, ≈65 s) | 15 OK in MOTORS-REVIEW; not re-run |
| sensing | `sweep.py`, `candidates.py`, `sensorless.py`, `compliance.py`, `decompose.py`, `fusion.py`, `hall.py`, `budget.py`, `analyze.py` | `team/run python3 -B -m unittest revc.force.affordable.team.sensing.test_sensing` | 15 OK |
| calib | `truth.py` (hidden variation), `station.py`, `identify.py`, `run_id.py`, `compare.py`, `compare2.py`, `candidate.py`, `wear.py`, `geared.py`, `presliding.py`, `cogmap.py`, `sensorless.py`, `cost.py` | `team/run python3 -B -m unittest revc.force.affordable.team.calib.test_calib` | 18 OK (2 tolerances were widened, disclosed) |
| learn | `gen.py`, `est.py`, `est2.py`, `closed.py`, `relax.py`, `relax64.py`, `smallres.py`, `onpolicy.py`, `bench.py` (copy, build 203eabbf), `sim/` | `team/run python3 -B -m unittest revc.force.affordable.team.learn.test_learn` | 12 OK |
| control | `bench.py` + `sim/` (copy, build 590fea37), `creep_cand.py`, `creep_geared.py`, `pairs.py`, `sweep5.py`, `robust.py`, `cogff.py`, `tune4.py`, `scan.py`, `refpass.py` | `team/run python3 -B -m unittest revc.force.affordable.team.control.test_copy revc.force.affordable.team.control.test_handcalc revc.force.affordable.team.control.test_creep` | 1 + 3 + 4 = 8 OK |
| adversary | `attack.py`, `creep.py`, `priced.py`, `combine.py`, `honesty.py`, `twins.py`, `dither.py`, `symmetric.py`, `disturb.py`, `geometry.py`, `wildtrim.py` | `team/run python3 -B -m unittest revc.force.affordable.team.adversary.test_adversary` | 21 OK (13.6 s) |
| simaudit | `indep.py` (independent model), `converge.py`, `presliding.py`, `bristle.py`, `perturb.py`, `sensor_rate.py`, `slow_sensor.py`, `output_friction.py`, `population.py`, `crn.py` | `team/run python3 -B -m unittest revc.force.affordable.team.simaudit.test_indep revc.force.affordable.team.simaudit.test_bench` | 9 + 6 = 15 OK (44 s) |
| econ | `cost.py`, `tables.py`, `priced_sim.py`, CSVs `prices.csv`, `bom.csv`, `archs.csv` | `team/run python3 -B -m unittest revc.force.affordable.team.econ.test_cost revc.force.affordable.team.econ.test_priced_sim` | 18 + 5 = 23 OK. No test covers the headline `n20_capstan_cell` sum (review) |
| manip | `model.py`, `fingers.py` (variants), `score.py`, `experiments.py` | `team/run python3 -B -m unittest revc.force.affordable.team.manip.test_manip` | 8 OK (20.7 s) |
| embedded | `elab.py` + `sim/`, `precision.py`, `timing.py`, `lean.py`, `protect.py`, `falsealarm.py`, `cycles.py`, `hand.py`, `n20.py` | `team/run python3 -B -m unittest revc.force.affordable.team.embedded.test_embedded revc.force.affordable.team.embedded.test_hand` | 13 + 9 = 22 OK |
| wild | `trim.py`, `leader.py`, `coil.py`, `ideas.py`, `dual.py`, `bench.py`/`bench2.py` + `sim/`, `sim2/` | `PYTHONPATH=. team/run python3 -B -m unittest revc.force.affordable.team.wild.test_ideas revc.force.affordable.team.wild.test_coil revc.force.affordable.team.wild.test_trim revc.force.affordable.team.wild.test_dual revc.force.affordable.team.wild.test_sim2` | 8 + 2 + 2 + 2 + 2 = 16 OK |
| final (freeze) | `candidates.py`, `evaluate.py`, `bench.py`, `drives.py` (vendored), `manip_final.py`, `precheck.py`, `run_final.sh`, snapshots `sim/`, `sim_creep/` | `team/run python3 -B -m unittest revc.force.affordable.team.final.test_final` | 10 OK (8.0 s, inside `run_final.sh` at 18:31; `run_wrapper.log`) |
| spread | `arms.py`, `probe2.py`, `train_ramp.py`, `handcheck.py` | `team/run python3 -B -m unittest revc.force.affordable.team.spread.test_spread` | 6 OK (0.36 s) |

`team/run` and `team/q` abbreviate `revc/force/affordable/team/run` and `.../team/q`. What
these tests do not cover: most are regressions on saved CSVs or hand-formula checks; they do
not re-run the population results. The reviewers re-ran key populations (their scratch scripts
are under `revc/out/affordable/team/verify-<slug>/`, out of git).

---

## 7. Sources, assumptions and limitations

**Takeaway: prices and a few sensor and motor figures come from vendor pages read on
2026-12-16; almost every physical parameter that decides One gram (presliding, hinge friction,
cell hysteresis and creep, object relaxation, unit spread) is an assumption.** None of the
datasheets read by the team is yet logged in `board/datasheet-log.md`; the investigators could
not write there.

### 7.1 Third-party sources cited by investigators

| Source | Figure used | Cited by | Status |
|---|---|---|---|
| Phidgets 3132_0 product page (phidgets.com/?prodid=223) | $6.00; rated output 800 µV/V "± 800 nV/V" (0.1 %); max hysteresis 390 mg (±0.195 gf modelled); span and zero tempco 39 mg/°C | calib, econ, adversary, candidates.py | Product page, not a datasheet. Siblings 3133–3135 list ±150 µV/V (15 %); 0.1 % treated as a possible typo |
| Pololu #3071 page | $27.45 / $25.25 (5) / $21.38 (100); 6 V, 3,300 rpm, 150 mA free, 1.5 A stall "extrapolated, theoretical", 0.17 kg·cm | econ, motors review | Re-read by two reviewers |
| DFRobot FIT0483 page | $11.90; 0.7 kg·cm at 170 mA, 90 rpm | motors, simaudit | Disagrees with the frozen model by 1.4–3× in torque per ampere |
| iFlight GM2804 with AS5048A | $38.99 | simaudit, motors | price |
| ROBOTIS XL330-M288-T e-manual; robotis.us | 288.4:1, 0.52 N·m, 1.47 A stall at 5 V; current measured at the input; $27.49 | motors | price + pub |
| LCSC listings | DRV8833PWPR $1.5911/1, $1.085/100; TMAG5273 $3.386; MLX90393 $2.3898; STM32G431CBU6 $5.6308; ADS131M08 $4.4135; TMC6300 $5.596; AS5600 $1.569; MT6701 $1.6427 | econ | Search-engine snippets were wrong by 2.5–5×; vendor pages used |
| TI DRV8833 product page | 2.7–10.8 V, 11.8 V abs. max, 1.5 A rms / 2 A peak per bridge (PWP) | wild, econ review | pub |
| Datasheets: TI TMAG5273 SLYS045C, Melexis MLX90393 rev 012, Avia HX711 (SparkFun mirror), Vishay TCRT5000, Interlink FSR 400 (mirror), TI TMAG5170, HT Sensor TAL220F | Hall noise, FSR actuation ≈0.2 N, HX711 50 ms settling at 80 SPS, TAL220F ±15 % sensitivity | sensing (sha256 in SENSING.md), calib, simaudit review | Stored in investigators' scratch folders, not `docs/datasheets/`; two are third-party mirrors |
| Kern 200 g M1 weight; Rice Lake 195671 M1 set $820; Mitutoyo 543-390 1 µm indicator $480.96–$501 at Transcat | Station prices | calib, econ | price (GBP conversion assumed) |
| JLCPCB assembly price page | setup $25.56, stencil $8.21, $1.53 per feeder | econ | price |
| K&J D42-N52 disc magnet | $0.52; Br 1.45 T assumed | wild | Page returned HTTP 403 to the reviewer; unverified |
| LEAP Hand, arXiv:2309.06440 | ≈4 h assembly, $2,000 | econ | pub |
| DIGIT (Lambeta et al. 2020, arXiv:2005.14679); DigiTac comparison arXiv:2206.13657 | ≈$15 at 1,000 units; 60 frames/s | wild | pub |
| US6574958B1 (SMA) | 37 µm wire cycles in ≈0.4 s | wild | pub (one patent) |
| Canudas de Wit et al., IEEE TAC 1995 (LuGre) | friction model for the independent model | simaudit | pub |
| Koyo bearing friction coefficient | μ 0.0010–0.0015 | mech | pub, used for a calc |
| Repository: SKINS.md (magnetic-skin real-data error), HANDS.md (Aero Hand 374 g), BRIDGE.md, COST.md, shop.csv, shop_tools.csv | baselines | several | internal |
| Embedded: STM32G431 $3.80 at 1k, RP2350 $0.80 reel, TRM cycle costs | compute price | embedded | price + pub |

### 7.2 Key modelling assumptions

1. **The frozen single-finger bench** scores families 1–5 and 10 only. One finger presses
   against a fixture, so a wrist sensor and a tip sensor look the same to it (wild).
2. **Families 6–9 exist only in manip's new reduced two-finger model:** one plane, symmetric
   object, no rotation, Coulomb pads, no micro-slip, conventions declared by manip (onset 2 mN,
   slip onset 0.02 mm). It is tested against hand calculations, not against the C++ bench.
3. **The reference hinge is frictionless** (`output_dry = 0`) for the reference and every
   cheap profile except where stated. The reference's own One gram depends on it.
4. **Gear presliding of the cheap gears is unmeasured.** `bench` gives them the reference
   gear's presliding (also to the direct-drive GM2804); `rigid` removes it. The bench's
   presliding is undamped.
5. **Reference face and, in most runs, reference cable retained.** No run used a priced face.
   P_priced's spring and pivot are the only priced mechanics simulated.
6. **The cheap motor plant equals its controller's nominal law** (no unit spread) in every run
   except calib's and SPREAD's hidden-variation runs.
7. **Sensor model:** Phidgets-like cell with gain 1.005 and ±0.195 gf hysteresis, rigid bar,
   ideal tip location, no thermal drift of the zero during a task.
8. **Object mix:** 3 of 8 bench materials relax; one ("delayed") carries almost all One-gram
   differences. Retention depends on that mix.
9. **Allowances** (econ): labour minutes (80 min for P_priced), yield 0.9, station capital and
   minutes, station life 80 hinges, robot supply $35, cutoff $60, board order $60, host $80,
   board fabrication, mechanical parts, motor replacement rates (brushed 50 %/yr). The
   reference carries the $3,470 station; candidates carry $1,565 or $265.
10. **Embedded cycle counts** are calculations with assumed instruction costs; no firmware ran.

### 7.3 Contradictions found between reports

| Topic | Conflict | Resolution used here |
|---|---|---|
| Leader dither | Motors and adversary recommend 4 N (wear margin); control found 4 N costs One gram under presliding (19/29 vs 23/29); the freeze used 3 N; adversary's 99.83 % priced result used 4.05 N | Final numbers are 3 N; the 4.05 N numbers are labelled |
| Headline condition | Every investigator's leader numbers were under `rigid`; the final headline is `bench` | Both reported; `bench` is 3.7 points lower for P_priced |
| Calib's 92.1 % | Quoted in ECON.md and ADVERSARY.md's observability table; calib withdrew it (truth leak) and corrected it to 90.9 % | 90.9 % |
| Cause of breakaway bias | CALIB.md: the series spring; CALIB-REVIEW: the reverse leg starts while coasting (ratio 0.54 with or without spring); SPREAD attributes its threshold choice to presliding length | Review's mechanism |
| "Passes every protocol floor" | ECON and ADVERSARY headlines | True for six families on ≤ 96 devices with ideal per-unit sensors (reviews); now true on 256 final devices for six families, not with spread |
| Hysteresis and creep limits | Sensing ±0.2 gf / 0.1 %; adversary ±0.3 gf / 0.3 % | Both stated; sensing's is stricter |
| Latency tolerance | Sensing "5 ms costs nothing"; adversary: 5 ms costs Squeeze with relax and One gram with ungated creep; embedded: 2 ms harmless (gm28) | Depends on the law; ≤ 1 ms for creep, ≤ 5 ms with a Squeeze cost for relax |
| Quantisation | Sensing "3 gf costs nothing" | Unit error: 0.31 gf was tested; 1.02 gf loses one One-gram and one Squeeze case |
| Transmission efficiency | Mech "η ≥ 0.9"; simaudit "≥ ≈0.9, One gram lost at 0.81"; motors "η ≳ 0.75 or dither" | Review: only η ≤ 0.5 is a resolved loss |
| Trim on the leader | Wild "ties dither + creep"; review on transfer: −4.3 points | Review |
| Wild's price | "Spare DRV8833 bridge, $0"; econ's board has none spare | +$0.61–0.80 per hinge |
| Embedded frozen-encoder fix | Report: cut in 2.9 ms; review: off by default in the recommended configuration | Must be enabled |
| F9 hardware | Manip: placement observable needed; review: blind over-travel passes 78/96 | Tilt kept as the honest solution; loophole noted |
| Econ gain-station share | JSON $9.59; code and tables $13.81 | $13.81 |
| Pre-freeze P_priced vs econ priced_sim | econ used 2.6 kN/m, 150 N/m pivot, tare before the spring; the freeze uses 2 kN/m, 60 N/m, tare after | Not directly comparable (NOMINATION) |

---

## 8. Failed hypotheses and why

**Takeaway: the cheapest routes failed on physics, not money — anything without a tip force
sensor, anything with sliding friction between the spring and the contact, and any fix that
depends on a gear property nobody has measured.** Grouped by subject; numbers are sim unless
marked.

**Sensing without a tip force sensor**

1. *Current plus encoder can replace a force sensor.* Falsified: 16–19 gf rms on the gm28,
   32–72 gf geared (sensing); 0.14–0.16 N rms with per-unit identification and motion
   direction given (calib); 0 % retention on families 1–5, 10.
2. *Neural force estimators reach delicate tolerances.* Falsified: best 0.074 N rms, 0/24
   devices pass Hold or Touch (learn H1).
3. *A request-fed network is a usable estimator.* A shortcut: with the force request as an
   input it looked usable (Track rms 0.023 N); when actual force departed from the request
   (gain 0.8) the error rose to 0.35 N and Hold passed 0/24 (learn).
4. *Sensor fusion: current fills the fast band of a noisy Hall reading.* Falsified: the current
   error above 5–50 Hz is still 12.6–15.5 gf (sensing).
5. *A sensorless series spring driven by position.* Falsified: +121 % error on a soft object
   (wild).
6. *Sensorless obstruction detection.* 35–40 ms, 0/96 (manip).
7. *Motor current can independently bound force (protection).* Falsified on geared drives:
   the friction and dither swing (≈11 N) exceeds task forces (embedded). Review: the blindness
   is real, but on hpcb it comes mostly from gear friction (7.7 N band); the guard's 5 ms filter
   cuts the dither to ≈1.4 N (EMBEDDED-REVIEW).

**Cheap force sensors**

8. *FSRs for gentle touch.* Datasheet actuation ≈0.2 N exceeds the 0.10 N Fragile target and
   1 gf Touch: 0 % (sensing).
9. *Magnetic skins as the normal-force sensor.* 2.8 % retention at SKINS.md's real-data error
   (sensing); 8–30× too coarse (adversary).
10. *An HX711 at 80 samples/s is enough for slow families.* Falsified even optimistically:
    34.7 %, Track 2/24 (sensing). Simaudit's "80 SPS gives Touch and Hold after retuning" is
    overstated: the HX711's 50 ms settling (datasheet) drops it to ≈20/32.
11. *A single TMAG5273 Hall sensor matches a bridge.* 54–70 % (sensing).
12. *Two Hall sensors on a spring match a load cell for $0.87 less.* 89.4 % and Squeeze 71 %
    on transfer (adversary); 82.6 % on tune (sensing).
13. *A softer Hall spring improves resolution.* Range-limited and costs travel (sensing, calc).
14. *Lowering the force filter corner recovers noisy Hall sensors.* No effect (sensing).
15. *A population-mean gain is nearly as good as per-unit gain.* 194 vs 486 of 576 (calib).
16. *Calibrated current can stand in for the bridge.* Falsified (calib, 0.139 N best).

**Motors, gears and servos**

17. *Smart servos as sold.* STS3215 0.52–0.64, XL330 0.55–0.59 (motors): output-side encoders.
18. *Dither transfers from hand-picked to unseen devices.* FIT0483 dither: 4 of 5 hand-picked,
    4 of 9 unseen (adversary); first dither trials at 0.3–3 N failed because the amplitude was
    below the band (motors).
19. *Dither is a robust geared One-gram fix.* Conditional on presliding < ≈1–2 µm (bench) or
    5–20 µm (independent model), unmeasured (simaudit).
20. *A dither fixed at the nominal band survives wear.* ×1.4 friction fails a fixed dither on
    the FIT0483; ×1.5 with 3 N drops the leader's One gram 68 % → 12 % (adversary).
21. *Recalibrating friction after wear is enough.* The dither must also be re-sized (adversary).
22. *The stock-encoder FIT0483 is enough.* True only under the frozen law; with creep its One
    gram fell to 3–4 of 10–13 and the predictor did not rescue it (motors, learn H12).
23. *The cheapest $6.99 150:1 N20 with a cell reaches 90 %.* 88.9 %, One gram 52 % (econ).
24. *A 5:1 capstan improves the GM2804.* Cogging stiffness ×25, One gram 10 → 1 of 10 (motors).
25. *Lower controller gains compensate a coarse encoder.* 3/6 → 1/6 (motors).
26. *The motor is what limits One gram.* An ideal motor passes 7/13 tune devices; the gap is
    the mode 4 law on relaxing objects (motors, adversary).
27. *Self-locking drives are fine because holding is easy.* Squeeze 0–6/14, One gram 0/7 at
    η ≤ 0.4 (mech).

**Mechanics**

28. *Printed flexure hinges are good enough.* Rejected in mech's model (Coulomb dead band);
    the review says the proxy overstates hysteresis for small motions, so this is **not
    settled**.
29. *Hinge friction is always harmful.* With dither, 20 mN raised gm28 One gram 3/7 → 8/7,
    but only inside a factor-of-two window chosen on dev and tune (mech, review).
30. *A constant preload spring removes backlash losses.* 0.929 → 0.841 at 0.3 N (mech).
31. *A stiffer series spring is better.* 12 kN/m lost One gram and Fragile (mech).
32. *Calibrating backlash recovers backlash losses.* Identical cal and nom (mech).
33. *The reference's One gram comes from precision sensing.* It also needs a frictionless
    hinge: 2 mN removes 3 of 7 (mech).
34. *Ball bearings at the output cost nothing.* Without creep, 8 mN = 150 N/m pivot (econ);
    with plain creep 4 mN cuts One gram to 36 % (adversary).

**Control**

35. *Ungated creep is safe.* It winds up across any hinge dead band: 5 mN 10 → 4 of 14
    (control); wear ×1.35 + 4 mN: One gram 20 % (adversary).
36. *Retuning mode 4 fixes stock-encoder gearmotors.* ≤ 1/8 (control).
37. *Impulse (mode 5) control beats dither.* 9/29 and 5/29 vs 11/29 and 16/29; cheaper to run
    only (control). Drift-predictive firing, pulse splitting, early start, lower amplitude: no
    gain.
38. *Pulse displacement scales with width squared.* The "0.3–0.5 gf quantum" was itself
    refuted by the review (short pulses had fired at larger amplitudes).
39. *Dither aliasing causes the Squeeze loss at 400 Hz.* Refuted: same loss with dither off
    (CONTROL-REVIEW).
40. *A quick correction-rate retune fixes relaxing objects.* Ripple rises past 2 gf first
    (adversary).
41. *Cogging or sensor noise causes the delayed-object ripple.* Removing both leaves
    2.6–2.9 gf (adversary).

**Learning**

42. *A population network replaces per-device calibration.* 4.6× worse (learn H2).
43. *A learned residual fixes stale calibration after temperature or ageing.* Ratio 1.00 and
    0.94 (H3).
44. *A short-window network learns slow sensor memory.* 0.192 N, false contact 475 ms early
    (H4).
45. *Ensemble spread flags stale calibration.* σ unchanged while coverage fell to 10–25 % (H6).
46. *A learned residual that halves offline error improves closed-loop success.* 79.6 → 75.3 %
    (H9); loss weighting toward light forces made it worse (H10).
47. *The relaxation predictor is robust to wear ×1.35.* 17/26 on tune (H13).
48. *A population prior makes few-shot calibration cheaper.* Only for a 0.4 s run (H8).

**Unconventional**

49. *Wrist sensing replaces tip sensors.* 0 N of grip force is visible in a two-finger grasp
    (Newton's third law; wild, calc).
50. *Vision tactile sensing (DIGIT class) closes the force loop.* 26.7 ms worst-case detection
    at 60 fps > 15 ms (calc). Review: at ≥ 120 fps it is 18.3 ms, at 240 fps 14.2 ms, so the
    kill holds only for 60 fps.
51. *SMA as the fine actuator.* 2.5 Hz full-stroke < 5 Hz Track (one patent; partial strokes
    not assessed).
52. *An LRA as a fine force source.* 0 N static force.
53. *A gearless trim makes the cheap gearmotor pass One gram.* 60 % retained (wild).
54. *Trim and creep add.* They fight; with an interlock the result equals the trim alone.
55. *A stronger trim (v7) raises One gram.* Unchanged at 58 %, 1.47 W coil heat.
56. *One motor and sensor for two opposed fingers saves money.* $4–$29, loses individual
    finger force.

**Embedded and simulation**

57. *One global fixed-point format works.* Q7.24 0.17, Q11.20 0.21, Q15.16 0.00 (embedded).
58. *A 1 kHz force loop is enough as tuned.* 0.29; 0.81 with alpha rescaled.
59. *Phase current decays below 10 mA within 2 ms of inhibit.* Back-EMF keeps ≈0.05 A.
60. *Bench pass/fail depends on the integration step.* 0 flips in 192 × 3 (simaudit).
61. *Common random numbers in One gram inflate success.* 0 of 16 flips (independent model only).
62. *Presliding damping explains the bench/independent-model disagreement.* Refuted at 2–5 µm
    (SIMAUDIT-REVIEW); the disagreement is unexplained.
63. *Telling the controller exact friction is what makes cheap motors pass.* ±40–60 % unknown
    friction changes ≤ 2/48 outcomes.

**Economics and calibration**

64. *A $25 finger.* $54.82 at zero labour, batch 8; $33.38 at zero labour in production.
65. *$50 with paid labour and a force sensor.* $63.15 at zero labour (batch 8).
66. *Batch size is a major lever.* 8 → 48 moves totals by $1.86–$4.13.
67. *A cheap motor is what makes the finger cheap.* The reference sensing package and machined
    mechanics account for $215; the motor change $17.
68. *Per-unit motor constants improve success on a direct drive.* +11/576, inside the interval.
69. *The stop ramp gives a usable cogging map.* 48–66 % of the amplitude.
70. *Free-motion regression identifies geared friction.* Mass 2.2 vs 4.5 kg, Coulomb 1.16 vs
    3.25 N.
71. *The breakaway test transfers between drives unchanged.* 0.54 of true on the N20 capstan.
72. *The global "no station" option.* Tare alone keeps 32.3 % on P_priced with spread (SPREAD)
    and 85.2 % even with a 1 %-class cell (calib).

---

## 9. Results still requiring independent verification and physical measurement

**Takeaway: the final result is a single simulation run; the two physical unknowns that move
it most are N20 gear presliding and the load cell's per-unit gain.** Ranked by how much each
could change the answer to "≥ 90 % at ≤ $150".

1. **The final run itself** (0.956 [0.941, 0.970]). It has not been re-run or reviewed. A
   verifier should recompute retention from `rows.csv` (my scratch recomputation matched to 4
   decimals) and inspect the 3 Fragile peak hazards.
2. **N20 + capstan gear presliding and damping.** Worth 3.7 points and 22 One-gram cases
   between `bench` and `rigid`; also decides the dither size (3 vs 4 N). Needs a physical
   measurement; the bench cannot settle it.
3. **Phidgets 3132 per-unit gain tolerance** (0.1 % vs 15 %), hysteresis at small reversals,
   creep and zero tempco. Decides whether the station is needed ($19 per hinge) and whether
   the ±0.195 gf hysteresis model holds.
4. **P_priced with unit spread on the final population.** SPREAD (transfer, unreviewed) puts
   One gram at 74 %, below the floor. Needs review and a rerun on clean devices.
5. **The relaxation predictor on real objects.** All its gains come from the simulator's
   Prony materials, chiefly one. Real pads and objects may relax with several time constants
   or slip during the 0.15 s fit.
6. **The flexure hinge** (stiffness ≤ 60–100 N/m, hysteresis, buckling margin) and whether any
   real hinge stays below ≈1–2 mN of friction.
7. **Families 6–9 model** (new, tuned on development, unverified against any other model) and
   the effect of 22° tilt on families 1–5 and 10.
8. **Cell compliance and travel.** The bench bar is rigid; a real bar may eat the 8 mm travel
   budget that already limits Squeeze.
9. **Economic allowances:** labour minutes, yield, station life. P(≤ $150) is only 0.36 even
   with the dead-weight station.
10. **Encoder noise at rest** (MT6701) for the 3 ms frozen-encoder check; magnet fit on the
    3071 back shaft.
11. **Gear wear rate** per operating hour (no data); it sets the maintenance interval.
12. **Embedded cycle counts** on a real microcontroller.
13. **The unexplained disagreement** between the bench and the independent model on where
    dither stops working (2 µm vs 5–20 µm presliding).

---

## 10. Exact reproduction commands

Run from the repository root. `R=revc/force/affordable/team/run` (light: one thread, 120 s)
and `Q=revc/force/affordable/team/q` (heavy: serialised by a lock; use for anything > 60 s or
> 1 core). **Run heavy jobs one at a time** (the machine crashed on parallel heavy jobs on
2026-12-10). Outputs go to `revc/out/affordable/team/<slug>/` (out of git).

**Bench baseline** (reference vs `common.cheap` gm28, development devices; handover baseline
95.8 % on 8):

```sh
$R python3 -B -m revc.force.affordable.team.adversary.attack baseline 8
```

Checked at 18:52 EST: retention 0.9583 on development 0–7, One gram 3 of 4 kept, 8.5 s, 0
errors. The command writes `baseline.csv` and `baseline_ref.csv` into adversary's output
folder and appends a line to its `summary.jsonl`; my check overwrote those two CSVs with the
same deterministic result and added one summary line.

**Final run (heavy, once per commit; refuses if the frozen paths changed or report.json exists)**:

```sh
revc/force/affordable/team/final/run_final.sh d1eea37268e6d24d068f19f23954c09b400c797d
# internally: $R python3 -B -m unittest revc.force.affordable.team.final.test_final
#             QTIMEOUT=2700 QTHREADS=4 $Q python3 -B -m revc.force.affordable.team.final.evaluate \
#               --freeze <commit> --pairs 128 --plan full --workers 4 --manip-n 128
```

It refuses a second run on the same commit; reproduce from a new freeze commit (new seed) or
re-score `rows.csv`.

**Families 6–9 (manip model)**:

```sh
# final draw only (inside evaluate.py): python3 -B -m revc.force.affordable.team.final.manip_final <seed> 128 <outdir>
python3 -B -m revc.force.affordable.team.manip.score --n 96 --variants ref lead_tilt --tag X     # ~20 s per design
python3 -B -m revc.force.affordable.team.manip.score --n 96 --tag X --merge
python3 -B -m revc.force.affordable.team.manip.experiments f8_noise      # also f8_onset, f8_rate, f9_tilt 0 6, f6_gear 0 6
```

**Headline results by investigator** (heavy ones marked Q):

```sh
# adversary: leader + relax on 96 transfer devices (6 chunks), then combine
for st in 0 16 32 48 64 80; do $R python3 -B -m revc.force.affordable.team.adversary.creep r_dith1.35 $st; done
$R python3 -B -m revc.force.affordable.team.adversary.combine creep_r_dith1.35
# adversary: priced mechanics 2 kN/m, 60 N/m, 4.05 N dither, relax (99.83 %)
for st in 0 16 32 48 64 80; do $R python3 -B -m revc.force.affordable.team.adversary.priced k2000_p60_d4 $st; done
$R python3 -B -m revc.force.affordable.team.adversary.combine priced_k2000_p60_d4
SYMMETRIC_HINGE=0.004 $R python3 -B -m revc.force.affordable.team.adversary.creep r_dith1.35h0.004 0
# control: gated creep on the candidate, development 0-63, then paired statistics
RTIMEOUT=60 $R python3 -B -m revc.force.affordable.team.control.bench
for s in 0 32; do for k in 0 1600; do RTIMEOUT=118 $R python3 -B -m revc.force.affordable.team.control.creep_cand \
  32 $s development 1,2,3,4,5,10 $k gate_od0._${s}_$k 1 \
  "{'world':{'output_dry':0.},'law':{'creep_vfc':1.5,'creep_vmin':.0002}}"; done; done
python3 -B -m revc.force.affordable.team.control.pairs gate_od0._0_0.csv,gate_od0._0_1600.csv,gate_od0._32_0.csv,gate_od0._32_1600.csv 1600
# learn: relaxation predictor (build the copy first, Q)
$Q python3 -B -m revc.force.affordable.team.learn.bench
for a in cand candrelax candcreep; do for st in 0 12 24 36; do LEARN_POP=tune RTIMEOUT=115 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 12; done; done
$R python3 -B -m revc.force.affordable.team.learn.relax64
# calib: hidden-variation gm28 comparison and the priced candidate
for s in 0 8 16 24; do $R python3 -B -m revc.force.affordable.team.calib.compare run $s 8; done
$R python3 -B -m revc.force.affordable.team.calib.candidate train
for s in 0 8 16 24 32 40; do $R python3 -B -m revc.force.affordable.team.calib.candidate $s 8; done
# spread on P_priced (Q, ~1 min with 4 threads)
$Q python3 -B -m revc.force.affordable.team.spread.arms 0 96 4
# motors: six families with creep; screen
$R python3 -B -m revc.force.affordable.team.motors.drives screen
$R python3 -B -c "from revc.force.affordable.team.motors import creep_tune as T; T.six(24, 'development', True)"
# mech: one-property sweeps (Q) and tune confirmation (Q)
$Q python3 -B -m revc.force.affordable.team.mech.sweep output gm28 16
$Q python3 -B -m revc.force.affordable.team.mech.sweep confirm gm28 32 tune
# sensing: sensor fields and candidates (Q)
$Q python3 -B -m revc.force.affordable.team.sensing.sweep bias beta memory relax nonlin sensor_mass
$Q python3 -B -m revc.force.affordable.team.sensing.candidates 24 0
# simaudit: convergence (Q, ~2.5 min) and presliding
$Q python3 -B -m revc.force.affordable.team.simaudit.converge 8 reference,gm28,micro,hpcb
$R python3 -B -m revc.force.affordable.team.simaudit.presliding bench micro
# econ: prices and tables (light); priced simulation (Q, ~1 min each)
$R python3 -B -m revc.force.affordable.team.econ.cost
$R python3 -B -m revc.force.affordable.team.econ.tables
$Q python3 -B -m revc.force.affordable.team.econ.priced_sim 24 0 springs
# embedded: lean schedule and protection
$R python3 -B -m revc.force.affordable.team.embedded.lean 16 development
$R python3 -B -m revc.force.affordable.team.embedded.protect 4 lean
# wild: trim pooled results
$R python3 -B -m revc.force.affordable.team.wild.trim pooled
```

Full per-investigator command lists are in each report's "Reproduce" section:
[MECH](team/MECH.md), [MOTORS](team/MOTORS.md) §9, [SENSING](team/SENSING.md), [CALIB](team/CALIB.md),
[LEARN](team/LEARN.md), [CONTROL](team/CONTROL.md), [ADVERSARY](team/ADVERSARY.md), [SIMAUDIT](team/SIMAUDIT.md),
[ECON](team/ECON.md), [MANIP](team/MANIP.md), [EMBEDDED](team/EMBEDDED.md), [WILD](team/WILD.md), [SPREAD](team/SPREAD.md).
Several commands overwrite the investigator's own outputs (for example `econ.cost`); verifiers
wrote to `verify-<slug>/` instead.

---

## 11. Recommended next experiments

**Takeaway: the next useful evidence is physical, and the first three measurements are cheap
— but the current Revision C scope forbids purchases and powered tests, so each needs the
owner's decision first.** Ranked by expected information value (how much the result could
change the design or the ≤ $150 verdict); cost is source price or allowance.

| Rank | Experiment | Decides | Pass / kill criterion | Cost (price or allowance) |
|---|---|---|---|---|
| 1 | **Gear presliding, friction band and breakaway of a real Pololu 3071 + printed 10:1 capstan** on calib's dead-weight fixture: small current reversals against a dead weight, output displacement read by a 1 µm indicator (0.1 µm below 5 µm presliding); 4–8 units for spread | Whether `bench` (0.956) or `rigid` (0.993) is closer; dither size 3 vs 4 N; breakaway-test bias; unit friction spread | Presliding < ≈1–2 µm and damped: dither result stands. Larger: One-gram results need re-scoring with the measured value | $265 fixture (Kern 200 g M1 $60.06 + $25 fixture + 4 h) + $27.45 per motor + $481–$501 indicator |
| 2 | **Phidgets 3132 characterisation:** per-unit gain against M1 weights (4–8 cells), an up-and-down hysteresis loop at 0.1–0.4 gf reversals, 0.35 s creep, zero drift over 10–20 K | Whether the station is needed; whether the sensor model (±0.195 gf, gain 1.005) is honest. Round two (X1, [§2.6](#26-round-two-what-the-first-final-comparison-did-not-cover-sim-calc-reviewed)) found that if the listed 390 mg is a half-width, Squeeze sits on its floor, so this is now the single most decisive measurement for the ≤ $150 verdict | Gain sd ≤ 1 % → station optional; hysteresis half-width > 0.2 gf or creep > 0.1–0.3 % → sensor model and result must be re-run | $6 per cell + weight set + an ADC board |
| 3 | **MT6701 code noise at rest** on the 3071 back shaft, and magnet fit | Whether the 3 ms frozen-encoder check works or a back-EMF observer is needed | > 1 LSB toggling at rest: check usable | $1.64 + magnet + PCB |
| 4 | **Steel crossed-strip flexure stiffness and hysteresis** (feeler stock), plus buckling margin | Whether the 60 N/m frictionless pivot exists | ≤ 60–100 N/m, hysteresis ≪ 1 mN at the pad | ≈ $1.50 of stock + fixture |
| 5 | **Relaxation of real pads and test objects** (step load, record force decay) | Whether the relaxation predictor's gain is real | One dominant exponential at 0.02–5 s | Uses the same fixture |
| 6 | Series spring rate check (±10 %) and cell bar compliance | Squeeze travel budget | Travel at 4.5 N within 8 mm | Low |
| 7 | Friction growth per operating hour of the N20 gearbox | Maintenance interval | Band growth < 1.3× between power-ups | Long-duration powered test |

Simulation work that needs no hardware (allowed now), in order of value:

1. Review the final run and SPREAD; re-run SPREAD on clean devices with `wear135` and
   `hinge4mN` crossed with unit spread.
2. Score P_priced with the measured presliding once item 1 exists; until then, report both
   `bench` and `rigid`.
3. Run families 1–5 and 10 with the 22° tilt; port families 6–9 into the C++ bench, or check
   manip's model against it.
4. Model the Phidgets bar's compliance (`world beam_k`) in the travel budget.
5. Re-score finalists with symmetric hinge friction and report unconditioned success
   (adversary).
6. A run-time stick alarm (no dither-synchronous encoder motion while holding) that triggers
   the breakaway re-test (adversary).
7. Investigate the 3 Fragile peak hazards of P_priced under `bench`.
8. **Added after round two.** X1 is done for V2_priced: 92.9% at bench and 90.6% (inconclusive)
   under wear (§2.6). Repeat it on new devices. Add INDEP2's residual guard and a guard for EMBED2's
   τ = 5 s, A × 5 fault to the predictor, and confirm both on new devices. Run families 6–9 with
   the drum face. Add a silicone relaxation term to the face law. Run families 1–5 and 10 with a
   pad-normal cell under the 22° tilt. Draw a new transfer set, because 160–255 is spent.

---

## 12. Inventory of changed and created files, and outstanding integration work

**Takeaway: up to commit c60e207 the study added 325 files (+35,441 lines, −9) in 8 commits
since 57700e7, almost all under `revc/force/affordable/team/` and
`docs/rev-c/force/affordable/team/`.** Counts are from read-only
`git diff --numstat 57700e7..c60e207`. They do not include the later integrator commits
(145c05f, 4dfac56, f169d6a) or the post-final working folders created 18:47–18:55 EST
(`team/attack2`, `calib2`, `embed2`, `face`, `indep2`, `manip2`, `tier100`, and
[CALIB2.md](team/CALIB2.md)), some of which were untracked at 18:56. Outputs under `revc/out/` are
ignored by `revc/.gitignore` and are not in git.

**Added after c60e207 (integrator, 18:45–20:12 EST).**

| Commit | What it added |
|---|---|
| 145c05f, 4dfac56 | v1 final evidence (`team/final/evidence/`) and the executive summary |
| f169d6a, 07b9f74, 894081a | SPREAD.md, sections 2–12 merged, and CALIB2.md with `team/calib2` |
| a110eb2 | INTEGRATOR-LOG.md |
| 93d2ec0 | the v2 freeze (`team/final2/`: candidates, evaluator, runner, 9 tests, vendored investigator code with VENDOR.sha256). It also includes the six round-two working folders (`team/face`, `manip2`, `indep2`, `attack2`, `tier100`, `embed2`) and their reports FACE, MANIP2, INDEP2, ATTACK2, TIER100 and EMBED2 |
| cc97c2c | the v2 freeze hash, posted to the bulletin |
| the X1 commit | `team/x1/` (x1.py, test_x1.py with 2 tests, evidence/report_256.json): V2_priced re-scored with the pessimistic cell hysteresis |
| the final commit of this session | v2 evidence (`team/final2/evidence/`: report.json, manip.json, rows.csv.gz, logs, SHA256SUMS); ROUND2-REVIEW.md; §2.5 and §2.6 of this file; three datasheet entries in `board/datasheet-log.md` |

Test count at 20:03: `python3 -B -m unittest discover -s revc/force/affordable -t . -p 'test_*.py'`
(through `team/run`) ran **338 tests, all pass**, in 292 s. The documentation check
(`python3 -B -c "from revc.check import documents; documents()"`) passes: 169 C documents and
2,744 local references. It does not scan `docs/rev-c/force/`, so a separate script checked every
link in this file: 0 missing.

| Directory | Files | Lines added | Contents |
|---|---:|---:|---|
| `docs/rev-c/force/affordable/team/` | 26 | 8,599 | 12 reports, 12 reviews, BULLETIN.md, SPREAD.md (this file not yet committed) |
| `docs/rev-c/force/affordable/` | 1 | 49 | PARALLEL-RESEARCH-HANDOVER.md |
| `AGENTS.md` | 1 | 15 | writing rules |
| `revc/force/affordable/` (`leaves.py`, `spring.py`, `prices.csv`) | 3 | 180 | previous agent's face, spring and prices (44b2bb9) |
| `revc/force/affordable/evidence/` | 3 | 491 | `blades.csv`, `faces.csv`, `springs.csv` |
| `revc/force/affordable/sim/` | 5 | +59 / −8 | side-load model in the frozen bench (44b2bb9) |
| `revc/force/affordable/team/` (common, README, q, run, `__init__`) | 5 | 226 | shared interface |
| `team/adversary` | 16 | 1,506 | attacks, honesty audit |
| `team/calib` | 22 | 1,709 | hidden variation, station, identification |
| `team/control` + `control/sim` | 23 + 11 | 1,003 + 1,032 | creep and impulse laws, bench copy |
| `team/econ` | 9 | 1,588 | cost model, prices, BOM |
| `team/embedded` + `embedded/sim` | 18 + 12 | 1,280 + 1,392 | lean schedule, protection, bench copy |
| `team/final` + `final/sim` + `final/sim_creep` | 11 + 11 + 11 | 1,366 + 1,167 + 1,032 | frozen candidates, evaluator, snapshots |
| `team/learn` + `learn/sim` | 21 + 11 | 2,047 + 1,167 | estimators, relaxation predictor, bench copy |
| `team/manip` | 8 | 1,129 | families 6–9 model |
| `team/mech` | 11 | 971 | mechanical sweeps |
| `team/motors` | 14 | 1,347 | drive catalogue and sweeps |
| `team/sensing` | 12 | 1,108 | sensor sweeps and candidates |
| `team/simaudit` | 18 | 1,319 | independent model, convergence |
| `team/spread` | 6 | 500 | unit spread on P_priced |
| `team/wild` + `wild/sim` + `wild/sim2` | 16 + 10 + 10 | 1,194 + 963 + 1,002 | trim, dual range, bench copies |

**Outstanding integration work**

1. **The relaxation predictor and gated creep are not in the frozen shared bench.** They live
   in `team/learn/sim` (relax) and `team/control/sim` (creep) and are snapshotted in
   `team/final/sim` and `team/final/sim_creep`. Porting either to `revc/force/affordable/sim/`
   is about 20 lines of `motion.inc` plus law fields; the frozen-bench identity tests (T2, T7
   in `test_final.py`) should follow.
2. **Cogging feedforward exists only in control's copy** (`cogff.py`), not in the frozen bench
   or the final snapshots.
3. **Families 6–9 are not in the C++ bench.** They exist only in manip's Python model, which
   cannot represent relax, creep, the priced spring or flexure, or dither.
4. **Tilt has not been checked on families 1–5 and 10.**
5. **Six bench copies** (control, learn, embedded, wild ×2, final ×2) diverge from the frozen
   bench. Builds are pinned by hash; the duplication should be retired once (1) is done.
6. **`common.scorecard` scores simulator exceptions as task failures silently**; the final
   evaluator counts them separately, but investigators' scripts do not all do so.
   Related: `team/final/evaluate.table()` counts a trip only if the field is 1, 1., "1" or True.
   Rows reloaded from CSV carry "1.0", so their trips vanish. The frozen reports were computed in
   memory and are correct. Any script that re-scores stored rows must convert the field first, as
   `team/x1/x1.py` does (test_x1 tests this). The frozen file was left unchanged.
7. **The bench gives cheap direct drives the reference gear's presliding** and gives every
   unit the same cogging phase; both need explicit fields per profile.
8. **Datasheets** read by sensing, calib, embedded and adversary are in scratch folders, not
   `docs/datasheets/`, and none is logged in `board/datasheet-log.md`. The three round-two PDFs
   (MT6701, TAL220F, Adafruit 4540) are now in `docs/datasheets/` and logged.
9. **Econ needs:** a hand-calc test for the headline `n20_capstan_cell` total; the $9.59 →
   $13.81 fix in its JSON; a supply regulator and current limit line for the DRV8833 at 12 V;
   the Hall and trim prices corrected per the reviews.
10. **Embedded's 3 ms frozen-encoder check must be switched on** in the lean configuration.
11. **The handover's interim section (17:30) is superseded** by the final run on points 3 and
    5: the leader now passes every floor on 256 final devices under `bench`; the hinge result
    is confirmed (reference One gram 130 → 84 with 4 mN).
12. `make check` has not been run for this study. AGENTS.md says to use the documentation check
    alone during Revision C, and the full target starts the held A/B builds.
13. **Round-two follow-ups that are not done.**
    - Port EMBED2's float32 predictor and guard 2 into the bench, and add INDEP2's residual guard.
    - Close the τ = 5 s, A × 5 escape.
    - X1 is done for V2_priced on the v2 final devices: bench 92.9%, wear 90.6% (inconclusive). It is not done for families 6–9.
    - Add a silicone relaxation term to the face law.
    - Run families 6–9 with the drum face and with the V2 finger.
    - Draw a new transfer set.
    - Write the zero-cost procedure requirements into REQUIREMENTS.md as proposals: tare in pose and temperature, a pad-normal cell, the ≥ 4 kSPS / ≤ 1 ms force path, an overload stop above 7.5 N, and a dither fade of at least 0.5 s.

