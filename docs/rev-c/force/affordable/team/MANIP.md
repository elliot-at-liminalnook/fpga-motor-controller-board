# Integrated manipulation: families 6–9 (investigator 10, `manip`)

**Status 17:55 EST, 2026-12-16. All numbers are simulation (sim) in a NEW reduced-order
model or calculation (calc). There is no physical measurement of any design here.**

## Conclusion

1. **Families 6–9 now run.** `revc/force/affordable/team/manip/` is a tested, vectorized
   two-finger + object + table + vertical-arm simulation implementing PROTOCOL.md families
   6 Lift, 7 Slip recovery, 8 Obstruction and 9 Put down, with the matched controls
   (unchanged surface, open path, delayed support). 96 development cases run in ~20 s per
   finger design on one core. Eight hand-calculation tests pass.
2. **Lift (6) and slip recovery (7) are squeeze-margin tests, not sensing tests, under
   the protocol limits.** A fixed 5 N squeeze per side with **no force sensor and no shear
   sensor** (GM2804 gimbal, current only) keeps 100% (F6) and 96% (F7) of the reference's
   successes (sim, 96 cases). The reference's shear sensing and load-adaptive grip gains
   nothing here: a fixed-squeeze reference does as well (F6 92 vs 91, F7 76 vs 72 of 96).
   Reason (calc): the protocol allows 6 N per side, while the static need
   m g/(μ_L + μ_R) ≤ 5 N for 97% of the 96 development objects (98.4% of a 100,000 draw
   of the 100–360 g, μ 0.28–0.96 population). The protocol has no crush limit for the lifted object,
   so gentleness is not rewarded in 6–7.
3. **Put-down with delayed support (9) kills dead reckoning.** Releasing at the nominal
   table height drops the object in **96 of 96** delayed-support controls (impact
   0.24–0.35 m/s, hand calc √(2 g d) within the stated band). A placement observable is
   the minimum hardware. Cheapest found: **tilt the fingers ~22° (self-tightening,
   c = tan θ = 0.40) so the carried load couples into the one normal-force sensor**, and
   detect the 30 ms step when the table takes the load. No shear sensor needed.
4. **Obstruction (8) needs reference-class force sensing.** It is a detection-threshold
   test set by sensor noise, output period and delay against a contact that is soft at
   first touch. At the reference's contact compliance the reference passes 62/96
   (latency 11–16 ms vs a 15 ms limit); a 5 mN-rms sensor keeps only 16 of those (0.26);
   a 2 mN-rms 1 kHz sensor passes 96/96. A 2 mN sensor needs an output period ≤ 2 ms
   (4 ms: 81/96, 8 ms: 53/96, 13 ms: 40/96). Sensorless current detection fails 0/96
   (35–40 ms). The score also depends on the protocol's contact-onset convention: the
   reference passes 30/62/94/96 of 96 for onset 1/2/5/10 mN.
5. **Best candidate in this model at equal contact:** `cand_gimbal_soft2` = GM2804, one
   normal force sensor at 2 mN rms, 1 kHz, 1–4 ms delay (ASSUMED, pending SENSING.md),
   ~22° finger tilt, fixed 5 N squeeze, 30 ms step placement detector, **no shear
   sensor**: **retention 0.993, 95% interval [0.982, 1.000]** on families 6–9 (F6 92/96,
   F7 76, F8 96, F9 92). With a 5 mN sensor: 0.808 [0.779, 0.836]. If the finger's own
   face may be made 2× stiffer (0.8 mm at 1 N) than the soft contact law, 5 mN suffices
   (0.993), but in the frozen bench that soft law describes the *test material*, so this
   relief is probably not available (see Correction below). **This is not a 90% match
   claim:** development cases only, a new unverified model, families 1–5 and 10 not
   included, sensor numbers assumed.

