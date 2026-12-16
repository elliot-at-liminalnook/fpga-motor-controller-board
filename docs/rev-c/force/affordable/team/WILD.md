# Unconventional approaches (Investigator 12, slug `wild`)

**Status: final, 18:00 EST 2026-12-16.** All results are simulation or calculation on the team bench; nothing was built or measured. Prices are listings or allowances as labelled.

## Headline

**No unconventional idea found here closes the One-gram gap, but two cheap tricks make cheap hardware much more forgiving, and most of the exotic ideas die on one number.**

1. **Macro-mini trim (kept, robustness tool, ≈ $13.6 per finger installed).** A gearless magnet-and-coil "trim" beside the $11.90 FIT0483 gearmotor, closed on the force reading, scores 91.8 % [88.2, 95.0] retention on 72 development-use devices against 90.1 % for dither (a tie), and **the adversary reproduced it on 48 unseen transfer devices: 90.2 % vs 89.9 %**. Its value is robustness: with gear friction tripled the trim keeps **70.7 % (transfer 71.3 %)** against dither's **57.3 % (57.6 %)**, because dither needs the gear to move and the trim does not. On the bench's `gm28` drive with tripled friction the trim restores 95.8 % from 85.8 %. One gram stays at 60 % retained, **below the 75 % floor**: the remaining failures are relaxing objects, which the macro must still follow.
2. **Dual-range force pickup (kept, sensor-cost tool, not priced).** A soft sensing stage that bottoms on a hard stop at 0.2 N carries hysteresis in proportion to 0.2 N rather than the 5 N full scale. In the bench (hysteresis only varied), a material with ±10 mN hysteresis at full scale drops the `gm28` finger from 95.8 % to 74.4 % (Squeeze 0/20); the same material split at 0.2 N gives back **95.8 % (development), 89.7 % (tune) and 89.4 % (train), equal to the ±2 mN baseline on every population.** This could let a cheaper, more hysteretic flexure (printed or plastic) serve Fragile and the gentle Squeeze tail. Hold and One gram still need the main stage's hysteresis ≤ ~10 mN. The low stage's extra compliance was only bounded (a linear 4,000 N/m spring at all forces costs 6.6 points for single and dual stages alike); its true cost is unknown.
3. **Killed with numbers:** wrist-only sensing (0 N of grip visible), vision tactile (26.7 ms > 15 ms), SMA (2.5 Hz < 5 Hz), LRA (0 N static), sensorless series spring (+121 % error), open-loop trim (0.43–0.89 transmissibility), one-motor differential pair (saves $4–$29 but loses individual finger force), coarse encoder plus trim (Touch 2/10 at 16× coarser).
4. **The trim does not rescue a cheap sensor.** With the sensing investigator's two-Hall model the trim scores 84–86 %, the same as dither: once the reading is wrong, a finer actuator only follows the wrong reading.
5. **On the leading N20 + capstan drive** (72 devices, frozen trim settings): trim 92.5 % vs dither + creep 93.6 % nominal (tie); at friction ×1.5 trim 93.8 % vs 89.9 %; at ×3 trim 79.5 % vs 65.2 %. With the leader's priced bridge cell: 92.2 % vs 93.1 % nominal, 92.9 % vs 88.7 % at ×1.5. The trim and the creep term do not add.

**For the $150 target** the trim is an optional ≈ $13.6 robustness add-on to any geared design (it roughly halves the retention lost when gear friction rises, rather than raising nominal capability), and the dual-range idea is a possible way to cheapen the sensor. Neither changes the tier answers in ECON.md. The trim was checked on the leader's drive with the reference sensor and with the sensing investigator's priced cell model, not with the leader's hinge or free-air tare.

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

