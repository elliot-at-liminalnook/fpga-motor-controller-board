# Mechanical architecture for an affordable finger (Investigator 1, `mech`)

**Status: in progress (16:45 EST 2026-12-16). Sections marked (pending) are still running.**

## Conclusion so far

**Once a force sensor sits in the loop at the fingertip, the cheap motor's Coulomb friction and gear backlash are almost invisible. The transmission's efficiency is not.** In the simulated bench, the gm28 cheap controller kept 0.96 mean retention across the six bench families. That held with motor-side dry friction anywhere from 0.02 N to 0.3 N, and with backlash anywhere up to 130 µm at the pad. Backlash cost retention only above about 0.3 mm: 0.93 at 300 µm, 0.92 at 600 µm and 0.84 at 1.2 mm. Load-proportional friction, which is what an inefficient gear train adds, did the damage. A transmission with 80% efficiency dropped retention to 0.92 even with calibrated compensation, and to 0.85 without it. At 50% efficiency retention was 0.79. A non-backdrivable drive (40% or 25% efficiency) scored 0.58 to 0.73 and lost the squeeze-and-release family almost completely. So the mechanical money should go first to a **backdrivable, efficient (≥ 80–90%) transmission**, such as a capstan, cable or single-stage drive. It should not go to precision gears or anti-backlash parts.

All results are **simulations** on 16 development devices of the frozen bench, unless labelled otherwise. The bench keeps the reference's well-zeroed bridge force sensor. These numbers therefore describe the mechanics *given* a good in-loop force reading. Without one (pure current sensing), the friction is fully visible at the contact (see the hand calculation in D below). One-gram (family 3) has only 7 reference successes in 16 devices, so it is **unsupported** under the protocol (fewer than 24 reference successes). Families 6–9 are not in this bench.

## Terms

- **Pad / contact coordinates.** All forces and displacements are referred to the fingertip contact: newtons (N) and metres along the closing direction. 1 gf = 0.00980665 N.
- **Dry (Coulomb) friction.** A resisting force of fixed size that opposes motion, independent of load. Bench field `world.dry`, in N at the pad.
- **Load-proportional friction / efficiency η.** Gear-mesh friction grows with the transmitted force. The bench uses `per_load = 1/η − 1`, multiplied by the transmitted spring force. Below η = 0.5 the spring can never back-drive the motor. The bench treats this symmetrically, so the real direction-dependent behaviour of a worm gear is only approximated.
- **Backlash (free play).** A dead band in which the motor moves without moving the finger. Bench field `world.gap`, total width at the pad.
- **Series elastic element.** A spring between the motor and the finger link (`world.series`, with optional stiffening `world.curve`). The controller's design constants are `law.spring` and `law.spring_curve`.
- **Retention.** The protocol score: the fraction of the reference's successes that the alternative also achieves, averaged over families (`common.retention`).
- **cal / nom.** "cal" gives the controller the true value of the changed property, as a calibration station would measure it. "nom" keeps the catalogue value.

## Experiments and results (simulation)

Each row changes ONE plant property on top of `common.cheap(case,"gm28")`. Cells give alternative successes / reference successes. The reference scored 16/16 on Touch, Fragile, Hold and Track, 7/16 on One-gram and 14/16 on Squeeze. Code: `revc/force/affordable/team/mech/sweep.py`. Data: `revc/out/affordable/team/mech/<set>_gm28_n16.csv` and `_rows.csv`.

### Motor-side dry friction (gm28 nominal: 0.079 N)

| dry N | cal retention | nom retention | what fails |
|---:|---:|---:|---|
| 0.02 | 0.964 | 0.964 | nothing new |
| 0.08 | 0.964 | 0.964 | — |
| 0.3 | 0.964 | 0.940 | nom: One-gram 5/7 |
| 1.0 | 0.940 | 0.835 | nom: One-gram 1/7 |
| 3.0 | 0.893 | 0.655 | cal: One-gram 4/7. nom: One-gram 0/7, Track 0/16 |

Touch, Fragile, Hold and Squeeze did not change anywhere in the range. That range is 38 times the GM2804's estimated friction. The controller needs to know the friction (calibration) only above about 0.3 N.

### Backlash at the pad (gm28 nominal: 8 µm)

| gap | retention (cal = nom) | what fails |
|---:|---:|---|
| 8, 50, 130 µm | 0.964 | — |
| 300 µm | 0.929 | Squeeze 12/14, One-gram 6/7 |
| 600 µm | 0.918 | Squeeze 10/14, Touch 15/16 |
| 1.2 mm | 0.841 | Squeeze 7/14, Touch 12/16, Fragile 15/16 |

Telling the controller the true gap (`law.takeup`) made no difference at any size. Backlash hurts the families where force passes through zero or reverses (Touch, Squeeze release). This is consistent with the gear never leaving its loaded flank during a steady push.

### Transmission efficiency (load-proportional friction)

