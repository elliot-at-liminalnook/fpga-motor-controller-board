# Adversarial testing and observability (Investigator 7)

**Status: final for this study (started 16:28 EST, 2026-12-16; last update 18:30).**
Every number is labelled: *calc* (hand calculation), *sim* (simulation in the
frozen single-finger C++ bench), *pub* (published measurement or datasheet,
cited), *price* (source price, cited). There is no physical measurement of any
design here. Code: `revc/force/affordable/team/adversary/`. Raw outputs:
`revc/out/affordable/team/adversary/` (`summary.jsonl` has one line per run).

## Headline

**In the frozen bench, a cheap finger now passes every protocol floor on
unseen devices and survives most of my attacks, provided its controller
predicts object relaxation and its dither keeps a margin over gear
friction.** The configuration: an N20 10:1 gearmotor with a 10:1 printed
capstan and a motor-shaft encoder, a dither of 3–4 N at the contact (about
1–1.35× the gear's static friction band), a small bridge load cell at the
tip with a free-air tare, and `learn`'s relaxation predictor in the force law
(it fits an exponential to the controller's own commanded motion just after
a steady request and feeds it forward). On 96 transfer devices it keeps
98.6% of the reference's successes (95% interval 97.2–99.7%, resampling
whole devices); One gram 94%, Squeeze 97.5%, the other four families 100%
(sim). `econ` prices the hardware at about $140–159 installed (calc,
allowances), inside the $150 tier only with a cheap dead-weight station.

With `econ`'s priced mechanics instead of the reference cable (a linear
2 kN/m catalogue spring and a 60 N/m metal flexure hinge, `mech`'s values)
it does better still: 99.8% [99.5, 100] on 96 transfer devices; One gram
73 completions against the reference's 50, Squeeze 88 against 81, Fragile
95 of 96 (Attack 0d).

What it survives (sim, 48 transfer devices unless noted): hinge friction
4 mN (97.2%), force latency 5 ms (94.0%), force noise ×3 (97.0%), cell
hysteresis ±0.3 gf (97.5%), wear ×1.35 + hinge 4 mN with a 4 N dither
(95.5%, One gram 80%), pushes and fake relaxation ramps during its fit
window (16 development devices, no loss). What breaks it: gear wear ×1.35
with the 3 N dither (93.9% overall but One gram 68%, below the 75% floor),
wear ×2 even with a 4 N dither (82.2%), a stored zero off by 0.3–0.6 gf
(Squeeze, Touch collapse), objects more than about 2 mm beyond the
expected gap (Fragile 2 of 8 at 2.5 mm; tested on the creep-term version,
the near-contact speed cap is shared), and anything the bench does not model (below).

How the three One-gram fixes compare under the same attacks (sim):

| Attack (48 transfer devices) | relax predictor | gated creep | ungated creep | no fix |
|---|---|---|---|---|
| 4 N dither, nominal (96 devices) | 98.3% [96.7, 99.5], OG 92% | — | 97.1%, OG 86% | — |
| 4 N dither + hinge 4 mN on **both** designs | 96.1%, OG 86% (reference only 14 of 48 One-gram successes; candidate 30) | — | — | — |
| nominal (96 devices) | 98.6%, OG 94% | 97.2%, OG 88% (48) | 96.1%, OG 80% | 93.9%, OG 66% |
| gear wear ×1.35, 3 N dither | 93.9%, OG 68% | 91.9%, OG 56% | 85.9%, OG 20% | 91.9%, OG 56% |
| hinge 4 mN | 97.2%, OG 92% | 96.1%, OG 88% | 87.4%, OG 36% | 93.2%, OG 68% |
| force latency 5 ms | 94.0%, OG 92% | 92.6%, OG 88% | 81.6%, OG 24% | — |
| 4 N dither + wear ×1.35 + hinge 4 mN | 95.5%, OG 80% | 94.4%, OG 76% | 85.1%, OG 20% | — |
| 4 N dither + wear ×1.35 | 97.9%, OG 92% | — | 95.9%, OG 80% | — |
| 4 N dither + wear ×1.5 | 97.5%, OG 92% | — | — | — |
| 4 N dither + wear ×1.5 + hinge 4 mN | 91.8%, OG 60% | — | — | — |
| 4 N dither + wear ×2 | 82.2%, OG 24% | — | — | — |

(OG = One gram retention. "Gated creep" is `control`'s fix of 17:44, which
integrates only while the commanded motion is steady and one-way.)

Caveats that decide whether this is real:

- **Transfer is no longer clean for these choices.** I compared three
  controller variants and two dither sizes on transfer devices. Nothing was
  tuned on transfer, but picking the best of several on it is selection.
  The `choice` population must confirm the frozen pick.
- **Maintenance is part of the design.** Measure the gear band at power-up
  (breakaway test, `calib`), keep the dither ≥1.3× the band, use a flexure
  or lightly loaded hinge. With wear ×1.35 and re-identification plus
  re-sizing, One gram returns to 88% (ungated creep; not rerun for relax).
- **The bench is kind**: ideal tip-cell location, reference cable and face,
  no dither wear or brush noise, no thermal drift of the cell zero, rigid
  load bar (`sensing`), three relaxing materials out of eight. All numbers
  are simulation; we have no physical measurement of any of this.
- Families 6–9 (two-finger handling) are not in this bench; `manip` reports
  the leader fails Put-down (9) without a placement observable.

**Without a relaxation fix no cheap design passes One gram.** The same
hardware scores 93.9% [91.7, 96.1] with One gram 66%; the GM2804 bench
finger 92.2% [89.8, 94.6] with One gram 58% (sim, 96 transfer devices).
Both lose every relaxing "delayed" object; removing cogging or sensor noise
does not help.

**The motor hardly matters once a good tip force sensor closes the loop; the
sensor and its calibration decide everything.** GM2804 outcomes did not
change for a hot motor, mis-calibrated motor constants, or the reference
population's friction spread (sim, 48 of 48 outcomes identical). Realistic
sensor errors remove whole families: zero offset above 0.5 gram-force (gf),
gain error of 2–3%, hysteresis of ±0.4–0.5 gf, creep of 1% (sim, matching
hand calculations). Without a force sensor, motor current and encoder cannot
separate states whose contact force differs by 9–16 gf (sim twin and calc),
far beyond the 0.5 gf touch tolerance.

What this means for the price question:

1. **Minimum force sensor** (sim thresholds on the bench): gain error ≤1.5%
   after a per-unit station step, hysteresis ≤±0.3 gf, creep ≤0.3% of
   load, zero removed by a free-air tare before each approach (free; removes
   even a 10 gf offset), noise up to 3× the bench is harmless. Latency up to
   5 ms is harmless for the gm28 plain law, but on the leader it costs
   Squeeze (80.5% with the predictor) and with the ungated creep term it
   must stay near 1 ms. A Phidgets-class 780 g bridge cell meets it on paper (390 mg
   maximum hysteresis, pub) with about 1.5× margin. An FSR cannot (0.2 N
   lower sensing limit, ±6% part-to-part, pub). Magnetic skins miss by 8–30×
   as force sensors.
2. **Joint-torque sensing (motor current, cable tension, hinge flexure,
   spring deflection) cannot replace a tip cell**: contact location along
   the finger is unobservable to it, and a 1 mm shift is a 2.9% gain error
   that removes One gram, Hold, Squeeze and Track (sim). A location estimate
   within 0.5 mm repairs it in simulation; published skins report about
   1–4 mm.
3. **Hall-on-spring sensors** work in the bench only with magnet temperature
   compensation: uncompensated, 10 K costs 3 points and 20 K collapses four
   families (sim). Two MLX90393 Hall sensors instead of the load cell cost
   Squeeze 70.7% on the N20 design (sim).
