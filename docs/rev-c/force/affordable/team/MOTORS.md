# Motor and transmission selection for an affordable finger (Investigator 2, slug `motors`)

**Status: interim, 16:55 EST 2026-12-16 (deadline 19:15).** All numbers are simulation on the
frozen single-finger bench or calculation unless labelled. There is no physical measurement of
any design here. Prices are source prices read on 2026-12-16 (URLs in the catalogue section) or
marked ASSUMED.

## 1. Conclusion so far

**With a good force sensor after the transmission, a ~$20 motor is enough for five of the six
bench families; the motor only decides One gram (family 3, a ±1 gf step at 4.5 N).** Even a
1000:1 gearmotor with about 9 N of contact-referred friction passed Touch, Fragile, Hold, Squeeze
and Track on 4 development devices, because the bench measures force behind the cable and face.
Without that sensor no motor here works (calculation, section 6, and the sensing investigator's
sensorless simulation: 16–19 gf RMS for GM2804, 32–72 gf for geared drives).

What the motor must satisfy for One gram (simulation, six development devices where the
reference itself passes One gram, mode 4 controller calibrated to the plant):

| Motor-side property (contact-referred) | Software can compensate? | Hard limit seen | Evidence |
|---|---|---|---|
| Position encoder resolution | No (gain/filter retuning failed) | ≤ ~1.5 µm per count for 5/6; 5.8 µm 3/6; 23 µm 0/6 | `one_gram_resolution.csv` |
| Gear efficiency η (load-proportional friction p = 1/η − 1) | Partly (calibrated feedforward) | p ≤ 0.6 (η ≥ 0.62) 4–5/6; p = 0.75 3/6; p ≥ 0.9 (η ≤ 0.53) 0/6 | `one_gram_per_load.csv`, test_self_locking |
| Constant (Coulomb) friction | **Yes, with per-unit calibration**, while force capacity remains | ≤ 2 N: 5/6 calibrated; 0.5 N uncalibrated already loses One gram; 2 N uncalibrated loses Track too | `one_gram_dry.csv`, `sweep_dry_development8.csv` |
| Cogging (magnet detent) | Needs a cogging map (not in the bench controller) | Cogging stiffness A·84/mpr ≲ 16 kN/m (controller spring); reduction multiplies it | `one_gram_cog.csv`, test_cogging_wells |
| Reflected rotor inertia | **Yes, if the controller knows it** | Calibrated ≤ 5 kg fine; 10 kg loses Squeeze and One gram. Uncalibrated 5 kg loses everything | probe in section 4 |
| Backlash | Not needed: the tendon stays loaded | 0–1 mm no effect on One gram (mech: 1.2 mm costs Squeeze/Touch) | `one_gram_gap.csv` |
| Static/kinetic ratio, Stribeck speed, torque ripple ≤ 20 % | Not needed | none in range | `one_gram_{sliding,stribeck,ripple}.csv` |
| Dither (alternating current) | Hurts GM2804 (5/6 → 1–2/6 at 1.2 N); does not rescue geared drives (best 3/6) | — | `one_gram_fric.csv`, section 4 |

**Design rule (calculation, consistent with simulation and with the mech and control
investigators):** keep the static friction band at the working load well below the load:
band/F = i_breakaway/i_load + (1/η − 1) ≲ 0.6. For a brushed gearmotor that means few gear stages
(η ≳ 0.75) and a reduction sized so the working force needs several times the breakaway
current, which costs copper heat. Direct-drive gimbal BLDC motors have band/F ≈ 0.06 but need
about 1.2 W to hold 4.5 N.

## 2. Terms

- **Contact-referred**: a motor quantity expressed at the fingertip. One motor radian moves the
  contact mpr = radius/ratio metres. Friction torque T appears as T/mpr newtons. Rotor inertia J
  appears as an equivalent mass J/mpr² ("reflected inertia"), which the finger must accelerate.