| η | per_load | cal | nom | what fails |
|---:|---:|---:|---:|---|
| 0.96 | 0.04 | 0.964 | 0.964 | — |
| 0.8 | 0.25 | 0.917 | 0.845 | One-gram 4/7 (cal), 1/7 (nom) |
| 0.6 | 0.67 | 0.917 | 0.835 | One-gram 5/7 / 1/7 |
| 0.5 | 1.0 | 0.786 | 0.811 | One-gram 0–1/7, Squeeze 10/14 (cal) |
| 0.4 | 1.5 | 0.728 | 0.583 | Squeeze 6/14 / 0/14, Track 8/16 (nom) |
| 0.25 | 3.0 | 0.635 | 0.563 | Squeeze 0/14, One-gram 0/7, Track 13/16 / 6/16 |

Hold (family 4) passed 16/16 in every row. A self-locking drive is good at holding but cannot make the fine release and reversal tasks. **The falsified option is a non-backdrivable worm or lead screw as the only drive for a precision finger.** At 4.5 N, η = 0.8 already adds 1.1 N of friction at the operating point. That is a similar size to 1 N of dry friction, and the two gave similar One-gram losses (4/7 against 6/7 calibrated).

### Series spring, mismatch, output-hinge friction, stick-slip, preload, sensor gain (pending)

## Hand calculations (independent of the bench)

Code: `revc/force/affordable/team/mech/handcalc.py`. Output: `revc/out/affordable/team/mech/handcalc.json`. Tests: `team/mech/test_mech.py` (8 tests, all pass).

### A. Side load couples into normal force through guided blades (calculation, checked by simulation)

A parallel pair of guided blades of length L has transverse stiffness 12EI/L³. An axial (side) load P adds about 1.2P/L of stiffness, the beam-column effect. If force is *inferred from blade deflection* d, the reading gains a bias of **1.2·P·d/L**. For the paused agent's face (2 × 0.002″ steel, L = 18.8 mm) at d = 0.25 mm and P = 1.8 N the bias is 2.93 gf. The exact beam result is 2.89 gf, and the paused agent's elastica in `evidence/blades.csv` gives 2.894 gf. The linear and exact results agree within 3% for P ≤ 1.8 N (test `Blades`).

- **Folded double parallelogram, same net stiffness.** Two stages in series carry +P and −P. The first-order terms cancel and a second-order residual is left. At P = 0.5 / 1.0 / 1.8 N and d = 0.25 mm, the residual is −0.07 / −0.26 / −0.85 gf, against +0.81 / +1.62 / +2.89 gf for single blades. That is 3.4–12 times smaller. Each stage is twice as stiff, so the compressed stage buckles at 3.10 N rather than 1.55 N.
- **A sliding guide is worse.** Coulomb friction μP goes directly into the normal force. With an assumed μ = 0.1 and P = 1.8 N that is 18 gf, six times worse than single blades.
- **Bench check (simulation).** `sideload.py` holds 1 N with the family-4 schedule and applies 1.8 N side load from 0.9 s through rig field `shear` = coupling per newton. The mean hold error was −0.0284 to −0.0291 N for single blades, against a hand value of −0.0284 N, so all 4 devices **fail** Hold (limit 0.02 N mean). For the double parallelogram it was +0.0077 to +0.0084 N, against a hand value of +0.0084 N, so all 4 **pass**. The test tolerance is 0.002 N (`SideLoad`).
- *Does not cover:* this applies only when force is read from guide deflection (a Hall or optical sensor on the face). The bench's in-line bridge reads the face transfer force directly and does not have this coupling. Lift and Slip, where side loads arise, are not in the bench. The beam model is planar and ignores blade twist, out-of-plane loads and manufacturing skew of the blades.

### B. Travel budget sets a floor on a linear series spring (calculation, checked by simulation)

Driven travel at 4.5 N = surface gap (≤ 1.7 mm) + object indentation (`pad·F^power`, 4.17 mm for development device 0) + face compression (about 0.5 mm) + spring stretch F/k. That must stay within the 8 mm limit, which leaves 1.63 mm for the spring. So a **linear spring must be at least about 2,750 N/m**. A 600 N/m linear spring would need 7.5 mm, which is why the reference uses a progressive cable: about 2.7 mm at 4.5 N. Bench check: on family 3, for k = 4,000 and 12,000 N/m, predicted travel matches the simulated motor travel within 20% (test `Travel`). The gap is the face-law approximation and the overshoot.

### C. Stick-slip force jump: hand calculation does NOT predict closed-loop performance (failed hypothesis)

An open-loop motor stuck by static friction Fs behind a series spring jumps, when it breaks free, by a spring-force step of 2Fs(1 − s). Here s is the kinetic-to-static ratio. This step is **independent of spring stiffness** (test `StickSlip` checks it against a direct integration for k = 600 and 6,000 N/m, within 10%). For the gm28 it is 1.6 gf and for the micro gearmotor 121 gf, both far beyond the ±0.25 gf One-gram tolerance. Yet the gm28 bench passed One-gram on 7–8 of the reference's 7 successes at nominal friction, and still passed 6/7 with 1 N calibrated dry friction. The friction-compensating closed loop avoids the open-loop jump. Conclusion: the open-loop quantum is not a useful screen for this controller. The stick-slip set (pending) tests the sliding ratio directly.

