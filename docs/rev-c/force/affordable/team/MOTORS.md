# Motor and transmission selection for an affordable finger (Investigator 2, slug `motors`)

**Status: interim, 17:30 EST 2026-12-16 (deadline 19:15).** All numbers are simulation on the
frozen single-finger bench or calculation unless labelled. There is no physical measurement of
any design here. Prices are source prices read on 2026-12-16 (URLs in the catalogue section) or
marked ASSUMED.

## 1. Conclusion so far

**With a good force sensor after the transmission, the motor is not what limits a cheap
finger in this bench, provided it meets four motor-side conditions. A $12 FIT0483 100:1 gearmotor with a 12-bit
magnetic encoder on its motor shaft and a dither sized to its friction band then matches the $39
GM2804 on all six implemented families: on 24 development devices, retention 0.958 under rigid
stick and 0.925 with presliding, against the GM2804's 0.925–0.958 (section 4.5).** On 24
development devices every non-servo drive, including a 1000:1 gearmotor with about 9 N of
contact-referred friction, kept Touch, Fragile, Hold and Track 24/24 and Squeeze 19/20 (section
4.5). Without the force sensor no motor here works (calculation, section 6; sensing and learn
investigators' sensorless simulations: 16–72 gf error).

The four motor-side conditions (simulation unless noted):

1. **Encoder resolution ≲ 1.5 µm per count at the contact.** Servos as sold (4096 counts on the
   output, 54 µm at a 35 mm horn) fail Fragile, Hold, Track and One gram: STS3215 retention 0.64,
   XL330 0.55. A 12–14-bit magnetic encoder on the motor shaft (MT6701 ≈ $1.2) fixes it
   (hypothetical XL330 with one: 0.90).
2. **A dither (alternating current) whose contact force is about 1–1.5 × the static friction
   band** at 4.5 N, unless the gear has micrometre-scale presliding (unmeasured), plus **force
   capacity for load + band + dither**. Without dither, the band must stay below ~70 % of the
   load (band/F = i_breakaway/i_load + 1/η − 1, calculation), and under rigid stick even the
   GM2804 drops to 3/6. With a motor-shaft encoder and dither ≈ 1.4 × band, FIT0483 100:1 (band
   5.8 N) and Pololu 150:1 (6.6 N) reached 5/6 under rigid stick; Pololu 1000:1 did not (0–3/6).
   Wear moves the band, so the dither must be re-set (a breakaway test, calib 17:08).
3. **Cogging stiffness at the contact below the controller's virtual spring (16 kN/m)**, or a
   cogging map. A 5:1 capstan on the GM2804 multiplies it ×25 and One gram falls 11 → 1 of 10.
4. **Enough force for Lift/Slip (6–7.5 N per side, protocol) and a known reflected inertia**
   (≤ 5 kg tested; the controller must be told the mass or everything fails at 5 kg).

**One gram itself is limited by the controller, not the motor:** an ideal motor (no friction or
cogging) passes only 7 of 13 tune devices where the reference passes (8 of 10 development); the
failures are relaxing materials and travel. Dithered cheap motors under rigid stick reach that
ceiling (7–8 of 13). The reference passes One gram on only 10 of 24 development devices, so under
the protocol this family is unresolved (< 24 reference successes).

**Ranked drives** (simulation, 24 development devices, six bench families, mode 4 controller,
bench force sensor kept; ranked by the worse of the two friction models; USD = motor + encoder +
transmission parts only, cited or ASSUMED as in section 4.1; band = static friction band at the
contact at 4.5 N, calculation):

| Rank | Drive (dither at the contact) | USD | reflected kg | band N | retention rigid / presliding | families short of the reference | failure mechanism / caveat |
|---:|---|---:|---:|---:|---|---|---|
| 1 | FIT0483 100:1 + motor-shaft 12-bit encoder, 8 N | ≈13.4 (encoder ASSUMED $1.5; fitting not checked) | 3.86 | 5.82 | 0.958 / 0.925 | One gram 6–8 of 10 retained; Squeeze 19/20 | needs the band measured per unit and re-measured with wear; load + band + dither = (4.5 + 5.8 + 8)/90.4 = 0.20 A of the 0.25 A limit, so little room for a ×1.4 unit at full force; dither wear/noise not modelled |
| 1 | Pololu 150:1 HPCB + motor-shaft encoder, 10 N | ≈34 | 4.53 | 6.57 | 0.958 / 0.925 | same | same; (4.5 + 6.6 + 10)/94.7 = 0.22 A of the 0.35 A limit |
| 1 | GM2804 direct + AS5048A, 0.3 N | 38.99 | 0.21 | 0.27 | 0.958 / 0.925 | same | without dither 0.925 / 0.958; 1.2 W to hold 4.5 N |
| 4 | N20 10:1 on 1.5 mm drum + MT6701, 1 N | 27.95 | 0.22 | 2.01 | 0.958 / 0.925 | same | peak 4.9 N: too weak for Lift/Slip (7.5 N), not in the bench |
| 5 | N20 10:1 + 10:1 capstan + MT6701, 3 N | 31.95 | 0.82 | 3.06 | 0.958 / 0.908 | One gram 5–8 of 10 | capstan price ASSUMED |
| 6 | 2204 gimbal + AS5600, 0.3 N | ≈11.6 | 0.17 | 0.28 | 0.942 / 0.892 | One gram 4–7/10 | R, kt, J ASSUMED; 12-bit encoder 4.6 µm/count; 6.6 N at listed 0.6 A |
| 7 | GM2804 + 5:1 capstan, cogging map 80 % (emulated) | ≈45 | 5.19 | 0.63 | 0.908 / 0.942 | One gram 5–7/10 | without the map 0.828: cogging stiffness 105 kN/m |
| 8 | Pololu 1000:1, stock | 43.95 | 7.78 | 9.18 | 0.793 / 0.817 | One gram 0–1, Squeeze 16 | band 2 × load; 9 N dither on the motor-shaft encoder still 0–3/6 |
| 9 | ROBOTIS XL330, stock | 27.49 (sold out) | 0.41 | 2.94 | 0.585 / 0.550 | Fragile, Hold, Squeeze, Track, One gram | 54 µm per output count; force 5.3 N |
| 10 | Feetech STS3215, stock | 22.00 | 0.97 | 11.5 | 0.521 / 0.636 | same | output encoder and band 2.6 × load |

Every drive above 0.9 needs a force sensor after the transmission (the bench bridge), and every
geared one needs its encoder on the motor shaft. Retention is the protocol mean over six families
of which One gram is unresolved (10 reference successes), so ±0.03 is one device in One gram. The
transfer population was not used (brief); the adversary investigator found One gram at 52–56 %
on 48 transfer devices for the GM2804 and the 150:1 drive with dither, a controller gap on
relaxing materials rather than a motor gap (section 4.6).

**The One-gram result depends on a gear property nobody has measured: presliding** (the few
micrometres a gear contact deflects elastically before it slides). The bench gives cheap drives
rigid stick on some devices and inherits the reference gear's 0.6–12 µm presliding on others
(development devices 4,5,11,12 of the six I used). I therefore report three friction models:
*inherited* (bench default), *rigid* (no presliding anywhere, pessimistic) and *pre 5 µm*.

What the motor must satisfy for One gram (simulation, six development devices 2,4,5,7,11,12 where
the reference passes One gram; mode 4 controller calibrated to the plant; passes out of 6):

| Motor-side property (contact-referred) | inherited | rigid stick | rigid + dither ≈ band | Hard limit / software fix |
|---|---|---|---|---|
| GM2804 as modelled (band 0.27 N at 4.5 N) | 5 | 3 | 5 (0.1–0.3 N) | dither of ~0.3 N fixes rigid stick; 1.2 N dither hurts (1–2/6 with presliding) |
| Friction ×4 (band 1.07 N) | 4–5 | 1 | 5 (1.2 N) | dither must reach the band (test_dither_must_reach_band) |
| Friction ×16 (band 4.3 N) | 3 | 0 | ≤ 2 (dither ≤ 1.2 N) | **capacity floor**: a 4.3 N dither would need 4.5 + 4.3 + 4.3 = 13 N > 12.2 N at the trip current |
| Friction ×32 | 0 (trip) | 0 (trip) | 0 | capacity: 13.0 N needed > 12.2 N at the trip current |
| Gear efficiency 0.5 (p = 1) | 0 | 2 | — | self-locking (test_self_locking) |
| Encoder 4096 counts on output (5.8 µm) | 3 | — | — | **needs hardware**: retuning failed; put the encoder on the motor shaft |
| Encoder 1024 counts (23 µm) | 0 | — | — | as above |
| Cogging stiffness 44 kN/m (2 N at 3.8 mm) | 2 | — | — | needs a cogging map or a low-cog motor (test_cogging_wells) |
| Reflected inertia 10 kg (calibrated) | 1 | — | — | Squeeze overshoot; ≤ 5 kg fine if the controller knows the mass |
| Backlash ≤ 1 mm, sliding ratio 0.4–1, Stribeck 0–3 mm/s, torque ripple ≤ 20 % | 4–6 | sliding ratio rigid: 1–3 | — | not limiting |

Catalogue drives under rigid stick (the pessimistic model):

| Drive | band/load at 4.5 N | rigid, no dither | rigid + dither | notes |
|---|---:|---:|---:|---|
| GM2804 direct + AS5048A | 0.06 | 3 | 5 (0.3 N) | baseline |
| 2204 gimbal + AS5600 12-bit (R, kt, J ASSUMED) | 0.06 | 2 | 5 (0.3 N) | 14-bit encoder: same 2 → 5 |
| N20 10:1 on 1.5 mm drum + motor-shaft MT6701 | 0.45 | 0 | 5 (1 N), 1 (3 N) | peak force only 4.9 N |
| N20 10:1 + 10:1 capstan + motor-shaft MT6701 | 0.68 | 0 | 4 (1 N), 5 (3 N) | 9 N peak, 0.57 W at 4.5 N |
| FIT0483 100:1 + motor-shaft encoder | 1.29 | 0 | 0 (1–3 N), 4 (6 N), 5 (8 N) | needs dither ≥ band; with J/4.7 3 N already 5/6 |
| Pololu 150:1 + motor-shaft encoder | 1.46 | 0 | 3 (6.6 N), 5 (10 N) | inherited presliding: 2 and 4 |
| Pololu 1000:1 + motor-shaft encoder | 2.04 | 0 | 0 (9 N) | inherited: 3; fails |

Six-family scorecards on 24 devices are in section 4.5.

**Design rule (calculation checked by simulation; consistent with the mech, control and calib
investigators):** measure the static band at the precision load (breakaway test on the station or
in service), then drive a dither of about 1–1.5 × band, and size the motor so load + band + dither
fits under the current limit. Without dither keep band/F = i_breakaway/i_load + (1/η − 1) ≲ 0.7.
Low band costs heat: direct-drive gimbal BLDC motors (band/F ≈ 0.06) need about 1.2–1.4 W to hold
4.5 N; the N20 10:1 + 10:1 capstan design (band/F 0.68) needs 0.57 W; FIT0483 0.16 W but a 6–8 N
dither. Continuous dither on brushes and gear teeth has an unmodelled wear and noise cost.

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
- **Presliding**: the micrometre-scale elastic deflection of a stuck contact before it slides.
  With presliding a stuck gear still acts as a stiff spring; without it (rigid stick) the motor
  must exceed the band before the output moves at all.
- **Cogging stiffness**: the slope of the cogging force with position at the contact,
  A·detent/mpr. **Virtual spring**: the position stiffness the mode 4 controller imposes
  (about 16 kN/m). If cogging is stiffer, the finger sits in cogging wells instead of following
  the controller.
- **Ideal motor**: the GM2804 model with friction and cogging set to (nearly) zero; used to find
  what limits One gram when the motor does not.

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
Copper heat is holding 4.5 N while pushing through the band. Pololu #3061 has no rear shaft; a
motor-shaft magnet needs the extended-shaft version (#3071, price not read) or an Adafruit-style
encoder N20, so the N20 prices are a lower bound.

| Drive | USD | reflected kg | band at 4.5 N, N | band/load | backlash µm | µm per count | peak N | copper W at 4.5 N |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| GM2804 direct, AS5048A (`gm28`) | 38.99 | 0.21 | 0.27 | 0.06 | 8 | 1.46 | 9.5 | 1.20 |
| 2204 260 KV gimbal + AS5600 (`gm22`) | 11.60 (motor cited, board ASSUMED) | 0.17 | 0.28 | 0.06 | 8 | 4.6 | 7.1 (6.6 at the listed 0.6 A) | 1.41 |
| GM2804 + 5:1 capstan (`gm28_cap5`) | 44.99 (capstan ASSUMED $6) | 5.19 | 0.63 | 0.14 | 8 | 0.29 | 47 | 0.06 |
| DFRobot FIT0483 100:1 (`micro`) | 11.90 | 3.86 | 5.82 | 1.29 | 130 | 16.2 | 10.3 | 0.16 |
| Pololu 5219 150:1 HPCB (`hpcb`) | 32.45 | 4.53 | 6.57 | 1.46 | 130 | 17.4 | 15.5 | 0.23 |
| Pololu 5203 1000:1 HPCB | 43.95 | 7.78 | 9.18 | 2.04 | 440 (ASSUMED 1°) | 13.3 | 19.2 | 0.19 |
| Feetech STS3215 12 V | 22.00 | 0.97 (J ASSUMED) | 11.5 | 2.56 | 305 (≤0.5° cited) | 53.7 | 38.7 | 0.25 |
| ROBOTIS XL330-M288-T | 27.49 (sold out) | 0.41 (J ASSUMED) | 2.94 | 0.65 | 611 (ASSUMED 1°) | 53.7 | 5.3 | 1.20 |
| N20 10:1 + 10:1 capstan + MT6701 on motor (`n20_10x10`) | 31.95 (motor $26.45 cited; MT6701 $1.5, capstan $4 ASSUMED) | 0.82 | 3.06 | 0.68 | 13 | 0.03 | 9.0 | 0.57 |
| N20 30:1 + 3:1 capstan + MT6701 (`n20_30x3`) | 31.95 (30:1 price ASSUMED equal) | 1.04 | 4.03 | 0.90 | 43 | 0.03 | 9.0 | 0.57 |
| N20 10:1 on a 1.5 mm drum + MT6701 (`n20_10`) | 27.95 | 0.22 | 2.01 | 0.45 | 130 | 0.06 | 4.9 | 1.56 |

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
- **Dither on geared drives with motor encoders** (inherited presliding): FIT0483 0.3–6 N best
  3/6, 8 N 4/6; Pololu 150:1 0.3–6 N best 2/6, 10 N 4/6. Under rigid stick: FIT0483 8 N 5/6,
  Pololu 150:1 10 N 5/6. GM2804 with the previous 1.2 N dither 1–2/6 versus 5/6 without; 0.3 N
  neutral. The simulation audit found geared One-gram metrics are not timestep-converged
  (stick-slip is chaotic), so ±1 pass on six devices is noise.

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

### 4.5 Six-family scorecards on 24 development devices (simulation)

`candidates.py 24 development`, inherited presliding (bench default), bench bridge sensor and
cheap() mechanics kept, mode 4 controller, calibrated constants. Retention is the protocol mean
over the six bench families; "min" is the worst family. One-gram retention is unresolved (10
reference successes); one device there = 10 points.

| Configuration | retention | min family | Touch | Fragile | One gram | Hold | Squeeze | Track |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| reference successes | | | 24 | 24 | 10 | 24 | 20 | 24 |
| GM2804 direct, AS5048A 14-bit | 0.958 | 0.8 | 24 | 24 | 11 | 24 | 19 | 24 |
| GM2804, dither 0.3 N | 0.925 | 0.6 | 24 | 24 | 10 | 24 | 19 | 24 |
| 2204 gimbal + AS5600 12-bit | 0.925 | 0.6 | 24 | 24 | 9 | 24 | 19 | 24 |
| 2204 gimbal + AS5600, dither 0.3 N | 0.892 | 0.4 | 24 | 24 | 7 | 24 | 19 | 24 |
| GM2804 + 5:1 capstan | 0.828 | 0.1 | 24 | 22 | 1 | 24 | 19 | 24 |
| GM2804 + 5:1 capstan, cogging map 80 % (emulated) | 0.942 | 0.7 | 24 | 24 | 10 | 24 | 19 | 24 |
| N20 10:1 + 10:1 capstan + motor-shaft MT6701 | 0.942 | 0.7 | 24 | 24 | 7 | 24 | 19 | 24 |
| same, dither 3 N | 0.908 | 0.5 | 24 | 24 | 9 | 24 | 19 | 24 |
| N20 10:1 on 1.5 mm drum + MT6701 | 0.942 | 0.7 | 24 | 24 | 7 | 24 | 19 | 24 |
| same, dither 1 N | 0.925 | 0.6 | 24 | 24 | 10 | 24 | 19 | 24 |
| N20 30:1 + 3:1 capstan + MT6701 | 0.900 | 0.5 | 24 | 24 | 5 | 24 | 18 | 24 |
| FIT0483 100:1 stock encoder | 0.858 | 0.2 | 24 | 24 | 2 | 24 | 19 | 24 |
| FIT0483 + motor-shaft encoder | 0.875 | 0.3 | 24 | 24 | 3 | 24 | 19 | 24 |
| FIT0483 + motor enc, friction ×0.3 (hypothetical) | 0.925 | 0.6 | 24 | 24 | 7 | 24 | 19 | 24 |
| Pololu 150:1 + motor-shaft encoder | 0.858 | 0.2 | 24 | 24 | 2 | 24 | 19 | 24 |
| Pololu 1000:1 stock | 0.817 | 0.1 | 24 | 24 | 1 | 24 | 16 | 24 |
| STS3215 stock (output encoder) | 0.636 | 0.0 | 23 | 16 | 0 | 17 | 13 | 20 |
| XL330 stock (output encoder) | 0.550 | 0.1 | 23 | 16 | 1 | 15 | 9 | 12 |
| XL330 + motor-shaft encoder (hypothetical) | 0.901 | 0.7 | 23 | 24 | 7 | 24 | 15 | 24 |

**Both friction models side by side** (`tables.py both`; rigid = presliding forced to zero on
every device, `candidates.py 24 development 0 0`; the two large-dither rows were added after the
first run, `candidates_development24_bigdither.csv`). "One gram" counts all passes, including
devices where the reference fails; retention counts only the reference's 10 successes (12 passes
here = 8 retained + 4 gains, ret 0.8).

| Configuration | inherited retention | inherited One gram | rigid retention | rigid One gram | rigid min family | rigid Fragile / Hold / Squeeze / Track |
|---|---:|---:|---:|---:|---:|---|
| gm28 (AS5048A 14-bit) | 0.9583 | 11 | 0.925 | 9 | 0.6 | 24 / 24 / 19 / 24 |
| gm28 dither 0.3 N | 0.925 | 10 | 0.9583 | 12 | 0.8 | 24 / 24 / 19 / 24 |
| gm22 2204 + AS5600 12-bit | 0.925 | 9 | 0.875 | 6 | 0.3 | 24 / 24 / 19 / 24 |
| gm22 2204 + AS5600, dither 0.3 N | 0.8917 | 7 | 0.9417 | 10 | 0.7 | 24 / 24 / 19 / 24 |
| gm28 + 5:1 capstan | 0.8278 | 1 | 0.8278 | 1 | 0.1 | 22 / 24 / 19 / 24 |
| gm28 + 5:1 capstan, cogging comp 80% (emulated) | 0.9417 | 10 | 0.9083 | 8 | 0.5 | 24 / 24 / 19 / 24 |
| N20 10:1 + 10:1 capstan + MT6701 motor enc | 0.9417 | 7 | 0.825 | 0 | 0.0 | 24 / 24 / 19 / 24 |
| N20 10:1 + 10:1 capstan + MT6701, dither 3 N | 0.9083 | 9 | 0.9583 | 12 | 0.8 | 24 / 24 / 19 / 24 |
| N20 10:1 direct drum + MT6701, dither 1 N | 0.925 | 10 | 0.9583 | 12 | 0.8 | 24 / 24 / 19 / 24 |
| micro FIT0483 stock | 0.8583 | 2 | 0.825 | 0 | 0.0 | 24 / 24 / 19 / 24 |
| micro + motor enc | 0.875 | 3 | 0.825 | 0 | 0.0 | 24 / 24 / 19 / 24 |
| micro + motor enc, dither 8 N | 0.925 | 10 | 0.9583 | 12 | 0.8 | 24 / 24 / 19 / 24 |
| hpcb 150:1 + motor enc, dither 10 N | 0.925 | 10 | 0.9583 | 12 | 0.8 | 24 / 24 / 19 / 24 |
| hpcb 150:1 + motor enc | 0.8583 | 2 | 0.825 | 0 | 0.0 | 24 / 24 / 19 / 24 |
| pololu 1000:1 stock | 0.8167 | 1 | 0.7931 | 0 | 0.0 | 23 / 24 / 16 / 24 |
| sts3215 stock encoder | 0.6361 | 0 | 0.5208 | 0 | 0.0 | 10 / 13 / 10 / 17 |
| xl330 stock encoder | 0.55 | 1 | 0.5847 | 0 | 0.0 | 16 / 17 / 11 / 15 |
| xl330 + motor enc (hypothetical) | 0.9014 | 7 | 0.7847 | 0 | 0.0 | 24 / 24 / 15 / 24 |
| N20 30:1 + 3:1 capstan + MT6701 motor enc | 0.9 | 5 | — | — | — | — / — / — / — |
| N20 10:1 direct drum + MT6701 motor enc | 0.9417 | 7 | — | — | — | — / — / — / — |
| micro + motor enc, friction x0.3 (hypothetical) | 0.925 | 7 | — | — | — | — / — / — / — |

Reading: under rigid stick every geared drive without dither loses One gram completely (0/24)
and with a dither of about the band recovers to 12/24, the same as the GM2804 with 0.3 N dither.
The servos fail in both models on Fragile, Hold, Squeeze and Track (output encoder). Families
other than One gram do not depend on the friction model.

### 4.6 One gram on the tune population and the ideal-motor ceiling (simulation)

`tune3.py`: the reference passes One gram on 13 of the first 24 tune devices. An ideal motor
(friction 1e-4 N, no cogging, GM2804 inertia, mode 4 law) passes 7 of those 13 (8 of 10 on
development). Its failures are the relaxing "delayed" and "wu_b" materials (0.3–0.9 gf step error
where the reference gets 0.01–0.05 gf) and one 8 mm travel overrun. So the mode 4 law and the
cheap() mechanics cap One gram, not the motor.

| Configuration (tune, 13 reference-success devices) | inherited presliding | rigid stick |
|---|---:|---:|
| Ideal motor | — | 7 |
| GM2804 | 5 | 5 |
| GM2804, dither 0.3 N | 6 | 7 |
| 2204 + AS5600, dither 0.3 N | 5 | 8 |
| N20 10:1 + 10:1 capstan + MT6701, dither 3 N | 6 | 7 |
| N20 10:1 on 1.5 mm drum + MT6701, dither 1 N | 6 | 7 |

Whether dither helps depends on the gear's presliding: it rescues rigid stick and slightly hurts
when presliding exists. A calibration station that measures breakaway (does the output move
micrometres before the motor current reaches the band?) can choose the dither per unit.

### 4.7 Winding heating (simulation, 8 development devices, all families)

GM2804 with winding resistance ×1.0, ×1.4 and ×1.8 (about +100 °C of copper, using the
textbook 0.39 %/K copper coefficient, not read from a datasheet) and the controller left at the
cold value: identical scorecards (retention 0.958). Hand calculation: at the 0.9 A limit a hot
winding needs 0.9 × (4.5 × 1.8 + 0.21) = 7.5 V of the 10 V bus, so the current loop never
saturates; a hot winding costs heat, not control. Holding 4.5 N costs 1.2 W cold and about 1.7 W
at ×1.4. Whether the GM2804 or 2204 can dissipate that continuously is NOT checked: no thermal
resistance was read and the bench has no thermal model. Magnet weakening with temperature is not
modelled; the force sensor would close the loop around it.

### 4.8 Gear wear and dither re-setting (simulation, 8 development devices, all families)

N20 10:1 + 10:1 capstan, rigid stick, controller constants NOT re-identified (calibrated=False).
Reference successes 8, 8, 4, 8, 6, 8.

| Plant friction | dither | Touch | Fragile | One gram | Hold | Squeeze | Track | retention |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| as new (band 3.06 N) | 0 | 8 | 8 | 0 | 8 | 6 | 8 | 0.833 |
| as new | 3 N | 8 | 8 | 4 | 8 | 6 | 8 | 0.958 |
| as new | 6 N | 8 | 8 | 4 | 8 | 6 | 8 | 0.958 |
| worn ×2 (band 6.1 N) | 0 | 8 | 8 | 0 | 8 | 6 | 7 | 0.812 |
| worn ×2 | 3 N | 8 | 8 | 0 | 8 | 6 | 7 | 0.812 |
| worn ×2 | 6 N | 8 | 8 | 4 | 8 | 6 | 7 | 0.938 |

A dither set for the new gear stops working once wear doubles the band; re-setting it to the new
band restores One gram. This is the same rule as section 5 item 7. The calibration investigator's
free-air breakaway test (bulletin 17:08) re-identifies the band in service to about ±10 %. Wear
caused by the dither itself is not modelled.

### 4.9 Unit-to-unit friction spread and a fixed dither (simulation, 6 development devices)

The catalogue plant gives every unit the same friction, which is optimistic. FIT0483 + motor-shaft
encoder, controller constants at the nominal catalogue values, One gram passes out of 6:

| Plant friction | dither | rigid stick | inherited presliding |
|---|---:|---:|---:|
| ×1.0 (band 5.8 N) | 8 N | 5 | 4 |
| ×1.4 | 8 N (fixed) | **0** | — |
| ×1.8 | 8 N (fixed) | **0** | — |
| ×0.6 / ×1.4 / ×1.8 | 8 N × friction scale (4.8 / 11.2 / 14.4 N) | 5 / 5 / 5 | — |
| ×1.0 / ×1.4 | 12 N | 5 / 5 | 4 / — |
| ×0.6 / ×1.8 | 16 N (fixed, 2.8 × nominal band) | 5 / 5 | 3 / 3 |

A dither set for the nominal unit fails on a unit 40 % stiffer. Setting it per unit from a
measured band works over ×0.6–1.8 whether or not the controller's friction constants are
re-identified. One oversized dither for all units also works under rigid stick, but with
presliding it raises ripple (one device at 13–15 gf in every large-dither case; others 0.4–4 gf)
and loses one or two devices. Recommendation: measure the band per unit at the station and in
service (calib's breakaway test), and set dither ≈ 1.2–1.5 × band.

Dither heat is small (calculation, I_rms²·R with the modelled winding resistance): GM2804 0.3 N
→ 0.002 W; N20 capstan 3 N → 0.045 W; FIT0483 8 N → 0.047 W; Pololu 150:1 10 N → 0.092 W. Its
real costs are acoustic noise at 239 Hz and brush and gear wear, neither modelled.

### 4.10 Architectures in the brief that were not simulated (calculation and reasoning)

- **Quasi-direct drive (QDD: a gimbal BLDC with a 5–10:1 gear).** The 5:1 capstan GM2804 is
  the low-friction limit of this: cogging stiffness at the contact grows with the square of the
  ratio (105 kN/m at 5:1), and One gram fell to 1/10 until a cogging map was emulated (10/10
  inherited). A planetary QDD adds gear friction and backlash of unmeasured size. QDD buys force
  (47 N peak) that the bench families do not need.
- **Coreless motors** have no cogging and low rotor inertia, which section 4.2 says is what One
  gram wants, but no cheap coreless gearmotor datasheet was read. Not ranked (unverified).
- **Opposed (antagonistic) motor pairs** remove backlash. The backlash sweep showed ≤ 1 mm at the
  contact does not limit any bench family, because the force sensor is after the transmission and
  the cable is preloaded. A second motor would add $12–39 for nothing measurable here.
- **Motor plus brake / self-locking drive.** Holding 4.5 N costs 1.2 W on the GM2804 and 0.16 W
  on the FIT0483 (calculation). A brake or self-locking worm would remove that, but a self-locking
  gear (p ≥ 1) cannot be back-driven and lost One gram in simulation (test_self_locking). A brake
  is only worth considering for power-off holding, which no bench family scores.

## 5. Hand calculations and their checks

`team/motors/hand.py`, checked by `team/motors/test_motors.py` (10 tests, ~34 s, all pass):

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
7. **Dither must reach the band** (rigid stick): GM2804 friction ×4, band 1.07 N: 0.3 N dither
   1/6 (prediction ≤ 2), 1.2 N 5/6 (prediction ≥ 4).
8. **Same rule on a geared drive whose band exceeds the load**: FIT0483 + motor-shaft encoder,
   band 5.82 N: 3 N dither ≤ 1/6, 8 N ≥ 4/6 (sim 0 and 5). Gap: lighter rotors need less
   (FIT0483 with J/4.7: 3 N gives 5/6), which the rule does not capture.
9. **N20 capstan reaches the ideal-motor ceiling on tune** with dither ≈ band (7 of 13 vs 7), and
   stays ≥ 3 below without dither (0).
10. **Hot winding costs heat, not control**: 0.9 A × (4.5 × 1.8 + 0.21) Ω = 7.5 V < 10 V bus, so
    the scorecard at R × 1.8 equals the cold one (4 devices, all families; exact match required).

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
3. Either a low static band (band/load ≲ 0.7: few gear stages, η ≳ 0.75, capstan or belt for
   the rest) or a dither of ~1–1.5 × band with force capacity for load + band + dither. Very high
   ratio gearmotors (Pololu 1000:1, band/load 2.0) and self-locking worm drives fail either way.
   Servos fail first on their output encoders.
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
  current; with nominal constants a ±50 % friction spread gave 2–4/6 on the N20 capstan design,
  and a dither fixed for the nominal FIT0483 fails a unit with ×1.4 friction (section 4.9).
- Wear is modelled only as a friction multiplier (section 4.8). No brush life, wear caused by the
  dither, acoustic noise, temperature rise or thermal resistance. Copper heat is reported, not
  temperature. Six-device checks give coarse counts (one device = 17 %); the 24-device scorecards
  are the main evidence.
- Every friction model in the catalogue is built from datasheet no-load current and efficiency
  (cited) plus an ASSUMED breakaway fraction; nobody has measured breakaway, presliding or
  cogging on these parts. The "motor-shaft encoder" on FIT0483 and Pololu 150:1 is a hardware
  change whose mechanical fit was not checked.
- Alternatives to continuous dither were not compared here: the control investigator's
  event-triggered impulse hold (bulletin 17:17) matched dither on the 150:1 model with a quarter
  of the hold copper, and the mech investigator found a little output-hinge friction filters
  dither ripple (17:16).

## 8. Failed hypotheses (preserved)

- "Static friction above some level makes one-gram adjustments impossible even with force sensed
  after the gearbox." Falsified for Coulomb friction up to 2 N (5/6) when calibrated, and on 24
  devices for a band of 5.8–6.6 N (1.3–1.5 × the load) once a dither of ~1.4 × band is applied.
  What fails first is encoder resolution, then the dither amplitude, then capacity.
- "Friction is benign for One gram" (my first claim, from six devices of which four inherited the
  reference gear's presliding). Under rigid stick, every geared drive without dither scored 0/24
  in One gram. Retracted and posted as a correction.
- "Dither recovers One gram on cheap geared motors." First falsified at 0.3–3 N (best 3/6), then
  CONFIRMED once the dither reached ~1–1.5 × band with a motor-shaft encoder (FIT0483 8 N 5/6,
  Pololu 150:1 10 N 5/6, rigid stick). The early negative result was an amplitude error. It hurts
  the GM2804 when the dither is 4 × its band (1.2 N).
- "One gram needs band/load ≲ 0.7." True only without dither; with dither ≥ band, FIT0483 (1.29)
  and Pololu 150:1 (1.46) pass. Pololu 1000:1 (2.04) still fails.
- "A friction band near the load is a hard floor." Only through capacity: load + band + dither must
  fit under the current limit (GM2804 at friction ×16).
- "Lower controller gains compensate a coarse encoder." 4096 counts: 3/6 → 3/6 (reference_k 4000)
  → 1/6 (1000); slower velocity filter (alpha 0.03) unstable (0/6).
- "A 5:1 capstan improves the GM2804 (less heat, finer resolution)." One gram 5/6 → 0/6 because
  cogging stiffness rises ×25 (cogging ×5, mpr ÷5). Recovers to 4/6 only with an emulated 80 %
  cogging map.
- "Above the 5 Hz contact resonance mass (0.75 kg) Track fails." Falsified: 4–8 kg calibrated
  drives pass Track.
- "Stick-slip jump size sets the One-gram floor" (hand: a slip of (static − kinetic)/k). Falsified:
  a sliding ratio of 1.0 (no static/kinetic difference) did not help under rigid stick (1/6).
- "The motor is what limits One gram." Falsified: an ideal motor passes 7 of 13 tune devices and
  8 of 10 development devices where the reference passes; the gap is the mode 4 law on relaxing
  objects (section 4.6; adversary 17:18).
- "Backlash must be removed (e.g. opposed motors)." Not needed for families 1–5,10: the tendon
  stays loaded. An antagonist pair would cost a second motor for no bench gain.

## 9. Reproduction

```sh
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.drives screen
for s in fric dry per_load sliding stribeck gap cog ripple inertia resolution; do
  revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.sweep3 $s 0; done
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.sweep3 fric 0 0.3 1.2
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.probe3 0 gm28 micro sts3215 pololu1000
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.sweep3 fric 0 0.1 0.3 1.2 --pre 0
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.sweep3 fric 0 --pre 5
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.motors.candidates 24 development      # inherited
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.motors.candidates 24 development 0 0  # rigid
revc/force/affordable/team/run python3 -B -c "from revc.force.affordable.team.motors import candidates as C; \
  C.run(24, 'development', only=['micro + motor enc, dither 8 N', 'hpcb 150:1 + motor enc, dither 10 N'], suffix='_bigdither')"
revc/force/affordable/team/q revc/out/affordable/team/motors/run_tune.sh                               # tune population
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.motors.tune3
revc/force/affordable/team/run python3 -B -c "from revc.force.affordable.team.motors.tune3 import ceiling; ceiling(24, 'tune')"
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.motors.sweep dry 8 development
revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.motors.test_motors
revc/force/affordable/team/run python3 -B -c "from revc.force.affordable.team.motors import tables as T; T.candidates(); T.both()"
```

Sections 4.7–4.9: `revc/force/affordable/team/run python3 -B -m
revc.force.affordable.team.motors.checks hot|wear|spread`; key points are pinned by
`test_geared_dither_band_rule` and `test_hot_winding_costs_heat_not_control`.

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
  A second vendor listing (robu.in, https://robu.in/?p=57801, read 2026-12-16) gives 12–24 V and
  a maximum operating current of 600 mA, no resistance. kt = 60/(2π·260) × 0.9 = 0.033 N·m/A is a
  calculation from the KV rating with an ASSUMED 0.9 factor. R = 5 Ω is ASSUMED, inside the
  5–10 Ω range olliw.eu gives as typical for FOC gimbal motors (https://www.olliw.eu/?p=14371).
  At the listed 600 mA the 2204 gives 6.6 N at the contact, below the 7.5 N the Lift/Slip
  families need per side, against 7.1 N at the 0.7 A modelled; so the 2204 is marginal on force
  and needs a smaller drum or a 2206-class motor for those families (not simulated).
- MT6701 14-bit magnetic encoder, about $1.16–1.42 at 1 unit (search listing):
  https://www.lcsc.com/product-detail/C2856764.html
- Adafruit N20 with magnetic encoder 1:50, $12.50 (search listing): https://www.adafruit.com/product/4638
- Frozen baselines (FIT0483, FIT0522, Pololu 5219, GM2804, RollerCAN): `revc/force/affordable/prices.csv`.
- DFRobot FIT0483 page: https://www.dfrobot.com/product-1433.html (read 2026-12-16): 100:1,
  6 V, 155 rpm and 60 mA no load, rated 0.7 kg·cm at 170 mA, "instant torque" 1.5 kg·cm, no stall
  current listed; $11.90. Its Hall encoder has 7 pole pairs, 7·2·100 = 1400 counts per OUTPUT
  turn, i.e. 14 per motor turn. The page does not say how the encoder disc is mounted, so
  replacing it with a diametric magnet and a 12-bit MT6701 (the "motor-shaft encoder" here) is an
  UNVERIFIED mechanical assumption; the Pololu extended-shaft motors avoid it.
- Pololu #3061 10:1 HPCB (no rear shaft) $26.45 at 1, $22.39 at 25, $20.60 at 100:
  https://www.pololu.com/product/3061. The extended-shaft #3071 the N20 design needs is
  $27.45 (pololu.com, as cited by the econ investigator 17:15, not read by me).
