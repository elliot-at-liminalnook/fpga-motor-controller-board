# Mechanical architecture for an affordable finger (Investigator 1, `mech`)

**Status: 17:44 EST 2026-12-16. Main results are in and were confirmed on the tune population (section 10).**

## Conclusion

**With a force sensor in the loop at the fingertip, the cheap motor's friction and backlash are almost invisible. What the contact feels is friction on the *contact side* of the series spring, chiefly the finger's own output hinge, together with transmission inefficiency and side loads on a deflection-type sensor.** Ranked by retained capability per dollar:

1. **The finger's own output hinge is the decisive mechanical part, and the frozen bench silently idealizes it.** Without dither, output-hinge friction of 1–2 mN at the pad already removes some of the *$805 reference's own* One-gram successes (7 → 6 → 4 of 7, 16 devices). At 0.02 N the cheap gm28 finger loses One-gram completely. At 0.3 N it loses Track, and at 1 N nearly everything (0.09). Published ball-bearing friction (Koyo μ 0.0010–0.0015) under the ≈ 41 N capstan and contact load gives 3.5–5.3 mN (calculation), and a plain printed bushing ≈ 0.44 N (calculation, assumed μ). **Two working remedies:** (a) a crossed-strip steel *flexure* hinge with no Coulomb friction, pad stiffness ≤ about 50–100 N/m and about $1 of feeler stock; or (b) *motor dither*, which dissolves the dead band. With dither a small hinge friction actually **helps**: it filters the dither ripple (≈ 6.7 mN at the link, calculation). gm28 with dither scored One-gram 3/7 with a frictionless hinge and 8/7 with 20 mN of friction. The FIT0483 with dither tolerated only about 5 mN, because less ripple reaches its link (3.0 mN, calculation). **Hinge friction is therefore a design parameter to choose together with dither, and it is wrong to treat it only as a defect.** In a whole printed mechanism (section 11, 32 tune devices) both routes work: a steel flexure without dither scored 0.926, and a 14 mN bearing hinge with dither scored 0.935. A 4 mN bearing gets neither benefit (0.889–0.898). For the team's leading priced candidate (N20 + capstan, dither, Phidgets-like cell), a realistic bearing at 4 mN cost 0.010 retention (0.964 → 0.954). A pessimistic 14 mN cost 0.071 (One-gram 5/7), and a 150 N/m flexure cost 0.046 (Squeeze 10/14).
2. **A backdrivable, efficient transmission (η ≥ 0.9; cable, capstan or a single stage).** At η = 0.8, calibrated retention fell to 0.92. At η = 0.5 it fell to 0.79, and a non-backdrivable drive (η ≤ 0.4) scored 0.58–0.73 and lost Squeeze. Choosing a cable over a worm or a long gear train costs no more money, only design effort.
3. **A linear series spring of about 2–3.5 kN/m.** A cheap catalogue spring rated ±10% performs at least as well as the reference's progressive cable: 0.976 against 0.964 on development, and on 32 tune devices **0.954 [0.917, 0.988] against 0.898** at a nominal 2 kN/m (≈ 2.3 kN/m as built). That is the largest single gain any mechanical change produced in this study, and the cause is not yet explained. The hand-calculated travel floor (2.75 kN/m) predicted this window. Softer springs run out of the 8 mm travel (600 N/m: 0.67). Stiffer springs coarsen the force step per encoder count (12 kN/m: 0.84). Spring-rate errors from ×0.8 to ×1.6 left retention between 0.93 and 0.98 with no recalibration. This spring does **not** need individual calibration unless it is also the force sensor.
4. **A folded double-parallelogram guide wherever force is read from a flexure's deflection.** At sensing stiffness (2.6 kN/m) a single parallelogram reads 4.3% of F wrong per 1.8 N of side load. The double guide cuts this to 0.05%. Extra cost: four more feeler-gauge blades (≈ $1–2).
5. **Precision gears and anti-backlash parts buy little, and a constant preload spring hurts.** (Most effects in this item are inside the 16-device bootstrap interval of the baseline, 0.906–1.0, so "little" means "not resolved".) Backlash up to 130 µm was invisible, and 300 µm cost 0.035. A printed two-stage spur train (Monte Carlo median 0.86 mm at the pad) would cost about 0.08–0.12. Motor-side dry friction from 0.02 N to 0.3 N changed nothing, and 1–3 N cost 0.02–0.07 when calibrated. The stick-slip ratio (kinetic/static 0.5–1.0) changed nothing.

**What cannot work, mechanically:** a non-backdrivable drive for the release and track families; any sliding or plain-bushing joint between the series spring and the contact (≈ 0.1–0.4 N, which kills Track with or without dither); an uncompensated constant preload of 0.3 N or more against backlash; a single parallelogram as a deflection force sensor under lift-level side loads; a linear series spring below about 1.5 kN/m with these soft test objects.

**Statistical support.** Bootstrap 95% intervals over whole devices are in `revc/out/affordable/team/mech/summary_ci.csv`. The baseline's interval is 0.906–1.0. Effects clearly outside it: output friction ≥ 0.02 N (0.845 [0.80, 0.905]), η ≤ 0.5 (≤ 0.786 [0.744, 0.821]), uncalibrated dry 3 N (0.655), linear spring ≤ 600 N/m (≤ 0.667), hinge stiffness ≥ 500 N/m (0.784 [0.678, 0.887]), the tolerance Monte Carlo without calibration (0.810 [0.75, 0.872]) and preload ≥ 1 N. Backlash ≤ 600 µm, η = 0.8 with calibration, and spring mismatch are **not resolved** at n = 16.