4. **Geared designs need maintenance**: with the plain law and 3 N dither,
   friction ×1.5 from wear drops One gram 68% → 12%; re-identifying friction
   and re-sizing the dither restores it (sim). With the predictor and a
   4 N dither the leader tolerates ×1.5 alone but not ×2, nor ×1.5 plus 4 mN
   hinge friction (sim, calc: band/dither ratio). The geared One-gram results also depend
   on unmeasured gear presliding (`simaudit`, `motors`).
5. **Dither** (FIT0483, shaped controller): 4 of 5 on hand-picked
   development devices, 4 of 9 on unseen devices (sim).
6. **Speed cliff**: the cheap controller's 9 mm/s near-contact cap makes
   Fragile fail just outside the protocol gap range (pass at 1.7 mm, fail at
   2.0 mm; 0 of 8 at 3.5 mm while the reference passes 8 of 8; sim).
7. **Interface hazard**: the final evaluator hands candidates the full
   `Case` with hidden truth. `honesty.py` is a tested tripwire for that.

## Observability summary: ambiguities and the cheapest measurement that resolves each

"Shown" means demonstrated in the bench; "calc" means argued by calculation
only.

| Physically distinct states the sensors cannot separate | Size of the hidden force difference | Cheapest resolving measurement or change | Evidence |
|---|---|---|---|
| Sensorless: same current, friction stuck at either edge of its band | 2·Fc = 16 gf (GM2804); 12.5 gf realised in lumped model | Any tip force sensor | calc + independent model; `sensing`, `learn` 16–19 gf and 0.094 N RMS |
| Sensorless: hot motor (kt −7%) vs cold motor, same current and encoder | 8.6–10.3 gf at 1 N (≈7–9% of load) | Tip force sensor; winding thermometer reduces but magnet lags | **shown** (twin A) |
| Force-sensor zero error vs true force change, in contact | any size up to ≈3–8 gf hidden from motor signals | Free-air tare before each approach (no hardware) | **shown**: tare removes 10 gf |
| Force-sensor gain error vs true force | 1 N·Δβ (2–3% fails) | Station step against a reference (gain only); self-test push vs motor model catches swapped files (`calib`) | **shown** gain sweep; `calib` 92.1% with station gain |
| Contact location along the finger vs force magnitude (joint-torque sensing) | 2.9% of force per mm | Location-insensitive tip cell, or location estimate within 0.5 mm | **shown** (Attack 8) |
| Sensor creep/hysteresis vs real force relaxation of the object | creep fraction × prior load (1% × 4 N = 4 gf) | Elastic (metal) sensing element: creep < 0.3%, hysteresis < ±0.3 gf | **shown** sweep; FSR fails by pub spec |
| Magnet temperature vs force (Hall on spring) | 0.12%/K of force | On-chip thermometer + per-unit tempco, or two-axis field ratio | **shown** as gain drift; fix calc only |
| Gear wear vs nominal friction (geared + dither) | One gram 68% → 12% | Free-air friction re-identification on the robot + dither re-size | **shown** (wear repair restores 93.5%) |
| Object relaxation (delayed) vs controller drift | 0.31–0.52 gf step error | Not a sensing gap: the reference resolves it with the same signals; a controller change is needed | **shown** (Attack 0) |

## Terms

- **Retention**: per protocol, the fraction of the reference's successful
  cases that the alternative also completes, averaged over families.
- **gf (gram-force)**: 0.00980665 N. Touch asks for 1 gf ± 0.5 gf.
- **Tare**: reading the force sensor while the finger is known to be clear of
  any object, and subtracting that reading afterwards.
- **Hysteresis**: the sensor reads differently at the same force depending on
  whether force was rising or falling.
- **Creep**: the sensor reading keeps changing under a constant force.
- **Observability twin**: two physically different states (different true
  contact force) whose available sensor signals agree within noise. If such a
  pair exists, no estimator, learned or not, can tell them apart.

## Attack 0: 48 unseen devices resolve One gram, and it fails

Chunks of 16 transfer devices (indices withheld), combined with
`combine.py`; bootstrap resamples whole devices (2000 draws). Sim.

| Design | Reference successes (1,2,3,4,5,10) | Design successes | Retention [95% CI] | One gram | Squeeze |
|---|---|---|---:|---:|---:|
| GM2804 mode 4, bench sensor | 48, 48, 25, 48, 41, 48 | 48, 48, 20, 48, 38, 48 | 91.5% [87.9, 94.9] | **56%** | 92.7% |
| GM2804 mode 4, Phidgets-like sensor + tare | same | 48, 48, 19, 48, 39, 48 | 91.2% [87.7, 94.6] | **52%** | 95.1% |

The design has 20 One-gram successes in total but only 14 coincide with the
reference's 25; protocol retention counts the 14. Under the protocol this is
not a 90% match: One gram is below 75% on a resolved family and the mean's
lower bound is below 90%.

**Where One gram is lost (11 cases):** all 6 "delayed" objects (cheap step
error 0.31–0.52 gf against the 0.25 gf limit; reference 0.01–0.03 gf;
absolute error fine; ripple 0.8–2.1 gf); wu_a and wu_b (invalid: travel or
trip); hard and thin (ripple above 2 gf); index (0.273 gf, marginal).
Development device 2 is "delayed" and shows the same split; a regression
test pins it. GM2804 is direct drive, so the cause is the mode-4 force law
on a relaxing surface, not gear friction.

**A quick retune does not close it (sim, 4 train-population "delayed"
devices, One gram only):** force-correction rate omega 78 (base) / 120 / 160
/ 220 per second gives 0 / 1 / 1 / 2 passes; median step error falls from
0.38 to 0.19 gf but ripple rises to 2.1–2.5 gf on the failures (limit 2 gf).
omega 50, a faster rate_hz or a higher filter corner do nothing. The
reference controller handles these objects; the gap belongs to `control`.

*Is the ripple from cogging or sensor noise?* No (sim, same 4 devices):
cogging off 0 of 4; cogging off with omega 220, 1 of 4; sensor noise off
with omega 220, 2 of 4; both off with omega 220, 2 of 4, ripple still
2.6–2.9 gf on the failures; omega 300 goes unstable on one device (27 gf).
The trade between step tracking and ripple on a relaxing surface is in the
mode-4 law itself.

**Assembled cheaper designs on the same 48 devices (sim).** The drive
"n20_10x10" is the `motors` model of an N20 10:1 gearmotor driving a 10:1
printed capstan with an MT6701 encoder on the motor shaft, rigid stick (no
presliding inherited from the reference gear), dither 3 N chosen by
`motors` on the tune population. It approximates `econ`'s n20_capstan
designs (about $160 full boundary; econ 17:01).

