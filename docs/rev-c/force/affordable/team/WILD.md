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

### First result (simulation, 8 development devices, One gram family only)

Integral gain 150 N/(N·s), authority ±50 mN, no help to the macro:

- Non-relaxing objects (devices 3 `index`, 4 `thin`, 5 `hard`): **pass with relative error 0.00–0.02 gf and window ripple 0.07–0.10 gf**, against ±0.25 gf and 2 gf limits. Dither on the same motor reached 0.08 gf mean step error but ~1.2 gf ripple (HOLD.md).
- Relaxing objects (devices 0–2, `wu_a`, `wu_b`, `delayed`): **fail, ripple 3.2–5.8 gf.** The trim saturates at its limit while the object relaxes and the stuck macro then jumps. Raising authority to ±100 or ±200 mN did not help (3/8 → 4/8 → 4/8).
- Falsified: *faster trim gains fix the jumps.* Integral gain 400 and 1,000, with or without proportional gain 0.5, **oscillate**: ripple 40–94 gf at 1,000. The loop is limited by the 170 Hz force filter and the light face dynamics, so the trim cannot be made fast enough to hide macro stick-slip.
- Falsified: *slowly handing persistent trim to the macro (offload 5 or 20 /s) helps.* It drove the macro into continuous stick-slip: 0/8 with ripple up to 18 gf.

Next: a dead band so the macro ignores errors the trim can cover (`trim_band`), which keeps the gear stuck on purpose.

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
