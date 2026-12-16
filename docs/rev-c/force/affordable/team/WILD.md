# Unconventional approaches (Investigator 12, slug `wild`)

**Status: in progress (started 16:28 EST, 2026-12-16).** Conclusion first once results exist.

## Headline

Pending.

## Kill table: unconventional ideas against the hard families

Each row is killed or kept by one decisive number. Code: `revc/force/affordable/team/wild/ideas.py`, output `revc/out/affordable/team/wild/ideas.csv`, hand checks `test_ideas.py`. All rows are **calculations**; published inputs are cited.

| Idea | Decisive number | Verdict |
|---|---|---|
| One wrist force sensor shared by all fingers | Two fingers squeezing one object push the hand with equal and opposite forces, so the wrist sees **0 N of grip force** at any squeeze (Newton's third law). For one finger on a fixture, hand acceleration of only **0.013 m/s²** on a 374 g hand (Aero Hand mass, HANDS.md) fakes 0.5 gf. | **Killed** for Hold/Squeeze/Lift/Slip inside a grasp. Note: families 1–5 and 10 load a single finger against a fixture, so *the bench cannot tell a wrist sensor from a fingertip sensor*. That is a gap in the test, not evidence for the idea. |
| Vision-based tactile sensing (GelSight/DIGIT class) as the force loop | DIGIT runs at 60 frames/s ([DigiTac comparison](https://arxiv.org/pdf/2206.13657)); estimated $15 manufacturing cost at 1,000 units ([Lambeta et al. 2020](https://arxiv.org/abs/2005.14679), published estimate). Worst-case detection = one frame + 10 ms processing (assumed) = **26.7 ms > 15 ms** obstruction limit. Pure-delay 5 Hz tracking error without feedforward ≈ **0.074 N rms vs 0.025 N** allowed. | **Killed** as the force-feedback sensor. Kept as a slow observability channel (slip, contact shape, calibration witness). |
| Shape-memory alloy actuator | Thinnest common wire (37 µm) cycles in about 0.4 s ([US6574958B1](https://patents.google.com/patent/US6574958B1/es), published) → **2.5 Hz < 5 Hz** needed for Track; cooling sets the release speed. | **Killed** as the force actuator. Kept as a slow, zero-holding-power *latch* (see differential pair). |
| Haptic linear resonant actuator (LRA) as fine-force source | It moves an internal mass on a spring; the case only feels m·a, so its **static force is 0 N**. | **Killed** as a force source (a camera autofocus voice coil has the same suspension problem with sub-mm stroke; not evaluated further, unverified). |
| No force sensor: drive a calibrated series spring by motor position | Development device 0 (`wu_a`): at 1 N the series spring travels 1.67 mm but the unknown object indents **2.01 mm**; a controller assuming a rigid object is wrong by **+121 %**. | **Killed**. Some force or spring-deflection measurement at the finger is the minimum hardware for Hold/Squeeze. |
| Electroadhesion or suction to lift | Friction alone needs 3.5 N per side for 360 g at μ = 0.5 and 5.9 N at μ = 0.3, against the 6 N limit. | **Not needed** for family 6 as written; only for μ < 0.3 surfaces (family 7 territory). Kilovolt supplies and porous-surface failure not costed. |
| Open-loop fine actuator (fixed force per amp) | With the macro stuck, only k_contact/(k_contact+k_series) of a trim force reaches the object: **0.43** on a soft object (k_c≈2,000 N/m) to **0.89** on a hard one, at k_series≈2,600 N/m at 4.5 N. A 1 gf request becomes 0.43–0.89 gf, outside ±0.25 gf. | **Killed** open loop. The trim must close on a force reading (Candidate 1). |


## Candidate 1: a frictionless "trim" coil beside the cheapest gearmotor (macro-mini)

**Idea.** Keep the $11.90 FIT0483 gearmotor (the *macro*, strong but sticky) and add a *mini* actuator that has no gears: a $0.52 disc magnet on the distal finger link and a hand-wound coil of about 118 turns, driven by the spare second H-bridge of the DRV8833 that already drives the motor. Gear stiction, the reason the cheap motor fails the one-gram family, is outside the trim's force path. The trim closes on the same filtered force estimate as the macro; it never reads true contact force.

**Why closed loop (calculation).** With the macro stuck, only k_contact/(k_contact+k_series) of the trim force reaches the object: 0.43 on soft objects to 0.89 on hard ones (kill table). An integral law on the force reading removes that dependence.

**Force constant (calculation, `coil.py`, check `test_coil.py`).** A 6.35 × 3.18 mm N52 disc (K&J D42-N52, [$0.52 listing](https://kjmagnetics.com/d42-n52-neodymium-disc-magnet), snapshot date uncertain) inside a 3.6–4.6 mm radius, 3 mm long AWG36 coil gives **0.47–0.48 N/A** with the coil centred 0–1 mm past the magnet face, falling to 0.34 N/A at 2 mm and 0.24 N/A at −1 mm. Resistance about 4.1 Ω. ±50 mN needs ≈0.10 A (0.05 W); a typical ±2 gf correction needs 7 mW. Assumed and **unverified**: Br = 1.45 T for N52, AWG36 pitch 0.14 mm and 1.36 Ω/m. The field model reproduces a point dipole within 0.5 % at 60 mm (test). The force constant changes by 2× over ±1.5 mm and changes sign if the coil crosses the magnet's mid-plane: the mechanical layout must keep the relative stroke on one side (coil on the motor-side carrier, magnet on the distal link, stroke = series-spring deflection ≤ ~3.5 mm).

**Electronics (source).** [TI DRV8833](https://www.ti.com/product/DRV8833): 2 full bridges, 2.7–10.8 V, 1.5 A RMS per bridge (PWP package). One bridge runs the motor, the other the trim: no extra driver. No current sense is needed because the force loop closes on the force reading; coil resistance drift only changes loop gain.

**Simulation setup.** Copy of the frozen bench in `team/wild/sim/` (include path changed; trim added to `Candidate::step` in `control.hpp`; new law fields `trim*`, rig fields `trim_tau/noise/gain`, readout `trim_N`). The trim force enters the plant through the existing `external` input on the distal link, so it acts frame-to-finger. With the trim off the copy reproduces the frozen bench exactly (`test_trim.test_copy_identical`). Loader `team/wild/bench.py` (copied from the control investigator's loader).

### Frozen result (simulation, 72 devices: 24 train + 24 tune + 24 development)

Settings frozen at 17:15 (`trim.BEST`, version v6): authority ±0.15 N, integral gain 150 N per N·s, acts only on requests ≥ 0.5 N that have stayed within 0.15 N of their 12.5 ms low-pass for 50 ms, engages once |error| < 3 mN or after a further 150 ms, and the macro then ignores errors below 5 mN plus any trim beyond 70 % of authority. All devices were used at some point during tuning, so **these are development numbers, not an unseen test**. Reference sensor, cable and face are kept (see the team README caution); only the motor, controller and trim differ from the reference.

| Variant (FIT0483 macro) | Mean retention [95 % CI] | Touch | Fragile | One gram | Hold | Squeeze | Track |
|---|---:|---:|---:|---:|---:|---:|---:|
| Reference ($805 hinge), successes | — | 72 | 72 | 35 | 72 | 57 | 72 |
| Plain mode-4 controller | 83.4 % [81.3, 85.6] | 72 | 70 | 3 (9 %) | 72 | 54 | 72 |
| + dither (previous agent) | 90.1 % [86.8, 93.3] | 72 | 70 | 28 alt, 17 kept (49 %) | 72 | 54 | 72 |
| **+ trim** | **91.8 % [88.2, 95.0]** | 72 | 70 | 32 alt, 21 kept (**60 %**) | 71 | 54 | 72 |
| + trim, force constant −30 %, 1 ms lag, 0.2 mN noise per frame | 91.8 % | same | | | | | |
| Gear friction ×3, + dither | 57.3 % [54.5, 59.9] | 68 | 67 | 0 | 72 | 32 | **0** |
| Gear friction ×3, + trim | **70.7 % [66.6, 74.8]** | 68 | 67 | 7 | 72 | 23 | **57** |

Counts are reference successes kept by the alternative, except where "alt" gives the alternative's own successes. Files: `revc/out/affordable/team/wild/trim_pooled.csv`, per-population `trim_summary_<pop>24.csv`, per-device `trim_<pop>24_<variant>.csv`.

What this shows:

1. **On a nominal gear train the trim ties dither** (91.8 vs 90.1 %, intervals overlap). One gram rises from 49 to 60 % of reference successes, still **below the 75 % per-family floor**, so neither is a 90 % match under the protocol. One-gram support is 35 reference successes (≥ 24, supported).
2. **The trim's advantage is robustness.** Tripling the gear train's dry and load-proportional friction (plant only; the controller keeps its nameplate guesses) drops dither to 57 % and kills Track (0/72); the trim keeps 71 % and 57/72 Track. Dither needs the gear to move a little every cycle; the trim does not move the gear at all.
3. **Trim imperfections do not matter**: a 30 % low force constant, a 1 ms lag and force noise change no outcome, because the loop closes on the force reading.
4. On the 35 One-gram cases the reference passes (all three populations), the median window ripple (peak-to-peak force inside a 45 ms window) is **0.11 gf with the trim**, 0.25 gf for the reference, 1.17 gf plain and 1.44 gf with dither; median relative step error 0.024, 0.022, 1.13 and 0.099 gf. The tail is bad: the trim's 90th-percentile ripple is 12.9 gf (relaxing materials, below). The trim does not vibrate the gear; dither does by design (brush wear: open question in HOLD.md).
5. The adversary found dither does not transfer (5/16 One gram on transfer devices). **The trim has not been run on transfer or choice devices**; that is for the integrator or adversary.

**Hand calculation and check (test_trim.py).** With the macro stuck, a 1 gf contact step needs a trim change of 1 gf / T, T = k_contact/(k_contact + k_series + k_guide), from the device's series spring (600 N/m + 7×10⁵ N/m² curve, about 2,600–2,900 N/m at 4.5 N), face (≈20,000 N/m) and power-law pad. On the 6 of 16 development devices where the motor moved < 0.1 µm, simulation and hand calculation agree within 1.5 % (e.g. device 15: 2.964 vs 2.922 gf; device 4: 1.53 vs 1.533 gf); the test fails beyond 5 %. On the other 10 devices the macro moved 1.4–11.6 µm and the hand calculation does not apply. A second check confirms the copied bench reproduces the frozen bench bit for bit with the trim off.

### The trim does not rescue a cheap sensor (simulation, 24 development + 24 tune devices)

The trim closes on the force reading, so it inherits the sensor's errors. Using the sensing investigator's cheapest passing sensor model, `hall_mlx_x2_stop` (two MLX90393 Hall chips on a steel spring; their values copied at 16:53: 0.22 gf noise per 1.3 ms conversion, 0.65 ms latency, 2 mN hysteresis, gain 0.995 and the opposite-sign 1.005):

| FIT0483 with Hall sensor | development | tune |
|---|---:|---:|
| + dither, gain 0.995 | 84.3 % | 83.2 % |
| + trim, gain 0.995 | 84.6 % | 83.9 % |
| + dither, gain 1.005 | 82.5 % | 86.4 % |
| + trim, gain 1.005 | 86.0 % | 84.6 % |

Squeeze is the limiting family (60–84 %). On development devices 0–11 with dither the failures come from the gentle hold *after* the 4 N excursion (tail errors 0.32–0.62 gf against ±0.5 gf, consistent with the 2 mN hysteresis) and one 4.48 N peak. A fine actuator cannot fix a reading that is wrong. **Conclusion: with cheap sensing, the sensor, not fine actuation, sets the ceiling.**

### Price of the trim (allowances unless cited)

| Item | $ |
|---|---:|
| N52 disc 6.35 × 3.18 mm ([K&J D42-N52](https://kjmagnetics.com/d42-n52-neodymium-disc-magnet), listing snapshot, date uncertain) | 0.52 |
| ~3.2 m AWG36 magnet wire (allowance) | 0.30 |
| Printed coil former and magnet seat (allowance) | 1.00 |
| Leads and connector (allowance) | 0.50 |
| Driver: spare second bridge of the DRV8833 already driving the motor ([TI](https://www.ti.com/product/DRV8833): 2 bridges, 1.5 A RMS each, PWP) | 0.00 |
| Winding, fitting and a 2-point force-constant check, 15 min at $45/h (allowance) | 11.25 |
| **Trim total** | **≈13.57** |

Compare: dither $0 of hardware but unknown brush and gear wear; the earlier commercial speaker correction actuator $118.63 (COST.md). The trim needs no current sensor. It does need firmware: one more integrator and the scheduling above (counted by the embedded investigator).

### Failures along the way (all preserved in `revc/out/affordable/team/wild/v1`–`v5`)

- **Open-loop trim** (fixed force per amp): transmissibility 0.43–0.89 (calculation): killed.
- **Faster trim**: integral gain 400 and 1,000, with or without proportional gain 0.5, oscillated with 40–94 gf window ripple (8 development devices). The 170 Hz force filter and light face dynamics cap the trim's speed.
- **Handing persistent trim to the macro** (offload 5 or 20 /s): continuous macro stick-slip, 0/8 One gram, ripple to 18 gf.
- **Large macro dead band** (0.5 N, macro moves only for trim hand-over): ripple 21–128 gf, 0/10.
- **Dead band 0.01 N with trim always on** (v1): broke Touch (18/24), Fragile (9/24) and Squeeze (5/24) on development devices because the trim acted on gentle and transient requests. Fixed by acting only on held requests ≥ 0.5 N.
- **A scheduler bug** (v2) anchored the set-point detector at the first ramp crossing; its apparently better development score (94.2 %) came partly from the macro making the step. Preserved in `v2/`, not used.
- **Trim engaged before the macro settled** (v4): a 6.7 Hz macro–trim limit cycle in Hold on two `thin` training devices (±0.06 N) and Squeeze plateau errors to 0.107 N. Fixed by the 3 mN engage condition (v5), which in turn starved the trim under high friction until the 150 ms wait was added (v6).
- **Coarse motor encoder**: the trim does not remove the need for a fine motor encoder. At 4× coarser resolution One gram held (trim 5/10, dither 4/10 of reference-success devices) but at 16× Touch fell to 2/10, Squeeze 0–1/10 and Track 0/10 for both: the macro's approach and damping use the encoder.
- **Relaxing materials** (`wu_a`, `wu_b`, `delayed`) still fail One gram with every variant except the reference: the object keeps relaxing, the macro must keep moving, and its stick-slip jumps (3–6 gf) are faster than the trim can follow.

## Candidate 2: one motor and one sensor for two opposed fingers (differential pair)

**Conclusion (calculation): sharing a motor is worth almost nothing once the motor is a $11.90 gearmotor; sharing pays only if an expensive force sensor is shared, and that sensor then sits behind a pulley whose friction blurs the one-gram family.**

*Differential* here means a floating idler pulley (or whiffletree, a balance bar) between one motor and two fingers. In a pinch the object is in equilibrium, so both fingers press equally (Newton's third law); a single tension sensor on the idler axle measures the sum T_A + T_B exactly, because bearing friction is internal to the pulley.

- Grip equality: idler ball-bearing friction (friction coefficient 0.0015, the general SKF value for deep-groove bearings; 2.25 mm bearing radius over a 5 mm pulley, assumed geometry) unbalances the two cable tensions by **0.13 % of tension: 0.14 gf at 1 N, 0.62 gf at 4.5 N, 0.83 gf at 6 N**. For lifting this is equal force for free. The earlier study priced equal force at $611 per pair (COST.md, LEVEL).
- Single-finger tasks need the other finger locked (a latch per finger: $4 allowance; a slow SMA wire latch is one place SMA's 2.5 Hz is harmless).
- The axle sensor sees the sum. When finger B is latched, the tension it carries follows A's only to within that 0.13 % friction band, about ±0.6 gf at 4.5 N. That is wider than the ±0.25 gf one-gram tolerance, so **a shared sensor likely fails family 3**. This is unsimulated (calculation).
- Cost per finger: hardware saving = (motor + driver + sensor − $8 differential)/2 − $4 latch. With the $11.90 FIT0483 ([DFRobot, observed 2026-12-16](https://www.dfrobot.com/product-1433.html)) and a $2.03 DRV8833 (aggregator listing of DigiKey 296-29434-6-ND, approximate): **$3.97 saved with a $10 sensor, $29 with a $60 sensor, $59 with a $120 sensor.** If the sensor is per finger, sharing the motor alone saves about −$1 (it costs money).
- Capability lost and not scored by the protocol: the two fingers cannot move independently, the object position along the closing axis is undriven (one free degree of freedom that needs a damper or brake), and independent finger gaiting is impossible.

**Verdict: killed on cost** for the cheap-sensor architectures the team is converging on. Revisit only if no cheap sensor reaches the hold/squeeze accuracy and an expensive bridge must be kept: then share the *sensor* through a design that keeps the pulley out of the measurement path.

## Failed hypotheses

Pending.

## What these checks do not cover

Pending.

## Reproduce

Pending.