All results are **simulations** on development devices of the frozen bench (16 unless stated). Every mechanical result keeps the reference's in-line bridge force sensor (`cheap()` caveat). One-gram has only 7/16 reference successes, so it is **unsupported** under the protocol. Families 6–9 are not in this bench.

## Terms

- **Pad / contact coordinates.** All forces and displacements are referred to the fingertip contact, in N and m along the closing direction. 1 gf = 0.00980665 N.
- **Motor side / contact side.** The bench has a motor coordinate and a finger carrier coordinate joined by the series spring. *Motor-side* friction (`world.dry`, `per_load`) acts on the rotor, where the fast current loop can push through it. *Contact-side* friction (`world.output_dry`) acts on the finger link between the spring and the fingertip, for example in the finger's hinge bearing.
- **Efficiency η.** Gear-mesh friction proportional to transmitted force, `per_load = 1/η − 1`. Below η = 0.5 the drive cannot be back-driven. The bench models this symmetrically, which only approximates a real worm.
- **Backlash.** Free play at the pad (`world.gap`).
- **Series elastic element.** The spring between motor and finger (`world.series`, `curve`). The controller's design constants are `law.spring` and `spring_curve`.
- **Flexure pivot / guided blades.** Hinges and guides that bend thin metal strips instead of sliding. They have no Coulomb friction but do have a stiffness.
- **Retention.** The protocol score: the reference's successes that the alternative also achieves, averaged over families.
- **cal / nom.** "cal" gives the controller the true value of the changed property, as a calibration station would. "nom" keeps the catalogue value.

## Experiments and results (simulation)

Each row changes ONE plant property on `common.cheap(case,"gm28")`. A cell reads "alternative successes / reference successes". Reference on 16 development devices: Touch 16, Fragile 16, One-gram 7, Hold 16, Squeeze 14, Track 16. Code: `team/mech/sweep.py`. Data: `revc/out/affordable/team/mech/<set>_gm28_n16.csv`, with per-device `_rows.csv`. Unmodified cheap baseline: 0.964.

### 1. Contact-side (output hinge) friction is the dominant mechanical failure

| output_dry, N | cheap gm28 ret. | fails | **reference** ret. (same friction) | reference One-gram |
|---:|---:|---|---:|---:|
| 0 | 0.964 | — | 1.000 | 7/7 |
| 0.0005 | — | — | 1.000 | 8/7 |
| 0.001 | — | — | 0.976 | 6/7 |
| 0.002 | — | — | 0.929 | 4/7 |
| 0.005 | — | — | 0.905 | 3/7 |
| 0.01 | — | — | 0.857 | 1/7 |
| 0.02 | 0.845 | One-gram 1/7 | 0.857 | 1/7 |
| 0.1 | 0.801 | One-gram 0/7, Track 14/16 | | |
| 0.3 | 0.569 | Track 0/16, Fragile 11/16, Squeeze 11/14 | | |
| 1.0 | 0.094 | almost everything | | |

The reference column runs the $805 reference profile with the same friction. Its retention is measured against the frictionless reference (`team/mech/refout.py`, `refout_n16.csv`). **The reference keeps One-gram only if its hinge friction at the pad stays below about 1 mN.**

*Mechanism (hand calculation, test `ReferenceHinge`, `OutputFriction`).* Friction on the contact side is a force dead band of width 2F_out. The motor can cross it only by stretching the spring. Every force *reversal* must cross it, so the task fails when 2F_out exceeds the task's change tolerance. For One-gram (±0.25 gf) that predicts onset at F_out ≈ 1.2 mN, against the simulated onset at 1–2 mN. For Track (peak 0.075 N) it predicts failure near 0.075 N, against simulated 0.1 N (14/16) and 0.3 N (0/16). The tests use a factor-2 tolerance. Monotonic tasks (Touch, Hold) survive much larger friction, because the integrator settles once and the friction then stays static.