| Design | Successes (1,2,3,4,5,10) | Retention [95% CI] | Below 75% |
|---|---|---:|---|
| N20 capstan, bench bridge | 48, 48, 24, 48, 38, 48 | 93.5% [89.9, 96.7] | One gram 68% |
| **N20 capstan, Phidgets-like cell + tare** | 48, 48, 24, 48, 39, 48 | **93.9% [90.4, 97.1]** | One gram 68% |
| N20 capstan, two MLX90393 Hall (sensing rig) + tare | 48, 47, 24, 48, 29, 48 | 89.4% [85.7, 92.9] | One gram 68%, Squeeze 70.7% |
| N20 capstan + cell, **96 devices** (ref 96, 96, 50, 96, 81, 96) | 96, 96, 48, 96, 79, 96 | **93.9% [91.7, 96.1]** | One gram 66% |
| GM2804 bench finger, **96 devices** | 96, 96, 42, 96, 77, 96 | 92.2% [89.8, 94.6] | One gram 58% |
| N20 capstan + cell, unit friction spread (dry ×0.79–1.28 etc.), nameplate constants | 48, 48, 24, 48, 39, 48 | 93.9% [90.4, 97.1] | One gram 68% |
| N20 capstan + cell, friction ×1.25, old constants | 48, 48, 24, 48, 39, 48 | 93.9% [90.4, 97.1] | One gram 68% |
| N20 capstan + cell, friction ×1.35, old constants | 48, 48, 18, 48, 39, 48 | 91.9% [88.3, 95.1] | One gram 56% |
| N20 capstan + cell, friction ×1.25 and 4 mN hinge (candidate only) | 48, 46, 16, 48, 39, 48 | 90.5% [86.6, 94.1] | One gram 52% |
| N20 capstan + cell, friction ×1.5 (wear), old constants | 48, 48, 3, 48, 38, 48 | 84.1% [81.7, 86.8] | One gram 12% |
| Same wear, friction re-identified and dither ×1.5 | 48, 47, 24, 48, 39, 48 | 93.5% [90.0, 96.8] | One gram 68% |

Wear cliff: One gram holds at friction ×1.25 and collapses between ×1.35
and ×1.5. Calc: `motors` gives this drive a 3.1 N static band at 4.5 N
against a 3 N dither, so ×1.35 puts the band at 4.2 N, 1.4× the dither. A
maintenance rule "re-identify friction and re-size dither before the band
grows 25%" follows. Small impairments compound: ×1.25 wear plus 4 mN hinge
friction, each harmless or nearly so alone, drops One gram to 52%.

The N20 capstan with a small load cell is the best cheap configuration I
found: its mean and lower bound exceed 90%, and it fails only the One-gram
floor, on the same relaxing objects as GM2804. It needs scheduled friction
re-identification and dither re-sizing as the gear wears. Not modelled:
the reference cable and face it still uses, the Hall spring's travel,
temperature, contact location, the cell's overload, families 6–9.

**Output-hinge friction, the reference's hidden advantage (sim, 48
transfer devices).** The bench gives every design a frictionless output
hinge (`mech` 17:01). With 4 mN of Coulomb friction at the pad on the
candidate only (about what loaded ball bearings give, `mech` calc) the N20
capstan design keeps 93.2% (Fragile 46 of 48); at 14 mN 91.2% with One gram
52%. With the same 4 mN on **both** sides, the reference's One-gram
successes fall from 25 to 14 (now unresolved) while the candidate still
completes 24; protocol retention reads 89.0% [84.3, 93.8] with One gram 43%
only because the two success sets differ. The dither that the cheap design
needs for its gears also dissolves the hinge dead band. Retention
conditioned on the reference's successes cannot show a candidate doing
better in absolute terms; report unconditioned success too (PROTOCOL.md
already asks for it).

**The N20-class geared design without a capstan (sim, same 48 devices):**
HPCB (Pololu N20-size) mode 4 with dither: 88.9% [84.3, 93.0], One gram 52%,
Squeeze 85.4%, Fragile 95.8%.

**Wear (sim, 8 development devices; plant Coulomb and load friction ×K,
controller unchanged).** HPCB + dither: ×1.5 gives One gram 2 of 4 and Track
7 of 8 (89.6%); ×2 gives One gram 0 and Track 0 (66.7%). Re-identifying the
friction constants after wear restores Track to 8 of 8 but One gram stays at
2 of 4, because the dither amplitude was sized to the new-gear friction
band. GM2804 ×2: One gram 2 of 4. Calc: friction growth is observable on the
robot (current at constant free-air speed), so re-identification needs no
station, but it must be scheduled and the dither re-sized; its time belongs
in the maintenance price.

**Transfer check of `wild`'s macro-mini trim (sim, 48 transfer devices,
wild's bench copy and frozen variants used read-only).** FIT0483 with a
gearless trim actuator: 90.2% [85.7, 94.2], One gram 60%, Squeeze 85.4%.
The same bench with dither instead: 89.9% [85.8, 93.9], One gram 56%. With
plant gear friction ×3: trim 71.3% [66.0, 76.5] (Track 77%, Squeeze 39%, One
gram 20%) against dither 57.6% (Track 0%, One gram 0%). Wild's robustness
claim reproduces on unseen devices; at nominal friction the trim is no
better than dither and neither passes One gram.

**Evaluation hazard found on the way.** My first trim chunk returned 0 of 16
in every family: `wild` rebuilt its simulator mid-run, every call raised,
and `common.scorecard` silently scored the exceptions as task failures. A
rerun was clean. `attack.strict_scorecard` now counts exceptions separately
(tested with a planted invalid rig). The final evaluation should do the same
and pin simulator build hashes for every candidate.

## Attack 0b: the leader with `control`'s creep term

`control` (17:29) added a second integrator to the mode-4 force law that
engages only on a steady force request; it was chosen on the tune
population. I ran it on transfer devices with the leader hardware, in
`control`'s bench copy (read-only import), logging the simulator build hash
and counting exceptions. `honesty.py` finds no hidden-truth reads in the
maker (`creep.candidate`); only the measured tare depends on the plant, as it
should.

| Variant (sim, transfer) | Devices | Retention [95% interval] | One gram | Squeeze |
|---|---:|---|---:|---:|
| creep term, 3 N dither | 96 | 96.1% [94.0, 97.9] | 80% | 96.3% |
| + gain error +1% | 48 | 96.5% | 84% | 95.1% |
| + hysteresis ±0.3 gf | 48 | 95.5% | 80% | 92.7% |
| + motor 10 K warmer | 48 | 95.9% | 80% | 95.1% |
| + gear friction ×1.35, law not re-identified | 48 | 85.9% | 20% | 95.1% |
| + hinge 4 mN | 48 | 87.4% | 36% | 92.7% |
| + friction ×1.35, re-identified, dither ×1.35 | 48 | 96.8% | 88% | 95.1% |
| creep term, dither ×1.35 (4.05 N) | 96 | 97.1% [95.2, 98.7] | 86% | 96.3% |
| dither ×1.35 + friction ×1.35, not re-identified | 48 | 95.9% | 80% | 95.1% |
| dither ×1.35 + hinge 4 mN | 48 | 96.1% | 88% | 92.7% |
| dither ×1.35 + friction ×1.35 + hinge 4 mN | 48 | 85.1% [82.1, 88.3] | 20% | 92.7% |
| dither ×1.35, development devices 0–47 | 48 | 98.4% [96.2, 100] | 95.5% (22 ref, unresolved) | 94.7% |

Friction constants mis-identified by ±10% in the law, with the plant
nominal, changed nothing (16 devices). What matters is whether the dither
exceeds the plant's real stick band. Calc: the `motors` band of 3.1 N at
4.5 N load ×1.2 = 3.7 N exceeds a 3 N dither; 4.05 N covers it. With
×1.35 wear plus hinge friction reflected through the capstan, the band
passes 4.05 N again. Regression test `CreepTermWearCliff` (dev device 3)
pins the cliff.