- **Coulomb friction**: constant force opposing sliding. **Load-proportional friction**: gear-mesh
  loss growing with transmitted force, modelled as p·F with p = 1/η − 1 (η = forward efficiency).
  **Static band**: the range of motor force [F − band, F + band] over which nothing moves.
  **Self-locking**: the load can no longer back-drive the motor (band ≥ F).
- **Static/kinetic ratio, Stribeck**: sliding friction is a fraction of breakaway friction; the
  Stribeck speed sets how quickly it drops.
- **Backlash**: free play between gear teeth. **Cogging**: magnet-to-tooth torque at zero current,
  periodic in angle (84 cycles per turn for a 12-slot, 14-pole motor). **Torque ripple**: periodic
  variation of torque per ampere.
- **Dither**: a small alternating current added to keep a gear train from sticking.
- **Retention**: the protocol score, fraction of the reference's successes the candidate also
  completes, averaged over families.

## 3. Method

- Bench: `team/common` (frozen C++ single finger). Base drive: GM2804 direct cable drive
  (`prototype.configuration(case,'gm28')`), mode 4 controller (`prototype.respond`).
- `team/motors/sweep.py` (all six families) and `sweep3.py` (One gram only, light) change ONE
  plant imperfection. "Calibrated" means the controller's friction, drag, inertia and backlash
  constants equal the plant's, as an ideal per-unit calibration station would deliver (allowed:
  declared calibration constants). "Nominal" keeps the GM2804 constants.
- `team/motors/drives.py`: catalogue of cheap drives, converted to bench profiles by a copy of
  the frozen `prototype.configuration()` that accepts any `Drive`, plus a motor-shaft encoder
  option. Friction decomposition follows the frozen model: breakaway = 0.52 (brushed) or 0.28
  (BLDC) of the no-load current, sliding fraction 0.79/0.90, load-proportional p = 1/η − 1.
- `team/motors/candidates.py`: six-family scorecards on 24 development devices (queued).
- One-gram sweeps use development devices 2,4,5,7,11,12, where the reference passes. The
  reference passes One gram on 10 of the first 24 development devices and other families on
  20–24 of 24, so One gram is "unsupported" (< 24 reference successes) under the protocol.

## 4. Results

### 4.1 Contact-referred screen (calculation)

`python3 -B -m revc.force.affordable.team.motors.drives screen`. Friction is the band at 4.5 N.
Copper heat is holding 4.5 N while pushing through the band.

| Drive | USD | reflected kg | band at 4.5 N, N | band/load | backlash µm | µm per count | peak N | copper W at 4.5 N |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GM2804 direct, AS5048A (`gm28`) | 38.99 | 0.21 | 0.27 | 0.06 | 8 | 1.46 | 9.5 | 1.20 |
| 2204 260 KV gimbal + AS5600 (`gm22`) | 11.60 (motor cited, board ASSUMED) | 0.17 | 0.28 | 0.06 | 8 | 4.6 | 7.1 | 1.41 |
| GM2804 + 5:1 capstan (`gm28_cap5`) | 44.99 (capstan ASSUMED $6) | 5.19 | 0.63 | 0.14 | 8 | 0.29 | 47 | 0.06 |
| DFRobot FIT0483 100:1 (`micro`) | 11.90 | 3.86 | 5.82 | 1.29 | 130 | 16.2 | 10.3 | 0.16 |
| Pololu 5219 150:1 HPCB (`hpcb`) | 32.45 | 4.53 | 6.57 | 1.46 | 130 | 17.4 | 15.5 | 0.23 |
| Pololu 5203 1000:1 HPCB | 43.95 | 7.78 | 9.18 | 2.04 | 440 (ASSUMED 1°) | 13.3 | 19.2 | 0.19 |
| Feetech STS3215 12 V | 22.00 | 0.97 (J ASSUMED) | 11.5 | 2.56 | 305 (≤0.5° cited) | 53.7 | 38.7 | 0.25 |
| ROBOTIS XL330-M288-T | 27.49 (sold out) | 0.41 (J ASSUMED) | 2.94 | 0.65 | 611 (ASSUMED 1°) | 53.7 | 5.3 | 1.20 |
| N20 10:1 + 10:1 capstan + MT6701 on motor (`n20_10x10`) | ~22.45 ASSUMED | 0.82 | 3.06 | 0.68 | 13 | 0.03 | 9.0 | 0.57 |
| N20 30:1 + 3:1 capstan + MT6701 (`n20_30x3`) | ~22.45 ASSUMED | 1.04 | 4.03 | 0.90 | 43 | 0.03 | 9.0 | 0.57 |
| N20 10:1 on a 1.5 mm drum + MT6701 (`n20_10`) | ~18.45 ASSUMED | 0.22 | 2.01 | 0.45 | 130 | 0.06 | 4.9 | 1.56 |