### D. Gearing cannot hide friction from a current-sensing force estimate (calculation)

Pad force capacity is τ_max·N/r and pad-referred friction is τ_f·N/r + (1/η − 1)F. Their ratio τ_f/τ_max + (1/η − 1)·F/F_max does not depend on the ratio N/r. For the bench drives (calculation from bench constants): GM2804 0.079 N / (11.3 N/A × 0.9 A) = **0.8% of full force**. FIT0483 micro gearmotor 2.82 N / (90.4 N/A × 0.25 A) = **12.5%**, plus η = 0.6. Without an in-loop force sensor, a current-based force estimate inherits these fractions. Only a direct-drive or quasi-direct-drive motor with low τ_f/τ_max can do without one.

### E. Gear backlash tolerance stack (Monte Carlo, ASSUMED process tolerances)

Model: one spur mesh's backlash = design clearance + tooth thinning of both gears + 2·Δa·tan 20°. Two stages: a driven 6 mm pitch radius with 3:1 downstream, then a 15 mm output gear, with a 35 mm lever. Process tolerances (j0, ±Δa, thinning) are **assumptions**: FDM print 0.1/0.1/0.1 mm, resin or molded 0.04 each, machined 0.02/0.015/0.02 mm.

| process | 5th pct | median | 95th pct (pad backlash) |
|---|---:|---:|---:|
| FDM printed | 560 µm | 857 µm | 1,153 µm |
| resin / molded | 224 µm | 343 µm | 461 µm |
| machined metal | 119 µm | 171 µm | 224 µm |

Combined with the backlash sweep: a printed two-stage train (≈ 0.6–1.2 mm) costs 0.08–0.12 retention. A molded train (≈ 0.3–0.45 mm) costs about 0.03–0.04, and a machined train is nearly free. A cable or capstan stage has no backlash, so its last-stage contribution, the largest term because of the 35/15 lever ratio, disappears.

### F. Spring-rate tolerance (calculation and published tolerance)

k ∝ E·w·t³/L³, so 1σ(k)/k ≈ √(σE² + σw² + 9σt² + 9σL²). 1 mm FDM beam (assumed 10% modulus, 5% thickness scatter): **18%**. 0.005″ 1095 spring-steel shim, listed thickness tolerance ±0.00075″ (±15%; [McMaster-Carr 1095 listing, via search snippet 2026-12-16](https://www.mcmaster.com/spring-steel-shim-stock)): roughly ±45% in k. Stock wire compression springs: **±10% rate** ([Lee Spring engineering notes](https://www.leespring.com/engineering-notes-and-tolerances), published). Without individual calibration, any spring used as the force sensor (series-elastic sensing) is therefore wrong by 10–45%. The sensor-gain sweep (pending) checks what the families tolerate.

### G. Capstan (calculation, ASSUMED friction coefficient)

Euler–Eytelwein: a pretensioned closed cable loop does not slip if (T0 + T/2)/(T0 − T/2) ≤ e^{μθ}. For an output cable tension T = 19.7 N (4.5 N × 35 mm / 8 mm drum) and assumed μ = 0.1: 3 wraps need T0 ≥ 13.4 N, and 1 wrap needs 32.4 N. Pinning the cable to the drum removes the slip requirement altogether. A steel cable 0.3 mm × 100 mm has an axial stiffness of 141 kN/m at an assumed E = 200 GPa, 50 times stiffer than the series spring. Cable compliance therefore does not limit precision.

## Failed hypotheses (preserved)

1. **"An open-loop stick-slip quantum 2Fs(1 − s) predicts One-gram failures."** It predicted 1.6 gf jumps for the gm28 (> 0.25 gf), but the closed loop passed 7/7. Falsified as a screen (C).
2. **"Calibrating the backlash width (`takeup`) recovers backlash losses."** At 300 µm, 600 µm and 1.2 mm, cal and nom retention were identical (0.929, 0.918, 0.841).
3. **"Non-backdrivable drives are acceptable because holding is easy."** Hold passed, but Squeeze fell to 0–6/14 and One-gram to 0/7 for η ≤ 0.4.

## Candidate mechanisms and parts cost

(pending: costed table)

## What these checks do not cover

- The bench keeps the reference's bridge force sensor at the face. All mechanical tolerances above assume that sensor (or an equivalent) closes the loop.
- Families 6–9 are absent. Side-load coupling (A) matters most there.
- Friction models are symmetric. A real worm gear is direction-dependent. Wear, temperature and lubrication changes are not modelled.
- 16 development devices. One-gram is unsupported (7 reference successes). No 95% intervals yet.
- No physical measurements. Process tolerances in E and μ in G are assumptions.

## Reproduce

```sh
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.mech.sweep friction gm28 16   # also backlash, efficiency, series, mismatch, output, sliding, preload, gain, combo
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.handcalc
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.mech.sideload
revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.mech.test_mech
```