**Late force readings.** With the creep term (3 N dither), an added 5 ms
sensor latency drops 48 transfer devices to 81.6%, One gram 24%, Squeeze
78%. On 16 devices 1 ms keeps One gram 8 of 9 and 2 ms 7 of 9. Without the
creep term 5 ms costs this hardware one One-gram case; the gm28 bench lost
nothing. So the creep law sets a force-path latency budget of about 1 ms
(ADC group delay, filtering, transport). No hand calculation: the mechanism
(phase lag in the second integrator's loop) is a hypothesis, not checked.
Regression test `CreepTermLatency`.

**Unexpected gaps** (8 development devices, Fragile): the leader passes 8 of
8 at 1.7 mm, 7 at 2.0 mm, 2 at 2.5 mm, 0 at 3.5 mm; the reference passes
8 of 8 at every gap. Same cause as Attack 5 (near-contact speed cap).

Two simulator rebuilds by `control` (17:34, 17:36) and one later happened
while I ran; one chunk raised 96 exceptions and was rerun. Runs before and
after the rebuild gave identical counts on the same devices
(`creep_builds.txt`).

## Attack 0c: the relaxation predictor and the gated creep term

`learn` (17:49) and `control` (17:44) each posted a replacement for the
ungated creep term. I ran both on the same transfer devices through
`creep.py` (prefix `r_` for `learn`'s predictor in its bench copy, build
203eabbf; `g_` for the gate in `control`'s copy, build 590fea37). The learn
copy with the predictor off is bit-identical to the frozen bench on the two
jobs I compared; `honesty.py` finds no hidden reads in either maker. The
predictor's C++ (team/learn/sim/motion.inc, `relax_ff`) uses only the force
request, the opening flag, elapsed time and the controller's own commanded
motion. Results are in the headline table, plus (48 transfer devices,
predictor): force noise ×3 97.0%, hysteresis ±0.3 gf 97.5%, 4 N dither
97.9%.

**Unexpected contact in the fit window** (`disturb.py`, 16 development
devices, One gram, identical frames for every design). An external push
on the finger of ±0.05 or ±0.2 N for 50 ms, or a ramp of ±0.02 or ±0.05 N
over 0.15 s that imitates relaxation, starting 0.08 s after the request
settles. Undisturbed passes: reference 7, plain 8, predictor 9, gated 9.
Disturbed: predictor 8–9, gated 6–9 (worst at −0.2 N), reference 6–8, plain
8. The force loop absorbs the push (a 0.05 N push moves the contact force
by at most 3.8 mN), so the fit is not fooled at these sizes. Not covered:
pushes during the ±1 gf window itself, objects that relax non-exponentially
or start relaxing late, and real external loads larger than the bench's
force limit.

**Stale or wrong zero on the recommended spec** (`_tareerr`, 16 transfer
devices, predictor + 4 N dither). Stored zero off by 0.3 gf: Squeeze 7 of
13 reference successes; 0.6 gf either sign: Touch 0–1 of 16 and Squeeze 0.
Calc: with the zero temperature coefficient `calib` read from the Phidgets
product page (39 mg/°C, unverified), 0.3 gf is 7.7 K of cell temperature
change between tare and use, and `sensing` reports 1 gf per gram of moving
mass on the sensing side if the pose changes. The free-air tare must be
taken in the pose of use, immediately before each approach, with the cell
thermally isolated from the motor. This is the same cliff as the gm28 bias
sweep (Attack 2); the relaxation predictor does not change it.

## Attack 0d: the priced mechanics with the relaxation predictor

`econ` priced the leader with a linear catalogue series spring and a
crossed-strip flexure output pivot instead of the reference cable
(`econ.priced_sim.assembled`, read-only); `mech` recommends a 2 kN/m spring
and a metal flexure of 60 N/m or less. `priced.py` runs these with the
predictor on the same 48 transfer devices (learn build 203eabbf).

| Priced mechanics (sim, 48 transfer devices) | Retention [95% interval] | Weakest family |
|---|---|---|
| econ as priced: 2.6 kN/m spring, 150 N/m pivot, 3 N dither | 97.5% [95.5, 99.0] | Fragile 89.6% |
| 2 kN/m spring, 60 N/m pivot, 4.05 N dither | **99.7% [99.0, 100]**; 96 devices 99.8% [99.5, 100] | Fragile 97.9% (96: 99.0%); One gram 36 vs reference 25 (96: 73 vs 50) |
| same, gear friction ×1.35 | 96.1% | Fragile 81% |
| same, gear friction ×1.5 | 95.8% | Fragile 79% |
| same, gear friction ×2 | 79.0% | One gram 24%, Track 73% |
| same, force latency 5 ms | 95.4% | Fragile 81% |

With the linear spring the cheap finger completes One gram and Squeeze
more often than the reference in absolute terms. Under wear and latency the
weak family moves from One gram to Fragile (first-contact peak force on hard
objects): regression test `PricedMechanicsFragileWear` (dev device 5, peak
0.112 N new, 0.118 N at ×1.5). There is no hand model of that overshoot.
`mech` reports the linear-spring gain but cannot yet explain its mechanism.

## Attack 1: the cheap-motor bench result (gm28, mode 4)

What the bench actually varies. `prototype.configuration()` overrides every
motor field of the device (`dry`, `viscous`, `kt`, `r`, `per_load`, `sliding`,
`stribeck`, `inertia`) with nameplate constants and gives the controller those
same constants (`coulomb = dry`, `drag = viscous`). All cheap devices therefore
have an identical, perfectly known motor. Only the object, gap, cable and face
vary. The sensor keeps zero offset 0, gain 1, no hysteresis, no creep and
0.00104 N noise per 4 kHz sample.

| Challenge (sim, 8 development devices, families 1,2,3,4,5,10) | Successes per family | Retention |
|---|---|---:|
| Reference ($805.02) | 8, 8, 4, 8, 6, 8 | — |
| Cheap baseline (reproduced) | 8, 8, 4, 8, 6, 8 | 95.8% |
| Motor spread: plant friction, kt, R, inertia scaled by each device's ratio to the reference population mean (dry ×0.79–1.28, viscous ×0.14–1.46); law nominal | 8, 8, 4, 8, 6, 8 | unchanged |
| Same spread, law given each unit's true constants (ideal calibration station) | 8, 8, 4, 8, 6, 8 | unchanged |
| Hot motor: R ×1.30, kt ×0.93, law nominal | 8, 8, 4, 8, 6, 8 | unchanged |
| **Transfer population, 16 unseen devices** (reference: 16,16,9,16,14,16) | 16, 16, 7, 16, 12, 16 | **92.1%**; One gram 66.7%, Squeeze 85.7% |

*Hot-motor numbers*: copper resistance rises about 0.39%/K, so +30% R is about
76 K of winding temperature rise (calc, standard copper coefficient); a
sintered NdFeB magnet loses 0.08–0.12%/K of remanence (pub,
[Arnold Magnetics catalogue](https://www.arnoldmagnetics.com/wp-content/uploads/2017/10/Catalog-151021.pdf),
[e-magnets UK](https://e-magnetsuk.com/?p=16120)), so -7% kt is a plausible
76 K figure. The GM2804's own magnet grade is unverified.

*Why the motor does not matter (calc):* the outer loop integrates force error
measured at the tip. At steady state the integral absorbs any constant error in
kt, friction or resistance; only transients see them. Independent sweeps by
`motors` (16:40) and `mech` agree: friction up to 9 N contact-referred still
passes families 1,2,4,5,10 because the force is sensed after the gearbox.

*Does not cover*: families 6-9; time-varying friction within a trial; real
sensor mounting; 16 transfer devices is far below the 128 the protocol needs.

## Attack 2: sensor impairments a cheap force sensor would add

One rig field at a time on the cheap profile, 8 development devices. Baseline
successes are 8, 8, 4, 8, 6, 8 (families 1, 2, 3, 4, 5, 10).

| Impairment (sim) | 1 Touch | 2 Fragile | 3 One gram | 4 Hold | 5 Squeeze | 10 Track | Hand calc |
|---|---:|---:|---:|---:|---:|---:|---|
| zero +0.3 gf | 8 | 8 | 4 | 8 | 6 | 8 | true force off by 0.3 gf < 0.5 gf limit |
| zero +0.6 gf | **0** | 8 | 3 | 8 | **0** | 8 | 0.6 gf > 0.5 gf limit |
| zero −0.6 gf | **0** | 8 | 4 | 8 | **0** | 8 | same |
| zero +2 gf | 0 | **0** | 4 | 5 | 0 | 8 | 0.0196 N vs 0.01 N fragile limit |
| zero +10 gf | 0 | 0 | 4 | **0** | 0 | **0** | |
| zero +0.6 gf, **then 60 ms free-air tare** | 8 | 8 | 4 | 8 | 6 | 8 | tare removes offset |
| zero +10 gf, **then tare** | 8 | 8 | 4 | 8 | 6 | 8 | |
| gain 0.99 | 8 | 8 | 4 | 8 | 6 | 8 | 1 N: 0.010 N mean error |
| gain 1.01 / 1.015 | 8 / 8 | 8 / 8 | 3 / 4 | 8 / 8 | 6 / 5 | 8 / 8 | |
| gain 0.98 | 8 | 8 | 4 | **3** | **2** | 7 | 1 N·(1/0.98−1) = 0.0204 N > 0.02 N |
| gain 1.03 | 8 | 8 | **0** | **0** | **0** | **0** | −0.029 N at 1 N; −0.131 N at 4.5 N |
| gain 1.10 | 8 | 5 | 0 | 0 | 0 | 0 | |
| noise ×3 (0.0031 N per sample) | 8 | 8 | 3 | 8 | 6 | 8 | |
| noise ×10 | 7 | 8 | 2 | 8 | 4 | 8 | |
| noise ×30 | 2 | 5 | 0 | 8 | 1 | 8 | |
| hysteresis ±0.2 gf (memory 0.002) | 8 | 8 | 3 | 8 | 6 | 8 | band = memory N |
| hysteresis ±0.5 gf (0.005) | 8 | 8 | 3 | 8 | **0** | 8 | gentle hold after 4 N off by 0.5 gf = limit |
| hysteresis ±1 gf (0.01) | 8 | 5 | 3 | 8 | 0 | 8 | |
| hysteresis ±3 gf (0.03) | 8 | 0 | 0 | 0 | 0 | 8 | |
| creep 0.1% / 0.3% (τ 0.35 s) | 8 / 8 | 8 / 8 | 3 / 3 | 8 / 8 | 6 / 6 | 8 / 8 | |
| creep 1% | 8 | 8 | **0** | 8 | **0** | 8 | ≈1% of 4 N = 4 gf after squeeze |
| creep 3% / 10% | 8 | 8 | 0 | 8 | 0 | 8 | |
| latency 1 ms / 5 ms | 8 | 8 | 3 | 8 | 6 | 8 | |
| nonlinearity 0.02 / 0.1 N at full scale | 8 | 8 | 4 / 3 | 8 | 6 | 8 | |

**Take-away.** Converter speed, latency and moderate noise are cheap to meet
(the `sensing` investigator independently found output rates down to 400 Hz
cost nothing). Offset is free to fix with a tare. Gain, hysteresis and creep
are the expensive specifications: they need a strain-gauge-class or similarly
elastic, low-loss sensing element and a calibration station that applies known
loads. They are exactly what cheap polymer sensors lack.

**Published check against cheap sensors.** The Interlink FSR 400 product page
specifies "Force Sensing from 0.2 N to 20 N", "Force Repeatability Part to Part
±6% (single batch)" and "Long Term Drift at 1kg for 35 days < 5% log10(time)"
(pub, [Interlink, read 2026-12-16](https://www.interlinkelectronics.com/fsr-400-series)).
Older FSR 400 datasheets list about +10% hysteresis (pub, via search; revision
not confirmed). Calc: the touch target 0.0098 N is 20× below its sensing
range; ±6% gain spread is 4× the 1.5% requirement unless individually
calibrated; 10% hysteresis at 4 N is 40 gf against a 0.2 gf requirement.
**An FSR cannot be the force sensor for families 1-5 or 10.** It may still
serve as a contact switch or slip cue.

*Does not cover*: combined impairments; temperature drift of offset during a
trial (the tare assumes the offset is constant for one approach); sensors
whose creep has a time constant other than the bench's fixed 0.35 s.

## Attack 3: sensorless force is unobservable (observability twins)

**Twin A (sim, frozen bench, Hold at 1 N).** Device X: cold motor, perfect
sensor. Device X′: the same device with a hot motor (R ×1.3, kt ×0.93, hidden
from the controller), a sensor zero error chosen so that the mean phase
current matches X, and the object gap moved so the motor encoder plateau
matches X. Result on 4 development devices:

| Material | true force difference | mean current difference | current ripple (sd) | encoder difference | gap shift |
|---|---:|---:|---:|---:|---:|
| wu_a | 8.96 gf | 0.016 mA | 15.0 mA | 0.006 µm | 172 µm |
| wu_b | 10.31 gf | 0.018 mA | 17.3 mA | 0.009 µm | 164 µm |
| delayed | 10.16 gf | 0.078 mA | 15.9 mA | 0.004 µm | 136 µm |
| index | 8.56 gf | 0.029 mA | 15.7 mA | 0.012 µm | 123 µm |

One encoder count is 1.46 µm at the tip. So the motor-side signals of the two
states are identical within resolution and noise while the true contact force
differs by 8.6–10.3 gf. Calc: equal current with kt 7% lower gives
ΔF = 0.07 · k_i · i_mean = 0.07 × 11.32 N/A × 94.3 mA = 7.6 gf for wu_a; the
simulation gives 8.96 gf, 18% more. Diagnosis (sim, device 0, all at
1 N true force): kt ×0.93 alone raises the mean current by 7.95% (calc
1/0.93 − 1 = 7.53%); R ×1.3 alone adds 0.51%; both together 8.56%. So
about half the gap is the hot winding resistance acting through the current
loop, and 0.4 points remain unexplained. The test tolerance is 30%.

*Meaning.* A hot-motor-vs-cold-motor ambiguity of about 7% of the load is
invisible to current and encoder. A sensorless finger at 1 N has at least
±7 gf error from temperature alone (Hold allows ±2 gf mean); at 4 N it is
±28 gf (Squeeze allows ±8 gf). Measuring winding temperature or resistance
would reduce it, but the magnet temperature is what changes kt, and it lags
the winding.

The same construction with a ±5 gf sensor zero error and no temperature change
matched the encoder exactly but left a 3.9–4.5 mA mean current difference
(0.86 mA per gf). With known, stable friction that is detectable in an 800 ms
average; unit-to-unit kt spread of 3% (2.8 mA) or a temperature change hides
it. So a monitor using motor current can flag a force-sensor zero drift only
above roughly 3–8 gf.

**Twin B (calc plus independent lumped model, not the bench).** With no
force sensor, a motor at rest with Coulomb friction Fc supports any contact
force in [k_i·i − Fc, k_i·i + Fc]. For the GM2804 nameplate Fc = 0.079 N at
the tip, the band is 2·Fc = 16.2 gf. In the lumped model (mass 0.218 kg,
series spring 600 N/m, object 20 kN/m) a slow ramp up to 0.12 A and a ramp up
to 0.24 A then back down to 0.12 A end at the same current with contact
forces 12.5 gf apart (77% of the band). The `sensing` investigator
independently found 16–19 gf RMS error from a fitted sensorless estimator.

**Cheapest resolving measurement.** A tip force sensor (Attack 2 spec) or a
second angle sensor across a calibrated series spring. The spring route
moves the spec onto the spring: its creep and hysteresis become the sensor's.

## Attack 4: dither (geared FIT0483, One gram only)

| Challenge (sim) | Passes | Median step error | Median ripple |
|---|---:|---:|---:|
| Original: development devices 2,3,4,5,7, phase i·0.53 | 4/5 | 0.083 gf | 0.631 gf |
| Phase fixed at 0 / at π | 4/5 / 4/5 | 0.076 / 0.078 | 0.600 / 0.629 |
| Hot motor (R ×1.3, kt ×0.93) | 4/5 | 0.083 | 0.527 |
| Reference-population motor spread | 4/5 | 0.093 | 0.597 |
| Dry friction ×1.2 / ×0.8 | 4/5 / 4/5 | 0.102 / 0.054 | 0.752 / 0.597 |
| **16 unseen transfer devices** | **5/16** (6 invalid: travel or trip) | 0.291 | 1.26 |
| — of the 9 where the reference passes | **4/9 (44%)** | | |

The dither survives phase, heat and friction on the five chosen devices but
not new devices. The five were chosen because they fit the travel budget, so
the claim was conditioned on the easy cases. `motors` (16:40) separately
found the same dither hurts GM2804 One gram (5/6 to 1–2/6).

## Attack 5: geared N20-class motors, a realistic small load cell, and material mix

All on the same 16 unseen transfer devices (reference successes 16, 16, 9,
16, 14, 16). "Phidgets-like" sensor: hysteresis ±0.195 gf (the Phidgets
load cell table lists 390 mg maximum hysteresis for the 780 g cell 3132_0;
pub, [Phidgets load cell guide](https://phidgets.com/?prodid=231), via search
summary, table not read directly), station gain residual +0.5% (assumption),
then free-air tare. Bench hysteresis model: ±memory newtons after a 0.1 N
reversal, so it reaches its full width faster than a real cell might.

| Design (sim, mode 4) | Successes per family | Retention | Families under 75% |
|---|---|---:|---|
| GM2804, bench sensor | 16, 16, 7, 16, 12, 16 | 92.1% | One gram 66.7% |
| GM2804, Phidgets-like sensor | 16, 16, 8, 16, 13, 16 | 93.3% | One gram 66.7% |
| FIT0483 geared, no dither | 16, 16, 0, 16, 12, 16 | 81.0% | One gram 0% |
| FIT0483, dither 112 mA 239 Hz | 16, 16, 7, 16, 12, 16 | 92.1% | One gram 66.7% |
| HPCB (N20-size Pololu) no dither | 16, 16, 0, 16, 12, 16 | 81.0% | One gram 0% |
| HPCB + dither | 16, 16, 7, 16, 12, 16 | 90.2% | One gram 55.6% |
| HPCB + dither + Phidgets-like sensor | 16, 16, 7, 16, 10, 16 | 87.8% | One gram 55.6%, Squeeze 71.4% |

The Phidgets-like sensor *gaining* a case on GM2804 shows the size of
chance at n = 16: one device moves a family by 6–11 points. All One-gram
comparisons are unresolved by protocol (fewer than 24 reference successes).

**Losses are not random.** For GM2804 every lost case is on wu_a, wu_b or
delayed (relaxing surfaces): Squeeze on wu_a twice, One gram on delayed twice
and wu_b once. The only gain is One gram on "hard". The same pattern holds for
the geared designs. Materials cycle with device index (8 materials), so 3/8
of any population are relaxing; a different material mix changes the score
systematically.

**Hysteresis threshold (sim, 8 development devices, Squeeze successes):**
±0.2 gf 6, ±0.3 gf 6, ±0.4 gf 4, ±0.5 gf 0 (baseline 6). The Phidgets 3132
maximum (±0.195 gf) sits at a margin of about 1.5× to the cliff.

**Overload (calc + pub).** The 780 g cell is 7.65 N full scale; families 6
and 7 allow 6–7.5 N squeeze per side, 78–98% of full scale. Phidgets warns
the 780 g cell has thin joints and may bend above 780 g (via search summary).
A mechanical overload stop is required for robustness; its cost is not yet in
any price.

## Attack 6: unexpected contact (object outside the gap range)

Gap replaced on the same 8 development devices (sim):

| Gap | Reference Touch / Fragile | Cheap Touch / Fragile |
|---:|---:|---:|
| 0.02 mm | 8 / 7 | 8 / 8 |
| 0.1 mm | 8 / 8 | 8 / 8 |
| 1.7 mm (range top) | 8 / 8 | 8 / 8 |
| 2.5 mm | 0 / 8 | 0 / 2 |
| 3.5 mm | 0 / 8 | 0 / 0 |

Device 1 first-contact times: cheap 161, 266, 312, 382, 453 ms at 1.0, 1.7,
2.0, 2.5, 3.0 mm (about 6.9 mm/s); reference 55–155 ms (about 20 mm/s).
Calc: mode 4 caps requested near-contact speed at 9 mm/s, so contact cannot
come before gap / 9 mm/s; the bench respects that bound. At the top of the
protocol range the cheap Fragile already settles at 420 ms of a 500 ms
deadline with 0.43 of 1.02 gf tail error. The speed cap exists because a
13 mm/s approach overshot the 0.15 N fragile limit (HOLD.md): heavy
reflected inertia trades reach for gentleness. "Accurate but too late" is
the failure mode here.

## Attack 7: information honesty of the candidate interface

`team/final/evaluate.py` scores functions `case -> Profile`. The `Case`
carries the object gap, material, plant `world`, seed and index. A
candidate can copy any of them into its controller and nothing would notice.
`honesty.py` wraps the case and records every read of a hidden field made
outside the simulator while the candidate builds its profile, and lists the
law/rig keys that change when only hidden plant truth changes. Results:
`common.cheap`, `common.reference` and the adversary's tare procedure are
clean; a planted `spring = case.world["series"]` and a planted
`seek = case.gap` are both caught (tests). A first version of my own tare
procedure was flagged for reading `case.gap` to build the free-air stimulus;
it now takes the stimulus from the simulator. *Does not cover*: leaks
through module globals, files, or a `Profile.world` the candidate itself
sets (for example `motors.drives.calibrate`, which is a declared ideal
station and must be labelled as such).

## Attack 8: contact location (joint-torque sensing)

A sensor that measures torque about the hinge reads F·L_contact/L. The rig
term `offcenter·offset_mm·f` with offcenter = 1/35 per mm reproduces that;
offcenter = 0 is a tip load cell that ignores load position. Sim, 8
development devices, families 1, 2, 3, 4, 5, 10 (baseline 8, 8, 4, 8, 6, 8):

| Sensor | Contact offset | Successes |
|---|---:|---|
| Tip cell | 0, ±1, ±3 mm | 8, 8, 4, 8, 6, 8 in every case |
| Joint torque | 0 mm | 8, 8, 4, 8, 6, 8 |
| Joint torque | ±1 mm | 8, 8, **0, 0, 0, 0** |
| Joint torque | ±3 mm | 8, 7–8, **0, 0, 0, 0** |
| Joint torque, rescaled by location estimate, error 0 / +0.5 / −0.5 mm (offset ±3 mm) | | 8, 8, 3–4, 8, 5–6, 8 |
| Same, estimate error 1.0 mm | | 8, 8, 0, 0, 0, 0 |

Calc: 1 mm gives 1 N/(1 + 1/35) − 1 N = −0.028 N against the 0.02 N Hold
limit (test checks within 15%). Requirement: contact location within about
0.5 mm (1.4% of the lever), or a location-insensitive tip cell.
[ReSkin](https://arxiv.org/pdf/2111.00071) reports about 1 mm spatial
resolution at 90% classification accuracy (pub, authors' evaluation); other
magnetic skins report 1.2–3.8 mm mean localization error (pub, via search
summary). A skin is not yet good enough for this correction. A plain
cantilever spring read by a Hall sensor is location-sensitive too (calc: for
load at a and readout at x_m ≤ a, deflection ∝ x_m²(3a − x_m), so
d ln δ/da = 3/(3a − x_m) = 15% per mm at a = x_m = 10 mm). It must be a
guided (parallelogram) flexure; `mech` (16:45) showed a folded double
parallelogram also cancels the side-load bias.

## Attack 9: the best cheap Hall sensor candidate

`sensing` (16:53) proposed two MLX90393 Hall sensors on a 5 N-span steel
spring with a hard stop at 92.5% on 24 development devices. I imported its
rig fields read-only and ran the 16 transfer devices with a free-air tare:

| Variant (sim) | Successes | Retention |
|---|---|---:|
| As proposed (gain 0.995, an assumed residual after Br compensation) | 16, 16, 6, 16, 12, 16 | 90.2% |
| Br uncompensated, 10 K after calibration (gain 0.983) | 16, 16, 5, 16, 11, 16 | 87.2% |
| Br uncompensated, 20 K (gain 0.971) | 16, 16, 0, 0, 0, 0 | 33.3% |

NdFeB remanence falls 0.08–0.12%/K (pub, see Attack 1). The TMAG5273
datasheet (SLYS045C, section 5.7, read 2026-12-16) also lists sensitivity
drift of ±5% typical over its temperature range, offset drift ±3 µT/°C
typical and Z-axis noise 11 µT rms at 32× averaging (pub). Offset drift is
handled by the tare; gain drift is not. A thermometer-based gain correction,
calibrated per unit at two temperatures, or a field-ratio readout (two
axes from the same magnet, whose ratio cancels Br) are the candidate fixes;
neither is demonstrated in this bench (the frozen controller has an offset
temperature term but no gain term). The datasheet was read from TI's site;
it is not stored in `docs/datasheets/` or logged in `board/datasheet-log.md`
because this investigator may not write outside its own paths
(integrator item).

## Attack 10: skin and slip claims

These are reviews of existing evidence, not new simulation.

- **Magnetic skin as the control sensor (fails by 8–30×).** SKINS.md reports
  14.98 gf RMS on new skin g with its five-press multiplier, 3.88 gf RMS in
  the 0–20 gf band, and 106.7 gf on the stiffer K (pub-derived evidence,
  `evidence/elastic_test.csv`). Touch needs 0.5 gf; Hold needs 2 gf mean.
  `sensing` independently scored the skin's real-data error at 2.8%
  retention. The skin's useful roles are contact detection and location,
  and Attack 8 shows location needs 0.5 mm, beyond published skins.
- **Slip detector (advisory only, confirmed).** I re-read
  `evidence/slip_summary.csv`: the best variant warns in time (≤250 ms) on 14
  of 63 starts (pair, guarded) with 1.21 false starts per minute. Calc: over
  a 2 s carry the false-alarm chance is 1 − exp(−1.21·2/60) = 4%, and the
  miss rate 78%. Family 7 cannot rely on it. `manip` (16:49) found a fixed 5 N
  squeeze passes family 7 for most of its objects without any slip sensor,
  which is a protocol weakness rather than a sensing success: it tests grip
  margin, not slip detection.
- **Late but accurate (calc).** For family 8 (detect within 15 ms of
  contact at 20 mm/s), a current-based detector must wait until contact
  force exceeds its friction uncertainty. Force rises at k·v for object
  stiffness k, so detection time = threshold/(k·v). With an uncalibrated
  threshold of Fc = 0.079 N the detector is late for any object softer than
  0.079/(0.02 × 0.015) = 263 N/m; with a calibrated 0.02 N threshold, softer
  than 67 N/m. `manip` (16:49) found 25–40 ms for sensorless and noisy
  sensors in its reduced model.

## Candidate architectures after attack

Prices are `econ`'s installed estimates on the full boundary (calc with
allowances, econ 17:15); capability numbers are mine (sim, transfer
devices). None is a protocol 90% match; the third column says why.

| Architecture | Installed $/finger (econ) | Capability evidence (sim, 96 or 48 transfer devices) | What blocks a 90% match |
|---|---:|---|---|
| N20 10:1 + 10:1 printed capstan, motor-shaft MT6701, 4 N dither (1.3× measured band), Phidgets-class bridge cell at the tip, free-air tare, station gain point, `learn` relaxation predictor, flexure hinge | ≈$140–159 | **98.6% [97.2, 99.7] on 96 (3 N dither); 97.9% on 48 (4 N); One gram 92–94%** | passes all floors in sim; One gram falls below 75% at wear ×2 or wear ×1.5 + 4 mN hinge; `choice` confirmation pending; families 6–9 need a placement observable (`manip`) |
| Same with `econ`'s priced mechanics: linear 2 kN/m spring, 60 N/m metal flexure | ≈$140–159 (econ priced 2.6 kN/m + pivot) | **99.8% [99.5, 100] on 96** | Fragile is the weak family under wear ×1.35–1.5 (79–81%) and 5 ms latency (81%); wear ×2 fails |
| Same with `control`'s gated creep term instead | same | 97.2% on 48; One gram 88% | weaker than the predictor under wear and latency |
| Same with the ungated creep term | same | 97.1% [95.2, 98.7] on 96 (4 N dither); One gram 86% | fails abruptly: friction ×1.35 + hinge 4 mN 85.1%, 5 ms latency 81.6% |
| Same hardware, plain mode-4 law, 3 N dither | ≈$149–159 | 93.9% [91.7, 96.1] on 96; One gram 66% | One gram on relaxing objects (controller) |
| Same with two MLX90393 Hall sensors on a steel spring | ≈$158 | 89.4% [85.7, 92.9] on 48; One gram 68%, Squeeze 70.7% | Squeeze (spring hysteresis + noise); magnet temperature compensation unproven |
| GM2804 direct drive, bridge cell (the original cheap bench finger) | ≈$165 (gimbal_lean) | 92.2% [89.8, 94.6] on 96; One gram 58% | One gram (controller) |
| FIT0483 + wild trim actuator, bridge cell | +≈$14 over dithered FIT0483 | 90.2% [85.7, 94.2] on 48; One gram 60% | One gram; best robustness to friction ×3 (71.3%) |
| Any sensorless (current/encoder) design | ≈$80–88 | fails by 9–16 gf (twins); `sensing`, `learn`: 0% retention | physics: unobservable force; not fixable by learning |
| Joint-torque or plain-cantilever deflection sensing | — | 0 of 8 in One gram, Hold, Squeeze, Track at 1 mm contact offset | contact location unobservable; needs tip cell or ≤0.5 mm localization |
| FSR or magnetic skin as the control force sensor | — | 0% (FSR spec); skin 8–30× too coarse | sensing range, hysteresis, drift |

Copper heating from the N20 design's dither is small (calc: 4 Ω × (0.15 A)²/2
= 0.045 W at full amplitude; sim Hold 0.058 W mean). Brush and gear wear from
continuous dither are not modelled.

## Failed hypotheses (preserved)

- *"The cheap GM2804 finger is a 90% match."* Falsified on 48 unseen
  devices: One gram 56% (sim).
- *"The dither result shows geared motors can do One gram."* Not on unseen
  devices with the shaped (mode 3) controller: 4 of 9; with mode 4 and
  dither, 66.7% on 16 and 52–68% on 48 (sim).
- *"A quick force-correction-rate retune fixes relaxing objects."* Falsified
  on train devices: ripple rises past 2 gf before step error clears (sim).
- *"The delayed-object ripple comes from cogging or sensor noise."*
  Falsified: removing both leaves 2.6–2.9 gf ripple at the gain that fixes
  the step error (sim, 4 train devices).
- *"Recalibrating friction after wear is enough."* Falsified: dither must
  also be re-sized (sim, 8 development devices).

- *"Motor unit spread or a hot motor breaks the cheap result."* Falsified in
  this bench (sim): 0 of 48 outcomes changed. Valid only while the tip force
  sensor closes the loop.
- *"Sensor latency up to 5 ms hurts."* Falsified (sim): no change.
- *"A 0.5 gf-class offset needs a better sensor."* Falsified: a 60 ms
  free-air tare fixes 10 gf (sim).
- First lumped-model run used a stick test |v| < 1e-6 m/s that never
  triggered with a 10 µs step; it reported a 93 gf "difference" larger than
  the physical bound 2·Fc. Fixed to one step of friction deceleration; a test
  now checks the physical bound.

## Ranked next experiments

1. **Confirm the leader with the relaxation predictor on the `choice`
   population** (integrator only), with dither sized from a simulated
   breakaway measurement rather than nameplate, and with a combined case
   (friction ×1.2, hinge 4 mN, gain residual 0.5%, Phidgets hysteresis,
   1 ms latency).
2. **A run-time stick alarm**: detect loss of dither margin (no
   dither-synchronous encoder motion while holding) and trigger the
   breakaway re-test; check it against the wear ×2 and wear ×1.5 + hinge
   cases above.
3. **Re-score every finalist with symmetric output-hinge friction** (4 and
   14 mN on both sides) and report unconditioned success alongside retention.
4. **Measure, on a real part, the three unknowns the cheap design hangs on**:
   load-cell hysteresis at the 0.2–0.4 gf scale, N20 gear presliding and
   damping, friction growth per operating hour. All are cheap bench
   measurements once hardware work is allowed; none can be settled in
   simulation.
5. **Contact-location test for the tip cell**: the bench's tip sensor is
   ideal; obtain the Phidgets 3132 off-centre specification or model the
   single-point cell's moment sensitivity.
6. **Families 6–9 for the finalist** in `manip`'s reduced model, especially
   placement (9), where dead reckoning fails.
7. **Force-path latency**: read the ADS131M0x datasheet group delay at the
   chosen data rate; the creep law needs about 1 ms or less.

## Open questions

- Why does the hot-motor twin need 8.6–10.3 gf when the kt-only calculation
  gives 7.6 gf? Half is the hot winding resistance; 0.4 points of current
  ratio remain unexplained.
- Does the real Phidgets 3132 hysteresis spread over its full range (bench
  model: full width after a 0.1 N reversal)? If it is worse at small
  reversals, the margin shrinks.
- Is "delayed" a realistic object class, and in what proportion should it
  appear? Retention depends on the material mix (3 of 8 materials relax).
- How often must a geared finger re-identify friction? No wear-rate data.

## Items for the integrator

- `team/final/evaluate.py` gives candidates the full `Case`; run
  `team/adversary/honesty.py` on every frozen candidate and require a
  declared calibration procedure for each law/rig key it reports.
- Count simulator exceptions separately from task failures (see
  `attack.strict_scorecard`) and pin bench build hashes per candidate.
- The reference's One-gram successes depend on a frictionless hinge; decide
  whether the final comparison uses symmetric hinge friction.
- TMAG5273 datasheet SLYS045C (TI, revised April 2026) was read for this
  report but not stored in `docs/datasheets/` or logged in
  `board/datasheet-log.md` (outside my write paths). Phidgets and Interlink
  figures came from product pages or search summaries, not datasheets;
  treat them as unverified until logged.
- I used the transfer population for 96 devices; its indices are withheld
  in every output (T-ordinals only). Treat transfer as consumed for the
  final pick: I tuned nothing on it, but I compared three One-gram fixes and
  two dither sizes on it and posted which was best. Confirm the frozen spec
  on `choice`.
- Freeze the frozen spec's bench copy (`learn` build 203eabbf for the
  relaxation predictor) before the final run; `control` and `wild` rebuilt
  their copies while others were running against them.
- Proposed frozen spec from the attack results (priced mechanics: linear
  2 kN/m spring, ≤60 N/m metal flexure): N20 10:1 + 10:1 capstan,
  motor-shaft MT6701, 4 N dither set from a measured band, Phidgets-class
  cell at the tip, free-air tare in the pose of use before each approach,
  one station gain point, `relax=1`, metal flexure hinge ≤60–100 N/m (`mech`),
  force-path latency ≤5 ms (≤1 ms if the creep term is used instead),
  breakaway re-test with an alarm when the band grows past 1.3× its
  commissioning value. This is a proposal, not an owner commitment.

## Reproduction

```sh
R=revc/force/affordable/team/run
for st in 0 16 32; do $R python3 -B -m revc.force.affordable.team.adversary.attack transfer 16 $st; done
$R python3 -B -m revc.force.affordable.team.adversary.combine transfer
$R python3 -B -m revc.force.affordable.team.adversary.onegram 48
$R python3 -B -m revc.force.affordable.team.adversary.fixdelayed
$R python3 -B -m revc.force.affordable.team.adversary.geometry            # and: geometry corrected
$R python3 -B -m revc.force.affordable.team.adversary.surprise
$R python3 -B -m revc.force.affordable.team.adversary.honesty module:function
$R python3 -B -m revc.force.affordable.team.adversary.attack baseline 8
$R python3 -B -m revc.force.affordable.team.adversary.attack transfer 16
$R python3 -B -m revc.force.affordable.team.adversary.attack spread 8   # also spreadcal, hot
$R python3 -B -m revc.force.affordable.team.adversary.attack sensor:gain1.03 8  # any key of attack.SENSOR
$R python3 -B -m revc.force.affordable.team.adversary.attack tare:bias+10gf 8
$R python3 -B -m revc.force.affordable.team.adversary.twins
$R python3 -B -m revc.force.affordable.team.adversary.dither original   # phase0 phase_pi hot spread dry1.2 dry0.8
$R python3 -B -m revc.force.affordable.team.adversary.dither original transfer 16
# leader with One-gram fixes (prefix r_ = learn relax predictor, g_ = control gated creep,
# none = ungated creep); variants: base, dith1.35, wear1.35, wear1.35r, hinge0.004,
# lat5ms, noise3, hyst0.003, gain1.01, hot10, lawdry1.1, dith1.35w1.35h0.004, *_tareerr0.006
for st in 0 16 32 48 64 80; do $R python3 -B -m revc.force.affordable.team.adversary.creep r_dith1.35 $st; done
$R python3 -B -m revc.force.affordable.team.adversary.combine creep_r_dith1.35
SYMMETRIC_HINGE=0.004 $R python3 -B -m revc.force.affordable.team.adversary.creep r_dith1.35h0.004 0
for st in 0 16 32 48 64 80; do $R python3 -B -m revc.force.affordable.team.adversary.priced k2000_p60_d4 $st; done   # _w1.5, _l5
$R python3 -B -m revc.force.affordable.team.adversary.combine priced_k2000_p60_d4
$R python3 -B -m revc.force.affordable.team.adversary.creep gaps
$R python3 -B -m revc.force.affordable.team.adversary.disturb 0.05 16          # DISTURB_SHAPE=ramp DISTURB_WIDTH=0.15
$R python3 -B -m revc.force.affordable.team.adversary.symmetric 0.004 0          # symmetric hinge, no fix
$R python3 -B -m revc.force.affordable.team.adversary.wildtrim micro_trim 0      # wild's trim on transfer
$R python3 -B -m revc.force.affordable.team.adversary.attack transfer:n20cap_rigid:sensor=phidgets3132:wear=1.35 16 0
$R python3 -B -m revc.force.affordable.team.adversary.honesty revc.force.affordable.team.adversary.creep:candidate_relax
$R python3 -B -m unittest revc.force.affordable.team.adversary.test_adversary
```

The creep, gated-creep and relaxation runs import the `control` and `learn`
bench copies read-only; their compiled libraries must already exist
(`creep_builds.txt` records the build hash of every chunk). Transfer device
indices are withheld; outputs use ordinals T00–T95.