### 4.2 One gram: which imperfection limits (simulation)

See the table in section 1 and `revc/out/affordable/team/motors/one_gram_*.csv`
(`python3 -B -m revc.force.affordable.team.motors.tables`). Highlights:

- **Friction scaled ×0–16 on GM2804** (0–4.3 N band at 4.5 N): 4–6/6; ×32 tripped the current limit
  on every device, as the force budget predicts (12.2 N available at the 1.08 A trip, 13.0 N
  needed; `test_capacity_trip`).
- **FIT0483 model with a motor-shaft 12-bit encoder**, friction ×1 / ×0.3 / ×0.1 (band 5.8 / 1.75 /
  0.58 N): 1/6, 4/6, 5/6. Without the motor-shaft encoder: 1/6, 2/6, 2/6.
- **Encoder on the motor shaft** lifted XL330 1/6 → 4/6 and STS3215 0/6 → 3/6 but left FIT0483,
  Pololu 150:1 and 1000:1 at 0–1/6 (their band/load ratios are 1.3–2.0).
- **Dither on geared drives with motor encoders**: FIT0483 best 3/6 (6 N at 239–480 Hz), Pololu
  150:1 best 2/6. GM2804 with the previous 1.2 N dither 1–2/6 versus 5/6 without; 0.3 N neutral.
  The simulation audit found geared One-gram metrics are not timestep-converged (stick-slip is
  chaotic), so ±1 pass on six devices is noise.

### 4.3 Reflected inertia and calibration (simulation, 4 development devices, all families)

| Reflected mass | Controller knows it | Touch | Fragile | One gram | Hold | Squeeze | Track |
|---:|---|---:|---:|---:|---:|---:|---:|
| 1 kg | yes | 4 | 4 | 1 | 4 | 3 | 4 |
| 1 kg | no (0.22 kg) | 4 | 4 | 0 | 4 | 2 | 4 |
| 5 kg | yes | 4 | 4 | 1 | 4 | 3 | 4 |
| 5 kg | no | 1 | 0 | 0 | 0 | 0 | 0 |
| 10 kg | yes | 4 | 4 | 0 | 4 | 0 (overshoot, trips) | 4 |
| 20 kg | yes | 4 | 4 | 0 | 4 | 0 | 4 |

(Reference on these 4 devices: 4,4,2,4,4,4.) The controller's mass constant enters its damping
and acceleration feedforward, so a station (or a self-test current step) must identify it.
Squeeze, the 1 gf → 4 N → 1 gf schedule, is the inertia-limited family.

### 4.4 Uncalibrated friction (simulation, `sweep_dry_development8.csv`, 8 devices)

Constant friction with the controller left at GM2804 constants: 0.2 N no loss; 0.5 N loses One
gram (0/4); 2 N loses One gram and Track (0/8). The same plants with calibrated constants keep
retention 0.92–0.96. With dither the calibrated retention drops to 0.82–0.88 at every level.
Note: the dry = 0.0 row is a parameter error (three devices raise an invalid-friction
exception, counted as failures), not a physical result.

### 4.5 Six-family scorecards on 24 development devices

Pending (queued `candidates.py`).