**Correction (17:25).** The contact law 1.57 mm at 1 N, exponent 0.40 that I called the
"reference face" is `world.def` `pad`/`power`; in the frozen bench those are drawn per
device as the contacted material, while the finger face is `face_*`. In this model the
power-law term therefore stands for face + surface at first touch. Results that give the
candidate a stiffer term than the reference (`cand_gimbal`, `cand_gimbal_rate`,
`cand_n20_rate`, `ref_stiff`) are conditional on that softness being the finger's face.
The equal-contact rows (`*_soft*`) are the primary result.

6. **The integrator's 17:24 leading candidate fails family 9 as specified.** N20 10:1 +
   10:1 capstan (team/motors `n20_10x10`), Phidgets-class cell (taken as 1 mN rms at
   1 kHz), fixed 5 N squeeze, no shear sensor and no placement observable: F6 92/96,
   F7 76, F8 96, **F9 0/96** (every delayed-support control drops the object), mean 6–9
   retention 0.743. With ~22° finger tilt and the 30 ms step detector (no new part):
   **0.982 [0.966, 0.995]** (F9 88/96). On a fresh development draw of 128 cases
   (`--seed 1`): 0.740 vs **0.974 [0.957, 0.988]**; on relaxing surfaces 0.985.

Read the limits in [What this model does not cover](#what-this-model-does-not-cover).

## What was built

A new model, not the frozen C++ bench (`affordable/sim/*`). Nothing in the frozen bench or
`revc/force/*.py` was changed or reused as code; the object/contact/friction submodels
of `lift.py`, `carry.inc`, `slip.py`, `catch.py` are coupled to the reference framework
(`pinch`, `traverse`, `article`) and could not be re-parameterized for cheap drives in
the time available. What *was* reused, read-only:

| Item | Source |
|---|---|
| Drive constants (kt, R, L, J, ratio, radius, efficiency, loss current, current limits, encoder counts) | `revc/force/affordable/motors.py` `drives()` (DRIVES.md) |
| Transmission friction law: breakaway = loss·k·(0.52 DC / 0.28 BLDC) + (1/η − 1)·|load|, sliding 0.79/0.90 of breakaway, viscous remainder | `prototype.configuration()` |
| Contact law at first touch (face + surface, see Correction): 1.57 mm at 1 N, exponent 0.40 | `revc/force/bench/world.def` `pad`, `power` |
| Reference bridge noise 3.6 mN rms (0.37 µV / 5000 µV × 49 N) | `world.def` `noise_uV`, `signal_uV`, `range_N` |
| Object population: friction 0.28–0.96 (±6% per finger), kinetic/static 0.74–1, stiffness 2,200–8,800 N/m (±12%), 1–4 ms delay, shear noise 2–6 mN, 45% friction fall in flight | `docs/rev-c/force/PICKUP.md` (mass widened to the protocol's 100–360 g) |

### Model (per finger, along the contact normal)

Motor-side mass m_r = J/mpr² + 3 g → series spring k_s (cable or flexure) → fingertip
5 g → power-law face in series with a linear object surface. Motor force k_N·i with an
L/R current lag, current and back-EMF voltage limits, Karnopp stick–slip friction. Each
pad holds the object vertically through an elastic shear spring k_t = 0.8·k_obj that
saturates at μ_s N (sliding at μ_k N); **gross sliding = the plastic part only** (elastic
shear is excluded, as the protocol requires). The object moves vertically and laterally;
the table is a damped one-sided 2×10⁵ N/m spring; the arm is kinematic (20 mm min-jerk
lift in 1.0 s, descent at 20 mm/s with a 100 ms ramp). Optional knobs: finger tilt
coupling c (the pad's tangential load adds c·T to the fingertip's normal balance —
self-tightening), surface relaxation (one Prony term), sensor placement (`pad` = contact
force, `gear` = series-spring force after the gearbox), noise, residual zero and gain
after calibration, transport delay. Physics 10 kHz, control 1 kHz.

**Information rule.** Controllers see only the quantized motor encoder, noisy motor
current, the optional force/shear readings (with residual calibration error and delay),
their own arm command and declared constants. Never true force, mass, friction, table
height or device draws. Scoring uses true plant state after the run.

**Differences from the frozen reference bench** (report both when comparing):
1-D normal motion per hinge (no arc kinematics, no object rotation or off-centre loads);
1 kHz control (embedded found the frozen-bench gm28 law needs ≥ 4 kHz for families 1–5,
10 — not needed here because 6–9 tolerate ~0.1 N errors); no cogging, commutation, PWM,
temperature, hysteresis or wear; ideal arm; equal pads; a centering term (800 N/m on the
finger separation) stops the free object drifting sideways between two force loops.

### Protocol scoring as implemented (conventions declared here)

| Family | Pass if | Control |
|---|---|---|
| 6 Lift | z ≥ 18 mm reached ≤ 1.5 s after lift start and held 200 ms; plastic slide ≤ 1 mm; contact force ≤ 6 N per side over the whole history | — |
| 7 Slip | after a hidden 45% fall of μ_s and μ_k at 0.3 s into the carry: total slide ≤ 2 mm; force ≤ 7.5 N; slip speed < 1 mm/s from onset + 250 ms (onset = first 0.02 mm of new plastic slide); z ≥ 18 mm over the last 200 ms; **if the event slide exceeds 0.1 mm the deployed detector must have alarmed** | same run, unchanged surface: any alarm = false alarm = family failure |
| 8 Obstruction | travel at 20 mm/s; obstacle 1–3 mm ahead, stiffness 2,200–8,800 N/m behind the same face; detect ≤ 15 ms after physical onset (**N > 2 mN, a convention**); peak < 1 N; contact zero from onset + 150 ms on | open path: ≥ 4 mm within 250 ms and no retreat |
| 9 Put down | carried (≥ 18 mm at descent start); no early drop (impact speed ≤ 35 mm/s and ≤ 2 mm slide before placement); placement = table carries ≥ 90% of m g for 20 ms; within 500 ms both contacts at zero for ≥ 50 ms; no relift > 0.5 mm | delayed support: table lowered 4–8 mm (hidden) after lift-off; pass both |

All sweep CSVs (`exp_*.csv`) were re-run at 17:45–17:52 with the final code; their
`*_ret` columns compare against `dev96_final/ref.pkl` and are only meaningful for
unchanged protocol settings (not for `f7_drop` rows other than 0.55).

Retention = fraction of the reference's successes the alternative also completes, mean
over the four families; 95% interval by resampling whole cases (2,000 draws).

## Results (sim, 96 development cases, `dev96_final`)

Reference `ref` = GL30 8:1 drive, 20 kN/m cable (ASSUMED stiffness), bridge at the pad
(3.6 mN), shear flexure (4 mN), load-adaptive squeeze (1.3 × measured load / μ_floor 0.30,
cap 5.6 N) with a shear-drop slip reflex (to 7.3 N) and shear-drop placement detector.

| Design | F6 | F7 | F8 | F9 | Retention 6–9 [95%] |
|---|---|---|---|---|---|
| ref | 91 | 72 | 62 | 91 | 1.000 |
| ref_fixed (fixed 5 N, same hardware) | 92 | 76 | 62 | 92 | 0.993 [0.982, 1.0] |
| ref_stiff (0.8 mm face) | 91 | 71 | 96 | 91 | 0.997 [0.989, 1.0] |
| gm28_sl (current only, fixed 5 N, dead-reckoned release) | 92 | 74 | 0 | 0 | 0.490 |
| gm28_pad (+ 20 mN pad sensor) | 92 | 76 | 0 | 0 | 0.493 |
| gm28_skin (+ 20 mN normal and shear skin, adaptive) | 88 | 73 | 0 | 91 | 0.738 |
| gm28_tilt (20 mN pad, 15° tilt, level detector) | 92 | 76 | 0 | 79 | 0.710 |
| hpcb_sl (Pololu 150:1, current only) | 27 | 5 | 0 | 0 | 0.092 |
| hpcb_gear (+ 20 mN sensor after gearbox, ki 30) | **0** | 70 | 0 | 0 | 0.226 |
| hpcb_gear_t (same, ki 5 + 0.3 N deadband) | 91 | 75 | 0 | 0 | 0.490 |
| hpcb_sea_t (+ 2 kN/m series spring) | 92 | 76 | 0 | 0 | 0.493 |
| cand_gm28_sl (current only, 0.8 mm face, 15° tilt, current placement) | 92 | 76 | 0 | 84 | 0.721 [0.704, 0.737] |
| cand_gimbal_rate (5 mN, 0.8 mm contact: conditional) | 92 | 76 | 96 | 92 | 0.993 [0.982, 1.0] |
| cand_gimbal_soft (5 mN, equal contact) | 92 | 76 | 16 | 92 | 0.808 [0.779, 0.836] |
| **cand_gimbal_soft2 (2 mN, equal contact)** | 92 | 76 | 96 | 92 | **0.993 [0.982, 1.0]** |
| cand_n20_soft (5 mN after gearbox, equal contact) | 86 | 81 | 16 | 92 | 0.794 [0.765, 0.823] |
| lead_plain (integrator 17:24 leader: n20_10x10, 1 mN cell, no placement observable) | 92 | 76 | 96 | **0** | 0.743 [0.732, 0.750] |
| **lead_tilt** (same + 22° tilt + 30 ms step placement) | 92 | 76 | 96 | 88 | **0.982 [0.966, 0.995]** |
| cand_n20_rate (hpcb + 2.75 kN/m flexure sensor, slow law, tilt, 0.8 mm contact: conditional) | 88 | 81 | 90 | 92 | 0.969 [0.945, 0.988] |

The reference has ≥ 62 successes in every family (protocol minimum 24). Unconditioned
successes are in the table; per-case values in `revc/out/affordable/team/manip/dev96_final/cases.csv`.

Side effects and counts (sim): the reference squeezes 5.0 N median, peak ≤ 5.8 N in
F6. In F7, 5 of 96 cases are inherently infeasible by calc (m g > 7.5 N × 0.55 × Σμ);
every design fails them. In F9 the pads press the object into the table by 2.6 N median
(p95 4.2 N) beyond its weight for the reference and the step-detector candidates, while
placement is being detected; level-detector designs press harder (3.9–4.7 N median) and
dead-reckoned release hits the table at 60–120 N peaks (dropped objects).

**Stress population (relaxing surfaces, Prony g ~ U(0, 0.3), τ ~ U(0.1, 1.5) s,
`stress_relax03`):** ref, ref_fixed and `cand_gimbal_soft2` are unchanged (0.993);
`cand_gm28_sl` (current-level placement) falls 0.721 → 0.652 (F9 84 → 59);
`cand_n20_soft` 0.794 → 0.808 (noise).

**Fresh development draw (`fresh128_s1`, 128 new cases, seed 1, after selection):**
ref 122/95/80/123 successes in F6–F9; `cand_gimbal_soft2` 0.986 [0.973, 0.997];
`lead_tilt` 0.974 [0.957, 0.988]; `lead_plain` 0.740; `cand_gm28_sl` 0.722;
`gm28_sl` 0.490. The ranking and every family-level conclusion reproduce.

**Continuous object-level metrics** (`dev96_final/continuous.csv`, sim): objects lost
(> 2 mm slide) after the 45% friction fall: ref 17, ref_fixed 14, candidates 15–16 of 96
(a detector cannot beat a physically inadequate 7.5 N cap). Obstruction latency median /
p95: ref 15/17 ms; 2 mN candidate 12/14 ms; leader (1 mN) 9/11 ms; 5 mN at equal contact
17/19 ms; sensorless 23–39 ms. Obstruction peak force p95 stays ≤ 0.27 N for every design
(limit 1 N): **the collision peak is never the binding limit; detection time is.**
Delayed-support impact: 20 mm/s (the descent speed) with any placement observable,
250–300 mm/s without one.

**Arm vibration during put-down** (hidden, 12 Hz, `exp_vib_*.csv`): 0.05 and 0.1 mm
amplitude change nothing for ref, `lead_tilt` or `cand_gimbal_soft2` (91/89–91/92 of 96).
At 0.2 mm all three collapse (12, 6, 6) partly because the vibration velocity adds to the
descent speed and trips my 35 mm/s "early drop" convention: no design-specific weakness
found, but the convention is fragile.

### Do subsystem improvements reach the object? (sim)

| Subsystem change | Object-level effect |
|---|---|
| Shear sensing + adaptive grip (ref vs ref_fixed) | F6 −1, F7 −4 (worse: lower squeeze needs the reflex to win); F9 ±1. No gain under this protocol. With a milder 30% friction fall the adaptive ref wins (89 vs 84); with 60% fixed wins (59 vs 56) (`exp_f7_drop.csv`). |
| Force noise 20 → 5 mN (0.8 mm face) | F8 5 → 96. No effect on F6, F7. |
| Force noise 5 → 2 mN at equal (soft) contact | F8 16 → 96. |
| Sensor output period 1 → 2 → 4 → 8 → 13 ms (2 mN) | F8 96 → 95 → 81 → 53 → 40 (`exp_f8_rate.csv`). |
| Face 1.57 → 0.8 mm at 1 N | F8: ref 62 → 96; 5 mN sensor 23 → 96. Peak rises 0.04 → 0.08 N (limit 1 N). |
| Slow gear force law | F6 0 → 91 for the 150:1 gear with sensor after the gearbox. |
| Series spring 20 → 2 kN/m on the gear | F6 0 → 19 at the default law; no effect once the law is slow (92 vs 91). Obstruction peak unchanged (0.15 N) because detection, not inertia, dominates. |
| Finger tilt 0 → 0.15 → 0.27 → 0.40 → 0.58 (20 mN sensor, level detector) | F9 0 → 25 → 79 → 92 → 92 (`exp_f9_tilt_*.csv`). Sensorless current level detector: 0 → 40 → 86 → 92 → 93 — but it falls on relaxing surfaces (stress run 84 → 59 at c 0.27). |
| Force-constant calibration error 2 → 10% (sensorless F6/F7) | No loss (92/74 → 92/76); peak 4.9 → 5.45 N median. |
| Sensor gain error 1 → 5 → 10 → 20% (cand_gimbal) | F6 92 → 92 → 86 → 58 (squeeze over 6 N). Gain must be within ~5%. |

## Failed hypotheses and preserved failures (sim)

- **"Shear/slip sensing is needed to lift unknown objects."** Falsified under the
  protocol: fixed 5 N squeeze with no sensor keeps 100% of F6 and 96% of F7.
- **"Release can be dead-reckoned from the known table height."** Falsified by the
  delayed-support control: 0/96, every object dropped (calc and sim agree within 25%).
- **"A level-change placement detector on a tilt-coupled force reading is enough."**
  Falsified on relaxing surfaces: one Prony term g = 0.1 (τ 0.1–1.5 s) → 37/96,
  g = 0.3 → 13/96 (objects released mid-air). The reference shear detector is unaffected
  (91/96). Fixed by a 30 ms step detector: 92/96 at g 0, 0.1, 0.3 (`exp_relax_*.csv`).
- **"An integral force loop works on a non-backdrivable gear."** Default ki 30/s overshoots
  to 6.9 N median (stick-slip lurch, matching control's 16:45 FIT0483 finding) → F6 0/96.
  Halving gains or slowing the ramp alone did not fix it (0–21/96); ki 5/s + 0.3 N deadband
  did (91/96) (`exp_f6_gear_*.csv`).
- **First release logic opened 3 mm in 100 ms** — too little for a 2.75 kN/m flexure plus
  face; the gear finger never let go (0/96). Now opens until its own reading shows
  separation (+50 ms), else 150 ms.
- **Placement detector armed during the descent's velocity step** gave false placements
  (n20: 67/96 early drops). Now the descent ramps over 100 ms and detectors arm at 150 ms.
- **Sensorless obstruction detection** (effort rise or speed drop): gm28 35–40 ms, 0/96;
  150:1 gear spurious before contact and fails the open path.
- **Reference with 1 mN onset convention**: 30/96 in F8.
- **"A sensorless (current-only) GM2804 can pass obstruction with a lower effort
  threshold."** At the reference contact compliance: 0–12/96 for thresholds 120–20 mN.
  Only at the conditional stiffer contact and a 30 mN threshold does it reach 85/96, with
  spurious retreats on 10/96 open paths, and this model has **no cogging** (the frozen
  bench gives GM2804 ~0.19 N of cogging at the contact, `prototype.configuration`
  `harmonic=.00072/mpr`), which would swamp a 30 mN threshold. Not credible
  (`exp_sensorless8.csv`).

## Hand calculations and tests

`python3 -B -m unittest revc.force.affordable.team.manip.test_manip` (8 tests, ~35 s):

| Test | Hand formula | Tolerance and remaining gap |
|---|---|---|
| face solver | pad N^0.4 + N/k = δ | residual < 1 nm |
| static lift threshold | N* = m (g + a_max)/(2 μ), a_max = 5.77 h/T² = 0.115 m/s² | 1.15 N* holds (< 0.1 mm slide), 0.85 N* slides > 5 mm; band covers loop error |
| elastic sag | z = 20 mm − m g/(2 k_t) | 0.03 mm |
| open-path speed | 0.25 s × 20 mm/s minus 30 Hz loop lag | 4.7–5.1 mm |
| dead-reckoned drop | v ≤ √(2 g (d − sag)) | 0.75 ≤ v_sim/v_hand ≤ 1.0; the 100 ms squeeze ramp lets kinetic friction brake the start |
| obstruction latency | (δ(thr) − δ(2 mN))/v + delay + 1.5 samples | median within 2 ms |
| tilt coupling | N − S = c m g/2 in a steady carry | 3 mN |
| slip budget | holds iff m g ≤ 5 N · 0.55 · (μ_L + μ_R) | ≥ 90% agreement on lifted cases; disagreements within 8% of the boundary (calibration, friction, μ_k < μ_s) |

## What this model does not cover

- **Families 1–5 and 10.** A design here is not scored on them. The 0.8 mm face and the
  22° tilt may hurt the gentle families (touch ±0.5 gf, fragile 0.15 N peak). Must be
  checked in the frozen bench before any retention claim over ten families.
- **No physical data.** Sensor numbers for the candidates (5 mN rms, 2 mN zero, 1% gain)
  are assumptions. The 20 kN/m reference cable stiffness is an assumption.
- **Geometry.** Single plane, symmetric centred object, no rotation, no finger arc, no
  hinge-axis compliance; tilt enters only as c·T in the normal balance. Self-locking
  (μ c ≥ 1) cannot occur in the tested range (max 0.38) but was not modelled.
- **Contact.** Elastoplastic Coulomb pads with no Stribeck curve, no micro-slip
  precursors (so "impending slip" detection is impossible here), no wear, no
  temperature, no hysteresis. Relaxation is tested only as a stress case.
- **Protocol conventions declared here** (onset 2 mN, slip onset 0.02 mm, "early drop"
  = impact > 35 mm/s or > 2 mm slide, recovery = slip speed < 1 mm/s) change scores,
  F8 strongly.
- **Populations.** 96 development cases (seed namespace `development`, offset 100000).
  `transfer` and `choice` were never touched. The protocol's final comparison needs
  ≥ 128 unseen device pairs; this is not it. The gear law and detectors were tuned on these
  same 96 cases, so the candidate numbers are optimistic.

## Candidate architectures (capability evidence only; prices from ECON.md)

| Candidate | Hardware change vs ref | 6–9 retention (sim, dev) | Price |
|---|---|---|---|
| cand_gimbal_soft2 | GM2804 direct cable, one normal force sensor 2 mN rms at 1 kHz, 22° finger tilt, no shear sensor | 0.993 [0.982, 1.0]; 0.808 with a 5 mN sensor | econ 16:46 "gimbal_lean" with a Phidgets-class cell on a shared 24-bit ADC: $154.81–$164.78 full boundary (calc, allowances). Whether that cell reaches 2 mN rms at 1 kHz is unverified |
| cand_n20_rate | 150:1 N20 gear, flexure sensor after gearbox, slow law, tilt, 0.8 mm face | 0.969 [0.945, 0.988] | econ 16:44: ~$127–$142 (calc). Mech/control: efficiency hurts families 1–5 |
| lead_tilt | integrator leader (N20 10:1 + 10:1 capstan, MT6701, Phidgets-class cell, tare) + 22° tilt + step detector | 0.982 [0.966, 0.995]; fresh 0.974 | econ ~$161 load-cell variant (bulletin 17:10, calc); tilt adds no part |
| cand_gm28_sl | GM2804, no force sensor, tilt, current placement | 0.721 (fails F8) | cheapest; fails the obstruction family |

**Minimum hardware for 6–9 in this model:** a backdrivable or slowly-controlled drive
that can hold 5 ± 0.5 N (gain known to ~5%); one normal force reading per finger with
≤ ~2 mN rms, ≤ 2 ms output period and ≤ 4 ms delay (needed only for F8; F6, F7 and F9
work with 20 mN); and a placement observable (tilt coupling into that sensor with a
step detector, or a shear sensor). A shear sensor is not required. Without the force
sensor (current only) the best design reaches 0.72 (F8 fails).

## Reproduction

```
cd /home/elliot/Projects/fpga-motor-controller-board
# one design (~20 s), then merge all saved designs
python3 -B -m revc.force.affordable.team.manip.score --n 96 --variants ref cand_gimbal_rate --tag dev96_final
python3 -B -m revc.force.affordable.team.manip.score --n 96 --tag dev96_final --merge
# sweeps (split ranges to stay under the light-job limit)
python3 -B -m revc.force.affordable.team.manip.experiments f8_noise
python3 -B -m revc.force.affordable.team.manip.experiments f8_onset
python3 -B -m revc.force.affordable.team.manip.experiments f9_tilt 0 6
python3 -B -m revc.force.affordable.team.manip.experiments f6_gear 0 6
python3 -B -m revc.force.affordable.team.manip.experiments f7_grip
python3 -B -m revc.force.affordable.team.manip.experiments f7_drop
python3 -B -m revc.force.affordable.team.manip.experiments robust 0 7
python3 -B -m revc.force.affordable.team.manip.experiments relax 0 9
python3 -B -m revc.force.affordable.team.manip.experiments f8_rate
python3 -B -m revc.force.affordable.team.manip.experiments vib 0 6     # and 6 12
python3 -B -m revc.force.affordable.team.manip.experiments sensorless8
python3 -B -m revc.force.affordable.team.manip.score --n 128 --seed 1 --variants ref lead_tilt --tag fresh128_s1
python3 -B -m revc.force.affordable.team.manip.summarize dev96_final
python3 -B -m revc.force.affordable.team.manip.score --n 96 --variants ref cand_gimbal_soft2 cand_gm28_sl --tag stress_relax03 --relax .3
python3 -B -m revc.force.affordable.team.manip.score --n 96 --tag stress_relax03 --merge --relax .3
python3 -B -m unittest revc.force.affordable.team.manip.test_manip
```

Prefix with `revc/force/affordable/team/run` on the shared workstation.