*Hinge friction estimate (calculation).* F_out = μ·radial·(d/2)/lever. Radial load ≈ 4.5 N contact + 2 × 13.4 N capstan pretension + 9.9 N working tension ≈ 41 N (see G). Deep-groove ball bearing μ = 0.0010–0.0015 is published ([Koyo bearing knowledge](https://koyo.jtekt.co.jp/en/support/bearing-knowledge/8-4000.html), read through a search snippet, not the full page). The 6 mm bore is taken from the MR126 size code and not checked against a datasheet. That gives **3.5–5.3 mN**; seal and grease drag are excluded. A pessimistic equivalent μ of 0.004 gives 14 mN. A plain printed bushing (ASSUMED μ 0.25, 1.5 mm pin) gives **0.44 N**. None of these is below the 1 mN that the non-dithered reference needs.

*Flexure pivot (simulation, 16 devices, `hingeflex` set).* A frictionless hinge with return stiffness at the pad (`guide_k`) scored 0.964 at 50 N/m (the bench default), 0.894 at 200 N/m (Squeeze 10/14, One-gram 6/7), 0.784 at 500 N/m and 0.29 at 1,500 N/m. Calibrating the controller's guide constant changed nothing. **Keep a flexure hinge at or below about 50–100 N/m at the pad.** A crossed-strip pivot (calculation, `handcalc.cross_pivot`, with the stiffness constant bracketed 2–8 EI/L, **unverified**): 6 mm wide, 10 mm long steel strips at a 35 mm lever give 2–9 N/m at 0.002″, 17–68 N/m at 0.004″ and 58–231 N/m at 0.006″. Clamped buckling loads are 5, 41 and 140 N per strip. So 0.004″ strips arranged to carry the cable load in *tension* fit the window, and 0.006″ is too stiff. Viscous loss in the hinge is harmless: `guide_b` raised 33× changed nothing on 8 devices. Only Coulomb friction makes the dead band.

*Tolerance Monte Carlo attribution (simulation, 16 devices, `mc` set).* Draws per device: spring ×U(0.8, 1.25), motor dry ×U(0.5, 3), η U(0.85, 0.95), gap U(0, 0.2 mm), hinge friction U(3, 10 mN); no dither. Retention was 0.810 nominal and 0.857 calibrated (One-gram 1/7 and 4/7, Squeeze 10/14). Removing **only** the hinge friction from the calibrated case gave 0.929 (One-gram 7/7). Removing the efficiency loss gave 0.857, the gap 0.869 and the extra dry friction 0.881. Touch, Fragile, Hold and Track were 16/16 in every variant. Squeeze 10/14 comes mainly from the softer springs (×0.8) running into the travel limit (section 5). With doubled ranges (`mcwide`, 8 devices), Touch, Fragile, Hold, Squeeze and Track were still 100% of the reference's successes.

### 2. Transmission efficiency (load-proportional friction)

| η | cal | nom | what fails |
|---:|---:|---:|---|
| 0.96 | 0.964 | 0.964 | — |
| 0.8 | 0.917 | 0.845 | One-gram 4/7 (cal), 1/7 (nom) |
| 0.6 | 0.917 | 0.835 | One-gram 5/7 / 1/7 |
| 0.5 | 0.786 | 0.811 | One-gram 0–1/7, Squeeze 10/14 (cal) |
| 0.4 | 0.728 | 0.583 | Squeeze 6/14 / 0/14, Track 8/16 (nom) |
| 0.25 | 0.635 | 0.563 | Squeeze 0/14, One-gram 0/7, Track 13/16 / 6/16 |

Hold passed 16/16 in every row. Self-locking is good for holding and bad for the fine release and reversal tasks. Calibrating the load-dependent friction is worth +0.07 at η = 0.6–0.8.

### 3. Motor-side dry friction and stick-slip

| dry N | cal | nom | fails |
|---:|---:|---:|---|
| 0.02–0.08 | 0.964 | 0.964 | — |
| 0.3 | 0.964 | 0.940 | nom One-gram 5/7 |
| 1.0 | 0.940 | 0.835 | nom One-gram 1/7 |
| 3.0 | 0.893 | 0.655 | cal One-gram 4/7. nom One-gram 0/7, Track 0/16 |

The kinetic/static ratio set to 1.0, 0.9, 0.7 or 0.5 gave 0.964 every time. The fast current loop and friction feedforward push through motor-side friction. Calibration matters only above about 0.3 N. Investigator 2 (motors) reports the same thing for 9 N of gearbox friction.

### 4. Backlash

| gap at pad | ret. (cal = nom) | fails |
|---:|---:|---|
| 8, 50, 130 µm | 0.964 | — |
| 300 µm | 0.929 | Squeeze 12/14 |
| 600 µm | 0.918 | Squeeze 10/14, Touch 15/16 |
| 1.2 mm | 0.841 | Squeeze 7/14, Touch 12/16, Fragile 15/16 |

Knowing the true gap (`law.takeup`) changed nothing. Backlash hurts the tasks where force passes through zero: approach, Touch and Squeeze release.

### 5. Series spring: linear is fine in a window, and its rate need not be calibrated

| spring | ret. | fails |
|---|---:|---|
| progressive 600 + curve (reference) | 0.964 | — |
| linear 300 N/m nominal (×1.14 device) | 0.500 | travel: One-gram 0, Squeeze 0, Hold 9/16 |
| linear 600 | 0.667 | travel: One-gram 0, Squeeze 0 |
| linear 1,500 | 0.964 | Squeeze 11/14 (travel on long-gap devices) |
| linear 4,000 | 0.929 | One-gram 6/7 |
| linear 12,000 | 0.838 | One-gram 4/7, Fragile 14/16 |
| spring ×0.6 / ×0.8 / ×1.25 / ×1.6, controller nominal | 0.893 / 0.929 / 0.976 / 0.929 | ×0.6: Squeeze 9/14 |

*Travel hand calculation (test `Travel`).* Travel at 4.5 N = surface gap + object indentation (2.5–6.5 mm across devices) + face (≈ 0.5 mm) + spring stretch. With the worst 1.7 mm gap this needs k ≥ 2.75 kN/m. Predicted travel was 2–23% *below* the simulated value on all 8 devices checked; the face law and overshoot are omitted. **The soft test objects, not the spring, consume most of the 8 mm.** *Upper bound (calculation, consistent but not tested to a tolerance).* One encoder count at the pad (GM2804 14-bit, 3.8 mm radius: 1.46 µm) becomes a force step of k·1.46 µm: 2.5, 3.8, 6.7 and 20 mN for the 1.7k, progressive (tangent ≈ 2.6k at 4.5 N), 4.6k and 13.7k springs. One-gram success fell in the same order: 9, 8, 6 and 4 of 7.

### 6. Side load on a deflection-read face (calculation + simulation)

See hand calculation A. Bench check `sideload.py`: 1 N hold, 1.8 N side load from 0.9 s. Single blades gave a mean error of −0.0284 to −0.0291 N against a hand value of −0.0284 N, and Hold **fails** 4/4. The double parallelogram gave +0.0077 to +0.0084 N against a hand value of +0.0084 N, and Hold **passes** 4/4.

### 7. Dither and hinge friction interact (simulation, 16 devices, `outdither` set)

| output_dry | 0 | 2 mN | 5 mN | 20 mN | 100 mN |
|---|---:|---:|---:|---:|---:|
| gm28 cheap **with** dither (112 mA, 239 Hz): One-gram | 3/7 | 4/7 | 5/7 | **8/7** | 1/7 |
| retention | 0.845 | 0.869 | 0.893 | 0.964 | 0.801 |
| gm28 cheap **without** dither: One-gram | 8/7 | — | — | 1/7 | 0/7 |

*Hand calculation J (test `DitherHinge`).* Far above the motor-on-spring resonance, a dither force Fd moves the motor by Fd/(mω²). The spring force on the finger link therefore oscillates by k·Fd/(mω² − k) = **6.7 mN** for gm28 (1.27 N, m = 0.218 kg, k ≈ 2.6 kN/m, 239 Hz). Hinge friction well above that (20 mN, 3×) stops the ripple reaching the contact while the dither keeps the motor side unstuck. The test requires ≥ 85% of reference One-gram successes at 20 mN and ≤ 60% at 0, and both hold. Above roughly the Track tolerance (0.1 N) the dead band returns.

*Leading priced candidate* (read-only `econ.priced_sim.drive`: N20 10:1 + 10:1 capstan, rigid gear, dither 3 N, Phidgets-like cell, free-air tare; `team/mech/candidate_hinge.py`, 16 devices, `candidate_hinge_n16.csv`): ideal hinge 0.964 [0.905, 1.0]; 4 mN bearing 0.954 [0.894, 1.0] (Fragile 15/16); 14 mN 0.893 [0.822, 0.960] (One-gram 5/7); flexure at 150 N/m 0.918 [0.842, 0.976] (Squeeze 10/14, Touch 15/16). Realistic bearings with modest radial load are acceptable for this dithered design. The flexure must be softer than 150 N/m.

### 8. Preload against backlash and a printed gear train (simulation, 16 devices)

| variant | ret. | fails |
|---|---:|---|
| gap 8 µm, opening preload 0 / 0.1 / 0.3 / 1.0 N | 0.964 / 0.964 / 0.942 / 0.699 | 1 N: Touch 6/16, Squeeze 5/14 |
| gap 300 µm, preload 0 / 0.1 / 0.3 / 1.0 N | 0.929 / 0.918 / 0.841 / 0.679 | 0.3 N: Touch 11/16, Squeeze 7/14 |
| "printed gears" (gap 300 µm, dry ×3, η 0.6, all calibrated) | 0.917 | One-gram 5/7, Squeeze 11/14 |
| "preloaded gears" (no gap, dry ×3 + 0.3 N, η 0.6) | 0.929 | One-gram 5/7, Squeeze 12/14 |

The preload is a constant opening force on the finger link (`rig.return_bias`), unknown to the controller. **It does not recover the backlash loss and makes Touch and Squeeze worse.** The controller cannot tell it from contact during approach. A split, spring-loaded gear (zero gap, extra friction) bought only +0.012 over the printed train, which is within noise at 16 devices.

### 9. FIT0483 (DFRobot 100:1 micro gearmotor) model: efficiency matters less than its own friction

Same sets on `cheap(case,"micro")` (bench dry 2.82 N at the pad, η 0.6, gap 130 µm, no dither), 16 devices. Baseline 0.845 [0.80, 0.90], One-gram 1/7, everything else at least 13/14.

| variant | ret. | One-gram | other losses |
|---|---:|---:|---|
| η 0.96 cal / nom | 0.893 / 0.869 | 3/7 / 2/7 | — |
| η 0.8 / 0.6 / 0.5 / 0.4 cal | 0.821 / 0.845 / 0.845 / 0.833 | 0–1/7 | Squeeze 12/14 at 0.4 |
| η 0.25 cal / nom | 0.835 / 0.688 | 2/7 / 0/7 | nom: Squeeze 7/14, Track 10/16 |
| "printed gears" (gap 300 µm, dry ×3, η 0.6, cal) | 0.821 | 1/7 | Squeeze 11/14 |
| "preloaded gears" (no gap, dry ×3 + 0.3 N) | 0.798 | 0/7 | Squeeze 11/14 |
| with dither (112 mA, 239 Hz), hinge 0 / 2 / 5 / 20 / 100 mN | 0.917 / 0.917 / 0.917 / 0.821 / 0.694 | 6, 6, 5, 1, 0 /7 | 100 mN: Track 9/16, Fragile 13/16 |

At 2.8 N of motor-side friction the gearbox's efficiency hardly changes the result. One-gram is limited by the friction itself, and dither is what restores it (1/7 → 6/7). Touch, Fragile, Hold, Squeeze and Track survive every variant except the extreme non-backdrivable nominal one. With dither the tolerable hinge friction for this motor is about 5 mN. Only 3.0 mN of dither ripple reaches its link (calculation J, using the large reflected mass of 3.87 kg).

### 10. Confirmation on the `tune` population (32 other devices, simulation)

Reference successes on tune: Touch 32, Fragile 32, One-gram 18, Hold 32, Squeeze 25, Track 32 (`confirm_gm28_n32_tune.csv`).

| variant (gm28 cheap) | tune ret. [95% CI] | One-gram kept | notes |
|---|---:|---:|---|
| base (progressive cable) | 0.898 [0.861, 0.937] | 7/18 (0.39) | One-gram already fails the 75% floor |
| hinge 2 mN | 0.907 | 8/18 | no change for gm28 |
| hinge 20 mN | 0.843 [0.833, 0.867] | 1/18 | **confirmed** |
| η 0.5 calibrated | 0.831 [0.786, 0.878] | 3/18 | Squeeze 22/25, Track 30/32: **confirmed** |
| backlash 600 µm | 0.861 [0.80, 0.917] | 7/18 | Squeeze 21/25, Touch 30/32: **confirmed** |
| linear 3 kN/m | 0.926 [0.886, 0.963] | 10/18 (0.56) | better than progressive (also 0.976 on dev; see below) |
| flexure hinge 100 N/m | 0.910 [0.867, 0.95] | 9/18 | acceptable |

Reference One-gram with hinge friction on tune (`refout_tune32.csv`): 18 → 14 at 1 mN, 14 at 2 mN and 10 at 5 mN. The effect is weaker than on development (7 → 6 → 4 → 3) but has the same sign and order.

**A plain linear spring at the travel-limited stiffness is at least as good as the progressive cable.** Development, 16 devices, nominal 2,000 / 2,500 / 3,000 / 3,500 N/m (device values ×1.14): 0.976 / 0.976 / 0.976 / 0.952, against 0.964 for the progressive cable; Squeeze 14/14 instead of 13/14. This window agrees with hand calculation B applied *per device* (`team/mech/travel_check.py`, test `LinearSpringWindow`). Hand travel at 4.5 N is within 15% of the simulated Squeeze travel on all 16 development devices. At 2 kN/m it flags only device 6 (9.7 mm hand, 9.3 mm sim), which fails in the sim. At 1.5 kN/m it flags 3 of the 5 devices that fail. The earlier single worst-case floor of 2.75 kN/m was conservative, because it combined the worst gap with the worst object. That combination does not occur on any of these devices. The stiff side of the window comes from the encoder-step argument (12 kN/m loses One-gram). **Tune, 32 devices (`linear_gm28_n32_tune.csv`):** progressive 0.898 [0.861, 0.937]; linear nominal 2,000 N/m **0.954 [0.917, 0.988]** (One-gram 13/18 kept, Squeeze 25/25); 2,500, 3,000 and 3,500 N/m all 0.926 [0.886, 0.963]. The lower bound at 2 kN/m clears 0.90 on this population, and One-gram (0.72) comes within reach of the 75% floor. *Partly explained (`team/mech/why_linear.py`, tune, One-gram only, 18 reference successes; `why_linear_tune32.csv`):*

| plant spring | controller's spring constants | One-gram kept | median step error, gf |
|---|---|---:|---:|
| progressive | progressive (baseline) | 7 | 0.263 |
| progressive | linear 2 kN/m (wrong) | 9 | 0.180 |
| linear 2 kN/m | progressive (wrong) | 11 | 0.171 |
| linear 2 kN/m | linear 2 kN/m | 13 | 0.123 |

Both halves contribute. A linear spring in the plant helps even when the controller is given the wrong (progressive) constants. Linear constants in the controller help even on the progressive plant. The controller therefore seems better matched to a constant-rate spring, and a softer effective rate near 1 gf also helps. The encoder-step argument alone predicts too little (3.3 against 3.8 mN per count). The mechanism inside the controller is not identified. **Train, 32 devices (`linear_gm28_n32_train.csv`):** progressive 0.910 [0.865, 0.954]; linear nominal 2,000 / 2,500 / 3,000 / 3,500 N/m 0.938 / 0.948 / 0.948 / 0.912 (One-gram kept 0.62 / 0.69 / 0.69 / 0.50 of 16). On the FIT0483 model without dither (development 16, `linear_micro_n16.csv`) the linear spring restores Squeeze (13 → 15/14) but not One-gram (1/7), which is limited by the motor's own friction: 0.845 → 0.857. On all three gm28 populations a linear spring at 2–3 kN/m nominal beats the progressive cable by +0.01 to +0.06. Each gain alone is inside its 32-device interval, but the sign is the same on all three populations.

### 11. Whole printed mechanisms (simulation, `arch` set, everything calibrated at a station)

Common to all rows: linear catalogue spring at a nominal 3 kN/m, built 10% stiff and *measured*, so the controller knows it; printed capstan η = 0.93; 100 µm free play; motor friction ×2. Only the hinge and the dither differ.

| variant | dev 16 | tune 32 | notes |
|---|---:|---:|---|
| cheap baseline (reference mechanics) | 0.964 [0.905, 1.0] | 0.898 [0.861, 0.937] | |
| **M2: steel crossed-strip flexure hinge, 60 N/m** | **0.976 [0.926, 1.0]** | 0.907 [0.869, 0.944] | One-gram 8/7 dev, 8/18 kept tune |
| M2 with a *printed plastic* flexure (hysteresis ≈ 14 mN dead band) | 0.833 | 0.870 [0.843, 0.906] | One-gram 0/7 dev, 4/18 tune |
| M1: 2 ball bearings, 4 mN | 0.952 [0.889, 1.0] | 0.898 [0.861, 0.935] | One-gram 5/7 dev |
| M1 + gm28 dither | 0.881 | 0.880 | dither ripple hurts One-gram |
| M1, 14 mN, + dither | 0.905 | 0.907 | |

The spring in this set ends up at about 3.8 kN/m (nominal 3 kN/m × 1.14 device × 1.1 build), above the best 2.3 kN/m found in section 10. A rerun at nominal 2 kN/m (`arch2`, `arch2_gm28_n16.csv`, `arch2_gm28_n32_tune.csv`) gave:

| variant (2 kN/m nominal) | dev 16 | tune 32 |
|---|---:|---:|
| M2 steel flexure 60 N/m | 0.976 [0.926, 1.0] | **0.926 [0.886, 0.964]** |
| M2 printed flexure | 0.833 | 0.852 [0.833, 0.880] |
| M1 bearings 4 mN, no dither | 0.905 | 0.889 [0.853, 0.926] |
| M1 bearings 4 mN + dither | 0.905 | 0.898 |
| M1 bearings 14 mN + dither | 0.952 | **0.935 [0.896, 0.971]** |

Both best variants beat the reference-mechanics cheap baseline on tune (0.898). The two routes to One-gram are a steel flexure without dither, or a bearing hinge *with enough friction to filter* the dither. A 4 mN bearing sits in between and gets neither benefit.

*Hand calculation K (ASSUMED loss factors).* A flexure's material hysteresis behaves like a contact-side dead band of about η_m·k·x. For 60 N/m and 6 mm of pad travel that is 0.04 mN for spring steel (η_m ≈ 1e-4) and 11–18 mN for printed PLA or PETG (η_m ≈ 0.03–0.05). The printed row uses 14 mN as a Coulomb dead band, which only approximates rate-independent material hysteresis. **The flexure hinge must be metal.**

## Hand calculations (independent of the bench)

Code: `team/mech/handcalc.py`. Output: `revc/out/affordable/team/mech/handcalc.json`. Tests: `team/mech/test_mech.py`, 15 tests, all pass (`run python3 -B -m unittest revc.force.affordable.team.mech.test_mech`, about 25 s). Every test compares a hand calculation with the bench or a direct integration, using a stated tolerance.

**A. Guided-blade side-load coupling.** Transverse stiffness of a guided pair is 12EI/L³. An axial load P adds about 1.2P/L, so a deflection reading gains a bias of 1.2·P·d/L. Face blades (2 × 0.002″, L = 18.8 mm) at 0.25 mm and 1.8 N: linear 2.93 gf, exact beam 2.89 gf, paused agent's elastica (`evidence/blades.csv`) 2.894 gf; agreement within 3% (test). In a folded double parallelogram with the same net stiffness, one stage carries +P and the other −P, so the first order cancels. At *face* stiffness (100 N/m) the residual is −0.07/−0.26/−0.85 gf at P = 0.5/1/1.8 N, against +0.81/+1.62/+2.89 gf for single blades, because the second-order term (1.2P/L)/k_stage is not small. At *sensing* stiffness (0.006″ × 19 mm, 2.62 kN/m) the residual is 0.05% of F against 4.3% for single blades, about 90× better (test ≥ 50×). The compressed stage buckles at 82 N, against 41 N for a single guide. A sliding guide adds μP directly: 18 gf at an assumed μ = 0.1 and 1.8 N.

**B. Travel budget.** See section 5.

**C. Open-loop stick-slip jump.** The jump is 2Fs(1 − s), independent of k (checked against direct integration at k = 600 and 6,000 N/m within 10%). That is 1.6 gf for the gm28 and 121 gf for the FIT0483. *Not predictive in closed loop* (see failed hypotheses).

**D. Gearing cannot hide friction from a current-based force estimate.** The friction-to-capacity ratio τ_f/τ_max + (1/η − 1)·F/F_max does not depend on the gear ratio. From bench constants: GM2804 0.8%, FIT0483 12.5% plus η = 0.6. Only the in-loop force sensor makes motor-side friction invisible.

**E. Gear backlash Monte Carlo (ASSUMED process tolerances).** Two spur stages, 35 mm lever. The pad backlash (5th/50th/95th percentile) is 560/857/1,153 µm FDM printed, 224/343/461 µm resin or molded and 119/171/224 µm machined. With section 4, a printed train costs about 0.08–0.12 retention, a molded one about 0.035 and a machined one about 0. A cable or capstan last stage removes the largest term: the output mesh is magnified 35/15 at the pad.

**F. Spring-rate tolerance.** 1σ(k)/k ≈ √(σE² + σw² + 9σt² + 9σL²). FDM beam: 18% (assumed inputs). 0.005″ 1095 shim at ±0.00075″ thickness (±15%; McMaster-Carr listing, seen in a search snippet 2026-12-16, https://www.mcmaster.com/spring-steel-shim-stock): ±45% in k. Stock wire springs: ±10% rate (published, [Lee Spring engineering notes](https://www.leespring.com/engineering-notes-and-tolerances)). These matter only when the spring *is* the force sensor. The adversary and calib investigators found that sensor gain must be within about 2%. A spring sensor therefore needs individual calibration.

**G. Capstan.** No slip requires (T0 + T/2)/(T0 − T/2) ≤ e^{μθ}. For T = 19.7 N (4.5 N × 35 mm / 8 mm drum) and an assumed μ = 0.1, 3 wraps need T0 ≥ 13.4 N, and 1 wrap needs 32.4 N. Pinning the cable removes the slip condition. Steel cable 0.3 mm × 100 mm (assumed E = 200 GPa): 141 kN/m, more than 30 times the series spring, so cable stretch does not limit precision. **The pretension loads the output bearing (H), which is why a flexure hinge or a low-pretension pinned cable matters.**

**H. Hinge friction** and **I. crossed-strip pivot**: see section 1. **J. Dither ripple at the link**: see section 7. **K. Flexure material hysteresis**: see section 11.

**Simulation results with no dedicated hand-calculation test (documented gap):** the efficiency sweep (2, 9), the dry-friction sweep (3), the preload sweep (8), the spring-mismatch rows and the tolerance Monte Carlo and architecture rows (1, 11). Their mechanisms are argued in the text but not checked to a tolerance. The backlash sweep is checked only for its steady-push invariance (test `BacklashSteadyPush`, 2 mN).

## Failed hypotheses (preserved)

1. **"The open-loop stick-slip jump 2Fs(1 − s) predicts One-gram failure."** It predicts 1.6 gf for the gm28 (limit 0.25 gf), yet One-gram passed 7–8/7. Changing the kinetic/static ratio from 1.0 to 0.5 changed nothing (0.964 each).
2. **"Calibrating backlash recovers backlash losses."** Cal and nom were identical at 300 µm, 600 µm and 1.2 mm.
3. **"Self-locking drives are fine because holding is easy."** Hold passed, but Squeeze fell to 0–6/14 and One-gram to 0/7 at η ≤ 0.4.
4. **"The reference's One-gram capability is a property of its precision sensing."** In this bench it also depends on an idealized frictionless hinge, and 2 mN of hinge friction removes 3 of its 7 successes.
5. **"A constant preload spring removes backlash losses."** At 300 µm, a 0.3 N preload lowered retention from 0.929 to 0.841.
6. **"Hinge friction is always harmful."** With motor dither, 20 mN of hinge friction raised gm28 One-gram from 3/7 to 8/7.
7. **"A stiffer series spring is always better for precision."** 12 kN/m lost One-gram (4/7) and Fragile (14/16) against 1.5–4 kN/m.
8. **"Dither helps any mechanism."** On the gm28 M1 mechanism (4 mN bearings), dither lowered retention from 0.952 to 0.881 (One-gram 5/7 → 3/7 retained).
9. **"A double parallelogram removes side-load coupling for any blade."** At the soft 100 N/m face it reduced coupling only 3–12×; the second-order residual was −0.85 gf at 1.8 N. It works (90×) only at sensing stiffness.

## Candidate mechanisms and parts cost (per finger, batch of 8)

Sources: prices in `revc/force/affordable/prices.csv` (checked 2026-12-16) and `revc/force/shop.csv`. Anything not listed there is an **allowance** (no supplier quote). Labour at $45/h.

| Feature | Parts | Labour (allowance) | Retention it protects (sim) | Status |
|---|---|---|---|---|
| Crossed-strip flexure output hinge, 0.004″ steel, ≤ 50–100 N/m at pad | ≈ $1 (allowance; [Starrett 667-6 feeler, $4.50 per 12″](https://www.transcat.com/products/dimensional-measuring-tools/thickness-gauges-and-standards/starrett-667-6-52844-52844), 0.004″ not priced) + printed clamps | 20 min, $15 | non-dithered One-gram (reference and cheap, +0.07 in MC); +0.4–0.9 vs bushing | calculation + sim (guide_k proxy), no physical pivot model |
| Ball-bearing hinge (reference) | 2 × MR126ZZ, $7.00 (shop.csv, listed) | 4 min | keeps 1, 2, 4, 5, 10; loses One-gram at ≥ 2 mN | sim |
| Plain printed bushing hinge | ≈ $0.20 allowance | 2 min | **loses** Track and Fragile (≈ 0.44 N) | calc + sim: reject |
| Cable/capstan drive, η ≥ 0.9 | reference budget $22 machined drum + $7 cable (shop.csv); printed drum ≈ $2 allowance; braided line about $0.13/m (search listing, 100 m $12.86) | 15–25 min | +0.24 to +0.38 vs η ≤ 0.4 | sim |
| Linear catalogue series spring 2–3.5 kN/m (±10%) | ≈ $1 allowance (no quote) | 5 min | equals or beats the progressive cable (+0.012 dev, +0.028 tune); no calibration needed | sim + travel calc |
| Folded double-parallelogram sensing guide (8 × 0.006″ blades) | ≈ $2.25 (half a $4.50 feeler) | +15 min, $11 | Hold under 1.8 N side load (fail → pass) | calc + sim |
| Precision or molded gears instead of printed | allowance | — | +0.05–0.08 vs printed | calc (MC) + sim |
| Constant preload spring against backlash | ≈ $1 allowance | 5 min | **negative**: 0.929 → 0.841 at 0.3 N | sim: reject |
| Split spring-loaded (anti-backlash) gear | allowance | — | +0.012 over printed train (noise level) | sim: not worth it |

## Candidate mechanical architectures (mechanism only; motor, sensor and electronics excluded)

Mechanism cost is a minor part of the installed price, and **labour dominates it**. The reference's mechanical lines in `revc/force/shop.csv` (capstan $22, 2 bearings $7, cable drive $7, frame $21, fingertip guide $19; 10 + 4 + 15 + 10 + 16 = 55 min) come to about **$76 parts + $41 labour ≈ $117**. All figures below are allowances unless a source is given.

| Architecture | Parts | Labour | ≈ installed mech. $ | Capability evidence (sim) | Where it fails |
|---|---:|---:|---:|---|---|
| M1. Reference mechanics, printed: printed capstan drum + braided line, 2 × MR126ZZ ($7 listed), printed link and frame, linear catalogue spring 2–3 kN/m, reference-style face; **with motor dither and a hinge friction of about 14 mN** (bearing preload or a seal) | ≈ $14 | ≈ 60 min, $45 | **≈ $59** | whole mechanism, calibrated, 14 mN + dither: dev 0.952, tune 0.935 [0.896, 0.971] (section 11) | 4 mN without enough ripple filtering: 0.889–0.898; non-dithered One-gram needs ≤ 1 mN |
| M2. Flexure-hinge finger: as M1 but a crossed-strip 0.004″ **steel** hinge (≤ 50–100 N/m) instead of bearings | ≈ $8 | ≈ 70 min, $53 | **≈ $61** | whole mechanism, calibrated: 0.976 [0.926, 1.0] dev (section 11); keeps non-dithered One-gram; a printed-plastic hinge drops to 0.833 | out-of-plane stiffness, fatigue, strip buckling unless loaded in tension (not modelled) |
| M3. M1 or M2 plus a folded double-parallelogram *sensing* guide for a deflection (Hall) force sensor | + ≈ $2.25 | + 15 min | **+ ≈ $14** | 1 N hold under 1.8 N side load: fails → passes (calc + sim) | needs individual gain calibration (spring ±10–45%) |
| ✗ Printed two-stage spur gears + plain bushing hinge | ≈ $3 | 40 min | ≈ $33 | backlash ≈ 0.86 mm (MC) → ≈ 0.85; bushing 0.44 N → Track 0/16 | **rejected** |
| ✗ Worm or other non-backdrivable drive | — | — | — | η ≤ 0.4: 0.58–0.73, Squeeze 0–6/14 | **rejected** |

The about $60 mechanical share leaves roughly $90 of the $150 primary target for the motor, the force sensor, the drive electronics share and calibration (see econ). The $25 and $50 tiers cannot carry even this mechanism, given its labour allowance, unless assembly falls well below an hour. That is an economics question, not a mechanical one.

## Ranked next experiments

1. **Re-score every candidate *and the reference* with a realistic hinge** (`world.output_dry` 0.004 and 0.014 N), in the protocol's same-boundary rule. The adversary has started this (17:21): reference One-gram fell from 25 to 14 of 48, so the family becomes unresolved.
2. **Model a crossed-strip pivot properly**: centre shift, out-of-plane and axial stiffness, and strip stress under the cable load. Then replace the `guide_k` proxy, and verify the stiffness constant against a compliant-mechanism text or a beam-FE script.
3. **Families 6–9 with a deflection-type sensor**: put the side-load coupling 1.2·P·d/L (single guide) or the residual (double) into the manip model's sensor during lift and slip.
4. **Co-tune dither and hinge friction**, scaled by the calculated ripple at the link, for each drive (gm28: 6.7 mN, FIT0483: 3.0 mN). Find the window on tune devices.
5. **Direction-dependent (worm) friction model** to replace the symmetric `per_load` approximation, if a self-locking drive is ever reconsidered for a holding-only finger.
6. **Physical check (owner, later):** measure the breakaway torque of an MR126ZZ hinge under a 40 N radial load and the hysteresis of a 0.004″ crossed-strip pivot. These two numbers decide between M1 and M2.

## Open questions

- Does any real ball-bearing hinge reach the ≤ 1 mN at the pad that non-dithered One-gram needs? Seal and grease drag are not in the Koyo coefficient.
- Is One-gram (0.25 gf step) a meaningful capability given that it depends on a ≤ 1 mN hinge, which the $805 design may not have had physically?
- Is the bench's 8 mm travel limit set by the test objects (2.5–6.5 mm indentation) or by the finger? It decides the minimum series stiffness.

## Items for the integrator

- **[INTEGRATOR]** The frozen bench's `output_dry = 0` is an idealization that favours every non-dithered design, the reference included. Decide whether the final comparison gives both sides a realistic hinge (my suggestion: 4 mN nominal and 14 mN pessimistic, ball bearings under about 41 N) or a flexure.
- `cheap()` devices with index 4, 5, 11 and 12 inherit the reference's gear presliding (motors 16:56). My development rows include them.
- My sweep code accepts only train, tune and development (assertion). No transfer or choice device was used.

## What these checks do not cover

- The bench keeps the reference's in-line bridge force sensor. Every conclusion here assumes an equivalent in-loop force reading at the fingertip. Without one, motor-side friction is fully visible (D).
- Families 6–9 are absent. Side-load coupling (A, section 6) was tested only by injecting a lateral force into a 1 N hold.
- The flexure hinge is represented by a grounded linear spring (`guide_k`) with zero friction. Printed-plastic hysteresis is approximated as a Coulomb dead band (section 11). Creep, out-of-plane compliance, centre shift of a crossed-strip pivot and fatigue are not modelled. The cross-pivot stiffness constant is bracketed, not verified.
- Friction is symmetric. Real worms are direction-dependent. Wear, temperature and lubrication are not modelled.
- Bearing and bushing friction coefficients, process tolerances and the capstan μ are **assumptions**. There are no physical measurements.
- Mostly 16 development devices, with key rows confirmed on 32 tune devices. One-gram is unsupported (7 and 18 reference successes). Bootstrap intervals are in `summary_ci.csv`. No transfer or choice devices were used. Simaudit reports that geared One-gram margins under about 1 gf are not timestep-converged. The gm28 results here move by less than 0.03 gf.

## Reproduce

```sh
# sets: friction backlash efficiency series linear mismatch output outdither sliding preload combo hingeflex mc mcwide arch confirm gain
# optional 4th argument: population (development default; tune or train allowed)
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.mech.sweep friction gm28 16
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.mech.sweep confirm gm28 32 tune
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.refout 16
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.refout_tune
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.mech.candidate_hinge 16
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.summarize
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.handcalc
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.sideload
revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.mech.test_mech
```