**Force constant (calculation, `coil.py`, check `test_coil.py`).** A 6.35 × 3.18 mm N52 disc (K&J D42-N52, [$0.52 listing](https://kjmagnetics.com/d42-n52-neodymium-disc-magnet), snapshot date uncertain) inside a 3.6–4.6 mm radius, 3 mm long AWG36 coil gives **0.47–0.48 N/A** with the coil centred 0–1 mm past the magnet face, falling to 0.34 N/A at 2 mm and 0.24 N/A at −1 mm. Resistance about 4.1 Ω. ±50 mN needs ≈0.10 A (0.05 W); a typical ±2 gf correction needs 7 mW. The frozen settings allow ±0.15 N (0.31 A, 0.41 W while saturated); the largest rms trim force seen over One-gram and Squeeze runs was 0.072 N (0.094 W; `ideas.trim_heat`). Assumed and **unverified**: Br = 1.45 T for N52, AWG36 pitch 0.14 mm and 1.36 Ω/m. The field model reproduces a point dipole within 0.5 % at 60 mm (test). The force constant changes by 2× over ±1.5 mm and changes sign if the coil crosses the magnet's mid-plane: the mechanical layout must keep the relative stroke on one side (coil on the motor-side carrier, magnet on the distal link, stroke = series-spring deflection ≤ ~3.5 mm).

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

### A stronger trim (v7): better nominal score, but too hot for this coil and loses the robustness

Tuned 17:35–17:45 on the One-gram reference successes of development and tune only: authority ±0.5 N, integral gain 300, no hand-over to the macro, active only on held requests ≥ 2 N (below 2 N it broke Hold and Track: 22/24 and 21/24). Training devices were not used to choose v7.

| Variant (72 devices pooled unless noted) | Retention [95 % CI] | One gram alt, retained | Squeeze | Track |
|---|---:|---:|---:|---:|
| trim v6 (frozen) | 91.8 % [88.2, 95.0] | 32, 60 % | 54/57 | 72 |
| **trim v7** | **94.0 % [91.1, 96.8]** | 35, 69 % | 56/57 | 72 |
| trim v7, force constant +30 % | 95.0 % [92.1, 97.6] | 36, 74 % | 56/57 | 72 |
| trim v7, force constant −30 %, lag, noise | 92.3 % | 32, 60 % | 55/57 | 72 |
| trim v7, friction ×3 | 53.1 % | 7, 17 % | 23/57 | **0** |
| *train only (not used for v7):* v6 / v7 / dither | 89.1 / 91.7 / 88.4 % | 58 / 58 / 50 % | 16 / 18 / 16 of 18 | 24 |

Reading:
- On training devices v7's One-gram gain vanishes (58 % for both); the gain there is in Squeeze. The development/tune One-gram gain is partly tuning to those devices.
- **v7 depends on its force constant** (60 % to 74 % One gram over ±30 %), unlike v6. A stronger loop sits nearer instability: integral gain 400 already oscillated (ripple 300+ gf on device 4 `thin`).
- **Heat (calculation, `ideas.trim_heat`).** Over the One-gram and Squeeze runs on 24 development devices the trim's rms force is at most 0.072 N for v6 and 0.284 N for v7. With the 0.475 N/A, 4.12 Ω coil: **v6 0.094 W** (about 14 K steady rise at an assumed 150 K/W), **v7 1.47 W** (about 220 K, and 10 K/s with no cooling in 0.36 g of copper). v7 needs a coil with roughly 4× the motor constant (about 14× the copper volume, scaling assumption); not designed or priced.
- Turning the trim off below 2 N removed its friction robustness (Track 0/72 at friction ×3). A two-level schedule (v6 below 2 N, v7 above) needs a rebuild and was not tried.

**Verdict: v6 stays the recommended setting.** v7 is evidence that more trim authority buys Squeeze and some One gram, at a heat and stability cost.

### Trim on the leading drive, and with the control investigator's creep term (simulation, 72 devices)

The integrator's leading drive (17:24) is the motors investigator's N20 10:1 motor + 10:1 capstan + motor-shaft encoder with 3 N dither (`team/motors/drives.py`, imported read-only). The control investigator's *creep term* (a second integrator for relaxing objects, `creep_ki` 1600, `creep_max` 0.001, bulletin 17:31) was copied into a separate copy, `team/wild/sim2`, so that others using `team/wild/sim` are not disturbed (`bench2.py`; `test_sim2.py` shows it is bit-identical with the creep term off). Reference sensor, cable and face kept; trim settings are the frozen v6, chosen before these runs. Pooled development + tune + train (`revc/out/affordable/team/wild/leader/pooled.csv`):

| N20 + capstan drive | Retention [95 % CI] | One gram alt, retained | Squeeze | Track |
|---|---:|---:|---:|---:|
| dither 3 N | 89.8 % [86.5, 92.8] | 27, 46 % | 53/57 | 72 |
| dither 3 N + creep (leader) | **93.6 % [90.4, 96.5]** | 34, 69 % | 53/57 | 72 |
| trim, no dither | 92.5 % [89.2, 95.6] | 33, 63 % | 54/57 | 71 |
| trim + creep (creep reset while trim engaged) | 90.7 % [86.9, 94.1] | 32, 60 % | 51/57 | 72 |
| friction ×1.5, dither + creep | 89.9 % [86.7, 93.0] | 17, 49 % | 54/57 | 70 |
| **friction ×1.5, trim** | **93.8 % [91.1, 96.4]** | 33, 66 % | 56/57 | 72 |
| friction ×3, dither | 66.6 % | 5, 14 % | 55/57 | 0 |
| friction ×3, dither + creep | 65.2 % | 2, 6 % | 55/57 | 0 |
| **friction ×3, trim** | **79.5 % [75.9, 83.1]** | 21, 37 % | 52/57 | 43 |

Reading:
- **Nominal gears: tie** (93.6 vs 92.5 %, intervals overlap). The creep term is the better One-gram fix on a nominal drive.
- **The trim and the creep term do not add.** Without an interlock they fight (FIT0483: trim + creep 84.2 % = creep alone; the creep term moves the macro and the trim saturates against it). With the creep term reset while the trim is engaged the result is about the trim alone.
- **With friction off-nominal the trim wins**: ×1.5 (the motors investigator found a fixed dither fails from ×1.4) keeps 93.8 % against 89.9 %; ×3 keeps 79.5 % against 65 %. So the trim is an alternative to measuring each unit's dither band and re-measuring it as gears wear, at ≈ $13.6 per finger. Whether that trade is worth it is an econ question (calib prices the band test at zero labour).
- The creep term on the FIT0483 alone does not help (development 84.2 %, One gram 1/10), agreeing with the motors investigator (17:35).

**Coil reaction through the gears (sim2 `rig.trim_mount=1`).** In a real finger the coil sits on the motor output, so its reaction (up to ±0.15 N) pushes back through the gear train's friction rather than into the frame. I added that reaction to the motor-side force in my sim2 copy (`plant.hpp`, `wild_reaction`). It moves the motor by up to 32 µm on development device 0, but no outcome changes: leader drive 92.7 % vs 92.5 % nominal, 93.8 % vs 93.8 % at friction ×1.5, 79.7 % vs 79.5 % at ×3 (72 devices); FIT0483 94.2 / 92.3 / 89.1 % on development / tune / train, the same as frame-mounted. The macro's own force loop absorbs the reaction. `test_sim2.py` checks that the reaction reaches the motor.

**With the leader's priced sensor** (sensing investigator's `bridge_cal`: Phidgets-class bar + preamp + ADC model, gain 0.995 and the flipped 1.005; `sensing.candidates.apply`, read-only), 72 devices pooled:

| N20 + capstan + `bridge_cal` | Retention, gain 0.995 | gain 1.005 | One gram retained |
|---|---:|---:|---:|
| dither 3 N + creep | 93.1 % [90.0, 96.1] | 92.7 % | 66 % |
| trim | 92.2 % [88.8, 95.4] | 92.0 % | 63 % |
| friction ×1.5, dither + creep | 88.7 % [85.6, 92.0] | — | 49 % |
| friction ×1.5, trim | **92.9 % [90.0, 95.6]** | — | 66 % |

Same pattern with the priced cell: a tie on nominal gears, the trim holds up when friction drifts (One gram 66 % vs 49 % at ×1.5). Neither passes the One-gram 75 % floor.

**Late force readings (the adversary's 17:51 attack, `rig.latency` in 50 µs ticks), leader drive, 72 devices:**

| Added latency | dither 3 N | dither + creep | trim (v6, gain 150) | trim, gain 50 |
|---|---:|---:|---:|---:|
| 0 | 89.8 % | 93.6 % | 92.5 % | — |
| 2 ms | — | 94.7 % | 92.3 % (Track 67/72) | — |
| 5 ms | 90.5 % | 89.8 % | **82.1 %** (Hold 62/72, Track 38/72) | **91.0 % [88.0, 93.9]** (Track 61/72) |

The trim's integral loop is the most delay-sensitive part: at 5 ms it rings and loses Hold and Track. Its integral gain must be set for the sensor's known latency; gain 50 (chosen on development devices from {50, 75}) restores 91.0 % pooled and 93.1 % on train (not used for the choice), against 90.0 % for dither + creep on train. Latency is a design constant, so this is a declared setting, not hidden information. **Requirement for the trim: force-reading latency known to about ±1 ms and the gain scheduled on it** (the 1 ms resolution is a guess; only 0, 2 and 5 ms were run).

### Adversary reproduction on unseen devices

The adversary ran the frozen settings on 48 **transfer** devices with my bench copy (bulletin 17:25): trim 90.2 % [85.7, 94.2], One gram 60 %, Squeeze 85.4 %; dither on the same bench 89.9 % [85.8, 93.9], One gram 56 %. Friction ×3: trim 71.3 % [66.0, 76.5] (Track 77 %, One gram 20 %) vs dither 57.6 % (Track 0 %, One gram 0 %). Their first chunk hit 96 simulator exceptions because I rebuilt my bench copy mid-run (17:22); their rerun was clean. **Lesson: pin build hashes and count exceptions separately from task failures.**

### Trim on the bench's `gm28` drive (simulation, 24 development devices)

| `gm28` drive (motors.py) | Retention | One gram (alt, retained) |
|---|---:|---:|
| as modelled | 95.8 % | 11, 80 % |
| + trim | 95.8 % | 12, 80 % |
| friction ×3 | 85.8 % | 2, 20 % |
| friction ×3 + trim | **95.8 %** | 12, 80 % |

The trim adds nothing on a nominal low-friction drive and recovers all of the loss when its friction triples. Only 10 reference One-gram successes here: unresolved for that family.

## Candidate 3: a dual-range force pickup

**Idea.** Spring hysteresis is roughly a fixed fraction h of the force the spring carries. A single 5 N flexure with h = 0.2 % has a ±10 mN loop. If a soft first stage carries only forces below R_low and then bottoms on a hard stop (the main stage reads above that), the first stage's loop is h × R_low.

**Hand calculation (`ideas.dual_range`, `test_ideas.py`).** The sensing investigator's sweep (`sensing/sweep_memory.csv`, `gm28`, 24 development devices) shows Squeeze 19/24 at ±2 mN and 1/24 at ±5 mN. To keep the low stage at ±2 mN: R_low ≤ 2 mN / h, i.e. **0.2 N for h = 1 %**, 0.67 N for 0.3 %. A single 5 N stage would need h ≤ 0.04 %.

**Simulation (`dual.py`, own bench copy with a second hysteresis loop in `sim/measure.hpp`; only the hysteresis changes, noise, gain and compliance are the reference's).** Retention, `gm28` drive:

| Full-scale hysteresis | single stage (dev / tune / train) | dual, low stage 0.2 N (dev / tune / train) | dual, 1.5 N (dev) |
|---|---|---|---|
| ±2 mN (baseline) | 95.8 / — / 89.4 % | — | — |
| ±5 mN | 80.8 % (Squeeze 1/20) | 95.8 % | — |
| ±10 mN | 74.4 / 68.2 / 65.3 % (Squeeze 0) | **95.8 / 89.7 / 89.4 %** | 94.2 % |
| ±20 mN | 61.0 % (Fragile 0, Squeeze 0) | 93.5 / 88.4 % (Hold 22–23/24, One gram 7) | 78.3 % (Squeeze 0) |
| ±30 mN | — | 67.5 % (Hold 0, One gram 1) | — |

FIT0483 with dither: ±10 mN single 71.1 % → dual 0.2 N 90.8 %; ±20 mN dual 86.4 % (Hold 20/24).

**Reading.** The low stage fixes Fragile and the gentle Squeeze tail completely. Hold (1 N) and One gram (4.5 N) are read by the main stage and fail once its loop exceeds about ±10–20 mN. `test_dual.py` checks the predicted threshold on 8 devices (Squeeze ≤ 1 success at ±10 mN single and at ±20 mN with a 1.5 N low stage, ≥ baseline − 1 at ±10 mN with 0.2 N).

**Why it is physical, and the bench's assumption.** The bench's hysteresis term is a fixed ±memory loop that saturates after a 0.2 N reversal; what hurts Squeeze is the error left in the reading after the 4 N excursion, read during the gentle tail. A stage that bottoms at 0.2 N never sees the 4 N excursion, so its after-effect scales with 0.2 N. That rests on hysteresis scaling with the load a flexure has carried, an assumption shared with the sensing investigator's model, not a measurement.

**Compliance is the price, and it was only bounded.** The low stage must deflect to be read: stiffness k_low = 0.2 N / stop gap. With a Hall position noise of about 0.2 µm (calculation from sensing's `hall_x2_stiff`: 0.31 gf at 15 N/mm), a 50 µm gap gives k_low = 4,000 N/m and 0.8 mN (0.08 gf) noise. The bench cannot model a spring that goes stiff at a stop without changing the shared plant, so I used the sensing investigator's *linear* sensing-spring compliance at every force (pessimistic: the real stage is stiff above 0.2 N):

| Linear compliance added (N/m) | ±2 mN single stage | ±10 mN dual 0.2 N |
|---:|---:|---:|
| none | 95.8 % | 95.8 % |
| 4,000 | 89.2 % (Squeeze 13/20) | 89.2 % (tune 78.9 %) |
| 1,500 | 73.3 % | 75.0 % |
| 600 | 54.9 % | 59.0 % |

At each compliance the dual stage matches the low-hysteresis single stage, so the hysteresis benefit survives; the compliance cost is separate and its true size (somewhere between the "none" and the linear row) is **unknown**. A gap of 50 µm or less is a tight tolerance for a printed part (not checked).

**Not covered.** The stop impact, the hand-over between two readings and the second sensor's noise and price are not modelled. Cost guess (allowance): one more Hall chip $2.13 + spring and stop $0.70.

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

- A fine gearless trim lets the cheap gearmotor pass One gram (no: 60 % retained, relaxing materials still need macro motion).
- The trim beats dither on nominal gears (no: tie within confidence intervals, development and transfer).
- A faster trim (integral gain 400–1,000) is better (no: oscillates, 40–94 gf ripple).
- Offloading persistent trim to the macro helps (no: continuous stick-slip, 0/8).
- The trim relaxes the motor-encoder requirement (no: at 16× coarser Touch 2/10, Track 0/10).
- The trim compensates a cheap Hall sensor (no: 84–86 %, same as dither).
- A wrist sensor can replace fingertip sensors (no: 0 N grip visible in a two-finger grasp; the bench cannot test it).
- Vision tactile can close the force loop (no: 26.7 ms latency, 0.074 N rms delay-only tracking error).
- SMA or LRA can be the fine actuator (no: 2.5 Hz; 0 N static).
- Sensorless series spring (no: +121 % error on a soft object).
- One motor and sensor for two fingers saves money (barely: $4 with a $10 sensor, and individual finger force is lost; killed on cost).
- The trim is insensitive to force-reading delay (no: at 5 ms the frozen gain loses Hold and Track, 82.1 %; a lower declared gain restores 91.0 %).
- Trim and the control investigator's creep term add up (no: they fight unless interlocked, and then the result is the trim alone).
- A stronger trim (v7, ±0.5 N) raises One gram on unseen devices (no: train One gram unchanged at 58 %; 1.47 W coil heat).
- A wide (1.5 N) low stage in the dual-range pickup is enough (no: 78 % at ±20 mN).

## What these checks do not cover

- **No physical evidence.** Every number is a calculation or simulation. Magnet Br (1.45 T), wire pitch and resistance are assumed, not taken from a datasheet.
- **Trim mounting** was simulated only as a force pair between the motor output and the distal link (sim2). Coil-to-magnet misalignment, the force constant's change with stroke (2× over ±1.5 mm, `coil.py`) and the magnet's mass on the distal link were not.
- **Families 6–9** are not in the bench; neither idea was run in the manipulation model.
- **One gram** support: 35 reference successes pooled (resolved) but 10–13 per population (unresolved per population).
- **The trim was tuned on all 72 devices used here**; only the adversary's transfer run is unseen.
- **Leader design.** The trim was run on the leader's drive (N20 + capstan) with the reference sensor and with `bridge_cal`, keeping the reference cable and face; not with the leader's free-air tare or hinge, and not on transfer devices. The dual-range pickup was not run on the leader.
- **Dual-range compliance, stop impact and second-sensor noise** are not modelled.
- **Geared stick-slip is chaotic** in this bench (simaudit): single-device outcomes are not repeatable predictions; only population rates are meaningful.
- **Wear, temperature and coil heating** (≤ 0.05 W) are not modelled.

## Reproduce

From the repository root (`R=revc/force/affordable/team`):

```
$R/run python3 -B -m revc.force.affordable.team.wild.bench          # build own sim copy (~6 s)
$R/run python3 -B -m revc.force.affordable.team.wild.ideas          # kill table -> ideas.csv
$R/run python3 -B -m revc.force.affordable.team.wild.coil           # coil force constant -> coil.csv
for p in development tune train; do for v in reference micro micro_dither micro_trim micro_trim_bad micro_fric3_dither micro_fric3_trim; do
  RTIMEOUT=120 $R/run python3 -B -m revc.force.affordable.team.wild.trim one $v 24 $p; done; done
$R/run python3 -B -m revc.force.affordable.team.wild.trim pooled    # -> trim_pooled.csv
for v in gm28 gm28_trim gm28_fric3 gm28_fric3_trim; do RTIMEOUT=120 $R/run python3 -B -m revc.force.affordable.team.wild.trim one $v 24 development gm28; done
for v in micro_hall_dither micro_hall_trim micro_hallflip_dither micro_hallflip_trim; do RTIMEOUT=120 $R/run python3 -B -m revc.force.affordable.team.wild.trim one $v 24 development; done
RTIMEOUT=120 $R/run python3 -B -m revc.force.affordable.team.wild.dual gm28 0.01 0.2 development        # args: motor memory_N dual_N pop n [beam_k]
for v in micro_trim7 micro_trim7_hi micro_trim7_lo micro_fric3_trim7; do RTIMEOUT=120 $R/run python3 -B -m revc.force.affordable.team.wild.trim one $v 24 train; done
$R/run python3 -B -m revc.force.affordable.team.wild.bench2         # sim2 = trim + copied creep term
for p in development tune train; do for v in d3 d3_creep trim trim_creep fric1.5_d3_creep fric1.5_trim fric3_d3 fric3_d3_creep fric3_trim; do
  RTIMEOUT=150 $R/run python3 -B -m revc.force.affordable.team.wild.leader $v $p; done; done
for p in development tune train; do for v in cell_d3_creep cell_trim cell_flip_d3_creep cell_flip_trim cell_fric1.5_d3_creep cell_fric1.5_trim; do
  RTIMEOUT=150 $R/run python3 -B -m revc.force.affordable.team.wild.leader $v $p; done; done
for p in development tune train; do for v in lat100_d3 lat100_d3_creep lat100_trim lat40_d3_creep lat40_trim lat100_trim_ki50; do RTIMEOUT=150 $R/run python3 -B -m revc.force.affordable.team.wild.leader $v $p; done; done
for p in development tune train; do for v in mount_trim mount_fric1.5_trim mount_fric3_trim; do RTIMEOUT=150 $R/run python3 -B -m revc.force.affordable.team.wild.leader $v $p; done; done
$R/run python3 -B -m revc.force.affordable.team.wild.leader pooled  # -> leader/pooled.csv
RTIMEOUT=120 $R/run python3 -B -m revc.force.affordable.team.wild.trim2 trim_creep development   # FIT0483 trim vs creep conflict
PYTHONPATH=. RTIMEOUT=120 $R/run python3 -B -m unittest revc.force.affordable.team.wild.test_ideas revc.force.affordable.team.wild.test_coil revc.force.affordable.team.wild.test_trim revc.force.affordable.team.wild.test_dual revc.force.affordable.team.wild.test_sim2
```