## 5. Hand calculations and their checks

`team/motors/hand.py`, checked by `team/motors/test_motors.py` (6 tests, ~12 s, all pass):

1. Contact-referred conversions equal the screen (exact).
2. **Capacity trip**: force at trip current minus load minus band. Sim agrees on trip/no-trip at
   friction ×16 (+3.4 N margin, no trip) and ×32 (−0.8 N, trip on all).
3. **Self-locking**: back-driving stops at p = 1. Sim: ≥ 3/6 at p = 0.5, 0/6 with > 10 gf ripple at
   p = 1. Gap: the sim already fails at p = 0.9 because the remaining back-drive margin
   (1 − p)·4.5 N = 0.45 N is below the stick-slip amplitude.
4. **Encoder quantum**: 3.8 mm × 2π/16384 = 1.46 µm; 1024 counts 23.3 µm. Sim ≥ 4/6 vs 0/6.
   The force quantum through the controller's 16 kN/m virtual spring is 2.4 gf per count at
   16384 and 9.5 gf at 4096, against a 2 gf ripple limit, which explains the direction but not
   the exact threshold (the velocity estimate also quantizes).
5. **Cogging wells**: cogging stiffness A·detent/mpr vs the controller's 16 kN/m. 11 kN/m passes
   6/6, 22 kN/m 4/6, 44 kN/m 2/6; the 5:1 capstan GM2804 at 105 kN/m 0/6 and with cogging cut to
   one fifth (21 kN/m) 4/6.
6. **Sensorless band**: GM2804 at 1 N: 0.079 + 0.042 = 0.121 N > 0.05 N Hold tolerance.

Calculation only (no simulation in this bench):

- **Obstruction (family 8)**: the nominal cable + face compliance stores 0.49 mJ up to 1 N on a
  hard obstacle (1.42 mm stroke). A passive stop at 20 mm/s therefore allows ≤ 2.5 kg reflected
  mass; braking with 2 N after a 15 ms detection delay allows about 14 kg (energy balance,
  ignores friction, which helps). Reflected inertia is not a hard limit for family 8 if the
  motor brakes promptly.
- **Track resonance**: at 1 N the nominal compliance is 741 N/m, so the plant is mass-dominated at
  5 Hz above 0.75 kg. Geared drives at 4–8 kg nevertheless passed Track because the calibrated
  controller feeds forward inertia: the resonance estimate does NOT predict a failure. Kept as a
  falsified hand-calc hypothesis.

## 6. What needs better hardware (motor side)

1. A force sensor after the transmission: required by every family (calculation: band ≥ 0.12 N
   at 1 N even for GM2804; sensing investigator's sensorless simulation 16–72 gf).
2. Encoder resolution ≤ ~1.5 µm at the contact, i.e. a 14-bit magnetic encoder on a direct
   drive (MT6701 about $1.2 at LCSC per search listing, AS5048A on the GM2804 kit) or any 12-bit
   encoder on the motor shaft of a geared drive. Stock 12 CPR encoders and servo output encoders
   (13–54 µm) fail One gram.
3. Gear efficiency ≥ ~0.65–0.75 and band/load ≲ 0.6 at the precision load: few gear stages,
   capstan or belt for the rest. High-ratio spur gearmotors, servos (STS3215) and worm drives fail.
4. Cogging stiffness at the contact below the controller's virtual spring, or a cogging map in
   the controller (not available in the frozen bench law).
5. Enough force: Lift/Slip need 6–7.5 N per side (protocol). XL330 (5.3 N peak in our screen) and
   N20 on a bare 1.5 mm drum (4.9 N) are short.

## 7. What this does not cover

- Force is sensed after the transmission throughout (bench bridge). No sensorless simulation
  here. Families 6–9 are not in this bench.
- Servo firmware, servo current sensing (ROBOTIS: measured at the input supply) and servo
  position loops are not modelled; a servo is its motor and gearbox driven by our current loop.
  Optimistic for servos.
- Rotor inertias of N20, STS3215 and XL330 motors, backlash of N20/XL330 gearboxes, no-load current
  of the XL330 and the 0.52 breakaway fraction are ASSUMED. Pololu publishes ±50 % on no-load
  current; with nominal constants a ±50 % friction spread gave 2–4/6 on the N20 capstan design.
- No wear, brush life, temperature rise or thermal resistance. Copper heat is reported, not
  temperature. Six devices give coarse counts (one device = 17 %).

## 8. Failed hypotheses (preserved)

- "Static friction above some level makes one-gram adjustments impossible even with force sensed
  after the gearbox." Falsified for Coulomb friction up to 2 N (5/6) when calibrated. What fails
  first is encoder resolution, then efficiency near self-locking, then capacity.
- "Dither recovers One gram on cheap geared motors." Not here: best 3/6; it hurts GM2804.
- "Lower controller gains compensate a coarse encoder." 4096 counts: 3/6 → 3/6 (reference_k 4000)
  → 1/6 (1000); slower velocity filter (alpha 0.03) unstable (0/6).
- "A 5:1 capstan improves the GM2804 (less heat, finer resolution)." One gram 5/6 → 0/6 because
  cogging stiffness rises ×25 (cogging ×5, mpr ÷5). Recovers to 4/6 only with an emulated 80 %
  cogging map.
- "Above the 5 Hz contact resonance mass (0.75 kg) Track fails." Falsified: 4–8 kg calibrated
  drives pass Track.
- "Backlash must be removed (e.g. opposed motors)." Not needed for families 1–5,10: the tendon
  stays loaded. An antagonist pair would cost a second motor for no bench gain.

## 9. Reproduction

```sh
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.drives screen
for s in fric dry per_load sliding stribeck gap cog ripple inertia resolution; do
  revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.sweep3 $s 0; done
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.sweep3 fric 0 0.3 1.2
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.probe3 0 gm28 micro sts3215 pololu1000
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.motors.candidates 24 development
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.motors.sweep dry 8 development
revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.motors.test_motors
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.tables
```

## 10. Catalogue sources (read 2026-12-16)

- ROBOTIS XL330-M288-T specifications: https://emanual.robotis.com/docs/en/dxl/x/xl330-m288/
  (288.4:1; 0.52 N·m and 1.47 A stall, 103 rpm at 5 V; current measured at the input supply;
  current control mode exists). Price $27.49, sold out: https://robotis.us/dynamixel-xl330-m288-t
  (search listing).
- Feetech/Waveshare ST3215 table: https://docs.waveshare.com/ST3215_Servo (12 V: 1/345, 45 rpm,
  200 mA no load, 30 kg·cm and 2.7 A stall, backlash ≤ 0.5°, 4096 per turn). Price $22.00:
  https://www.seeedstudio.com/STS3215-30KG-Serial-Servo-p-6340.html
- Pololu 5203 1000:1 HPCB 6 V: https://www.pololu.com/product/5203/specs (33 rpm, 0.15 A ±50 %,
  1.5 A and 11 kg·cm stall theoretical, 12 CPR; $43.95). Family table (10:1 3300 rpm 0.17 kg·cm,
  30:1 1100 rpm 0.45 kg·cm, 50:1 650 rpm 0.74 kg·cm): https://www.pololu.com/category/60/micro-metal-gearmotors
- 2204 260 KV gimbal motor $8.60, 24 g (search listing, no electrical data):
  https://rcdrone.top/products/brushless-gimbal-motors-2208-2204 . R, kt, J ASSUMED.
- MT6701 14-bit magnetic encoder, about $1.16–1.42 at 1 unit (search listing):
  https://www.lcsc.com/product-detail/C2856764.html
- Adafruit N20 with magnetic encoder 1:50, $12.50 (search listing): https://www.adafruit.com/product/4638
- Frozen baselines (FIT0483, FIT0522, Pololu 5219, GM2804, RollerCAN): `revc/force/affordable/prices.csv`.
