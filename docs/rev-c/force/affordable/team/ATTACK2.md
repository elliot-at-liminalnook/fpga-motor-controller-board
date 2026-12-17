# Attack 2: sensor, pose and converter impairments on the frozen primary P_priced

Investigator slug `attack2` (round two). Status: complete for this round, 19:36 EST 2026-12-16.
**Simulation and calculation only. No physical measurement exists of any design here.**
Labels: **sim** = this repository's frozen snapshot simulation; **calc** = hand or script
calculation; **pub** = a published maker's figure, cited; nothing here is a source price.

## Conclusion (read this first)

**P_priced is not sensitive to its motor encoder or to slow creep. Its weak point is the
zero of the fingertip load cell.** After the tare, the frozen design tolerates a zero error of
only about **−0.19 to +0.4 gram-force (gf)** (sim, 96 transfer devices). Three realistic things
use that up:

- a tare taken in a different **pose** (2 g of sensing-side mass tilted 22° = 0.75 gf):
  **54.4%** retention;
- a tare taken at a different **cell temperature** (39 mg/K, pub): −5 K gives 92.2% FAILS,
  +20 K gives **54.0%**;
- embedded's lean **1 kSPS + 2 ms** force path: **91.9% [88.6, 94.9] INCONCLUSIVE**, with 5 new
  Fragile/Touch peak hazards.

Every mild impairment applied together fails the protocol: **79.1% [75.7, 82.3]**.

All of these are fixed at no parts cost (sim):

1. Take the free-air tare **in the pose and at the temperature of use**, just before each
   approach. With a 90° pose change, a tare in pose gives 95.6%.
2. When the pose changes while in contact, **subtract gravity**: the arm's pose (or a $1–3
   accelerometer) times the declared 2 g sensing-side mass. This gives 96.7% at 90°.
3. **Keep the frozen force path:** at least 4 kSPS and no more than 1 ms. The mild set on that
   path gives 94.2% MEETS.

**A thermistor with the listing coefficient is not a fix.** A unit whose true coefficient is
half the listed one fails at 80.0%.

| Impairment (all sim on transfer 160–255 unless marked) | Retention [95% CI] | First family to fail | Threshold | Cheapest fix |
|---|---|---|---|---|
| None (baseline) | 95.8% [93.5, 97.8] MEETS | — | — | — |
| (a) Temperature, tare and use at the same temperature, +20 K | 95.8% MEETS | none | span 0.1% is invisible | none needed |
| (a) Temperature, stale tare +10 / +20 K | 94.7% MEETS / **54.0% FAILS** | Touch (phantom contact) | between +10 and +13 K (+0.4–0.5 gf) | per-approach free-air tare ($0) |
| (a) Temperature, stale tare −5 / −10 K | **92.2% FAILS** / **79.7% FAILS** | Squeeze | about −5 K (−0.19 gf) | per-approach tare; NTC only with per-unit coefficient |
| (b) Creep +1×…+3000× listing | 95.8–96.5% MEETS | none | none found | none needed |
| (b) Creep −1000× / −3000× (sign not published) | 94.9% / **90.5% FAILS** | Squeeze | about −2000× (−0.15 gf at the end of Squeeze) | measure the fast creep term |
| (c) Pose +22° / −22° / 90° after the tare, 2 g | **54.4% / 63.1% / 14.1% FAILS** | Touch | −5° (−0.17 gf, Squeeze 76%) and +10–15° | tare in pose ($0); pose × mass compensation |
| (c) 5 g sensing-side mass, compensated | 93.8–94.1% MEETS | Touch/Squeeze −10 to −14 | mass > 2 g | keep the moving mass ahead of the cell ≤ 2 g |
| (d) Reading range 5.0 / 4.6 N | 95.8% / **92.6% FAILS** | One gram (trips) | 4.64 N peak | 3132 capacity 7.649 N gives 1.65×; families 6–9 need a full scale ≥ 9.2 N (calc) |
| (e) Stale tare: 0.5 K/s heating, 2 s / hysteresis + / − | 96.5% / 96.5% / **91.8% FAILS** | Squeeze | about 0.08 gf/s for a 2 s delay (calc) | tare within a few s of contact |
| (f) MT6701 noise ×10, INL 1.5°, 1–2 stuck LSBs | 95.8–96.1% MEETS | none | none found | none needed |
| (g) 1 kSPS only / 2 ms only / both | 94.6% / 93.7% / **91.9% INCONCLUSIVE** | Squeeze | the combination | keep ≥4 kSPS and ≤1 ms (frozen) |
| (g) All mild + lean | **79.1% FAILS** | Touch | — | procedure fixes + frozen force path (94.2%) |

Here "first family to fail" is the family that lost the most successes against the baseline. The
CI is a pair bootstrap. One gram has 46 reference successes on these devices, and every family
has at least 24.


## What was attacked, and how

- **Design:** the frozen primary `P_priced` exactly as `team/final/candidates.py` builds it
  (condition `bench`), on the frozen snapshot engine `team/final/bench.py` (`sim`, build
  `98b282da…`). `attack2/attack.py` rebuilds it step by step so that an impairment can enter
  where it physically acts. With no impairment the rebuilt profile is identical to the frozen one
  (test `PrimaryUnchanged`), and the input array is passed through untouched.
- **Devices:** `transfer` indices 160–255 (96 devices, 48 consecutive pairs). Indices 0–159
  were already used by others; the final population was not touched.
- **Score:** retention against the frozen $805.02 reference on the same 96 devices, unimpaired
  (reference on `lab.engine`, as in the final comparison). 95% intervals resample whole pairs
  (`final/evaluate.pair_bootstrap`). Verdicts use `final/evaluate.compare` unchanged.
- **Where each impairment enters (no C++ change):**
  - sensor temperature: rig `temp0` (zero) and `temp1` (span) with the input column
    `temperature` (K above calibration) during the tare and during use;
  - pose: input `base_accel` (support acceleration minus gravity along the closing axis), during
    the tare and during use. It acts on the plant's moving masses and adds
    `sensor_mass × base_accel` to the bridge reading (sim/plant.hpp line 168);
  - creep, drift and a stale tare: input `fault` (N added to the sensor reading);
    creep = rate × ∫(requested force) dt;
  - converter rate and latency: rig `force_period` (frames of 50 µs) and `latency` (frames);
  - saturation: rig `sensor_range` (the bench flags `over` and the grader counts it as a trip);
  - encoder: world `sigma_deg` (noise, motor degrees), `shape_deg` (first-harmonic INL), rig
    `resolution` and `angle_bias` for stuck low bits (exact equivalence, test `StuckLSB`).
- **Deployed-controller information rule:** impairments act on the plant and sensor only. The
  fixes use the declared tare procedure, a priced sensor (thermistor, accelerometer, or the arm's
  pose), or a declared calibration constant.

## Published inputs

| Quantity | Value | Source |
|---|---|---|
| Phidgets 3132_0 capacity | 780 g = 7.649 N (calc) | pub: phidgets.com/?prodid=223, product page, read 2026-12-16 18:50 EST |
| Maximum overload | 936 g = 9.179 N | same page |
| Creep | 1.6 g/hr | same page (condition not stated; taken here at full scale) |
| Temperature effect on zero | 39 mg/°C = 3.825×10⁻⁴ N/K | same page |
| Temperature effect on span | 39 mg/°C (at full scale 780 g, i.e. 0.005 %/K) | same page |
| Cell hysteresis max | 390 mg (half width 0.195 gf; the frozen CELL uses 0.00195 N) | same page |
| Compensated range | −10 to 40 °C | same page |
| MT6701 transient noise | 0.01 ° rms typ (25 °C, ABZ mode) | pub: MagnTek MT6701 datasheet Rev 1.9 (2024.05, Chinese), section 5, p. 7 |
| MT6701 INL | ±1.0 ° typ, ±1.5 ° max | same table |
| MT6701 DNL, hysteresis | ±0.02 °, 0.088 ° (ABZ mode) | same table |
| MT6701 resolution | 14-bit core (I²C/SSI) | same datasheet, p. 1 |

The Phidgets figures come from the maker's web page, not a PDF datasheet; Phidgets publishes no
3132 PDF that I found. The MT6701 PDF is in `docs/datasheets/mt6701/MT6701-lcsc-C2856764.pdf`
(fetched from LCSC's maker-PDF mirror; sha256 `2e22f871…51021b8`). **[INTEGRATOR]** I could
not log either one in `board/datasheet-log.md`, which is outside my paths. The noise row says
"ABZ mode"; the I²C/SSI noise is not stated separately, so I used it for every mode
(unverified for SSI).

## Why small offsets matter: the error budget (calc, checked by sim)

A constant sensor error *e* that the tare does not remove makes the force loop hold the true
force at (request − *e*). The light-force gates (`jobs.grade`) are ±0.5 gf on the Touch tail and
on the Squeeze first touch and final 1 gf hold; Fragile allows ±1.02 gf; Hold ±2 gf; the One-gram
relative test cancels a constant offset. Below about 0.5 gf the simulator follows this hand
calculation closely. Device 160: +0.39 gf of error moves the Touch tail by −0.40 gf. Device 162:
−0.195 gf moves the Squeeze tail by +0.194 gf. Tests `TouchShift` and `SqueezeTailShift` hold
this to 0.06 and 0.03 gf.

Two effects make the budget smaller and lopsided (sim):

1. **Squeeze already uses half of it.** After the 4 N grip, the cell's hysteresis branch leaves
   the final 1 gf hold about +0.25 gf high on device 162 (baseline). A *negative* zero error
   (reading low) adds to that, so −0.2 gf fails Squeeze while +0.2 gf does not.
2. **Phantom contact.** A *positive* error above about +0.5 gf makes the controller believe it
   is touching in free air. It stalls short of the surface, with peak true force 0.0 gf on device
   160 (test `PhantomContact`). The response stops being linear there, and Touch, Squeeze and
   Fragile collapse together.

So the zero error that survives the tare must stay within about **−0.19 to +0.4 gf** (sim,
96 transfer devices). The edges are where the first family falls below the 75% floor. A direct
sweep of a constant reading error gave:

- −0.10 gf: 94.0% (Squeeze 85%)
- −0.15 gf: 93.6% (Squeeze 82%)
- −0.195 gf: 92.2% (Squeeze 74%)
- +0.39 gf: 94.7% (Touch 93%)
- +0.50 gf: 73.6% (Touch 30%)
- +0.60 gf: 61.5% (Touch 0%)

That band is the specification. Each impairment below is a way to use it up.

| Source of zero error (calc) | Size |
|---|---|
| Zero drift, 39 mg/K × ΔT since the tare | 0.39 gf at 10 K, 0.78 gf at 20 K |
| Span drift, 39 mg/K at 780 g full scale, tare and use at the same temperature | 0.46 gf at 4.5 N for 20 K (absolute; One gram allows 10 gf absolute) and 0.001 gf at 1 gf |
| Gravity on the sensing-side mass *m* after a pose change of angle θ since the tare | *m* g sin θ: 2 g at 22° = 0.75 gf; 2 g at 10° = 0.35 gf; 5 g at 22° = 1.87 gf |
| Creep 1.6 g/h at full scale, linear, at the end of Squeeze | 0.0001 gf (×1), 0.07 gf (×1000) |
| Heating 0.5 K/s, 2 s stale tare plus a 2 s trial | 0.08 gf |
| Hysteresis branch (tare after a grip, worst case) | ±0.20 gf |

## Results: six-family retention on transfer devices 160–255 (sim)

The baseline row is the frozen P_priced with no impairment: **95.8% [93.5, 97.8], MEETS**. That
agrees with the final comparison's 95.6% on different devices. In the first-family column,
"Family that drops most" counts successes lost against that baseline.

| Impairment | Mean retention [95% CI] | Verdict | Touch | Fragile | 1 gram | Hold | Squeeze | Track | Family that drops most | Trips/exc/new hazards |
|---|---|---|---|---|---|---|---|---|---|---|
| a_same10 | 95.8% [93.5, 97.8] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 94% (75/72) | 99% (95/96) | none | 0/0/1 |
| a_same20 | 95.8% [93.5, 97.8] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 94% (75/72) | 99% (95/96) | none | 0/0/1 |
| a_stale+10 | 94.7% [92.0, 96.9] | MEETS | 93% (89/96) | 98% (94/96) | 83% (56/46) | 100% (96/96) | 96% (75/72) | 99% (95/96) | Touch (-7) | 0/0/1 |
| a_stale+20 | 54.0% [51.2, 56.6] | FAILS | 0% (0/96) | 44% (42/96) | 83% (56/46) | 100% (96/96) | 0% (0/72) | 98% (94/96) | Touch (-96) | 0/0/1 |
| a_stale-10 | 79.7% [77.7, 81.5] | FAILS | 100% (96/96) | 97% (93/96) | 83% (56/46) | 100% (96/96) | 0% (0/72) | 99% (95/96) | Squeeze (-75) | 0/0/1 |
| a_stale+5 | 96.5% [94.4, 98.4] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 99% (78/72) | 99% (95/96) | none | 0/0/1 |
| a_stale+7.5 | 96.5% [94.4, 98.4] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 99% (78/72) | 99% (95/96) | none | 0/0/1 |
| a_stale-5 | 92.2% [89.5, 94.4] | FAILS | 100% (96/96) | 98% (94/96) | 83% (56/46) | 100% (96/96) | 74% (54/72) | 99% (95/96) | Squeeze (-21) | 0/0/1 |
| b_creep1x | 95.8% [93.5, 97.8] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 94% (75/72) | 99% (95/96) | none | 0/0/1 |
| b_creep10x | 95.8% [93.5, 97.8] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 94% (75/72) | 99% (95/96) | none | 0/0/1 |
| b_creep1000x | 96.5% [94.4, 98.4] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 99% (78/72) | 99% (95/96) | none | 0/0/1 |
| b_creepneg1000x | 94.9% [92.5, 96.9] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 89% (68/72) | 99% (95/96) | Squeeze (-7) | 0/0/1 |
| b_creepneg3000x | 90.5% [87.7, 92.7] | FAILS | 100% (96/96) | 99% (95/96) | 78% (54/46) | 100% (96/96) | 67% (49/72) | 99% (95/96) | Squeeze (-26) | 0/0/1 |
| c_m5g_0deg | 95.8% [93.8, 97.7] | MEETS | 94% (90/96) | 100% (96/96) | 93% (61/46) | 100% (96/96) | 89% (71/72) | 99% (95/96) | Touch (-6) | 0/0/0 |
| z_-0.10gf | 94.0% [91.4, 96.2] | MEETS | 100% (96/96) | 98% (94/96) | 83% (56/46) | 100% (96/96) | 85% (63/72) | 99% (95/96) | Squeeze (-12) | 0/0/1 |
| z_-0.15gf | 93.6% [90.7, 95.9] | MEETS | 100% (96/96) | 98% (94/96) | 83% (56/46) | 100% (96/96) | 82% (60/72) | 99% (95/96) | Squeeze (-15) | 0/0/1 |
| z_+0.50gf | 73.6% [69.2, 77.8] | FAILS | 30% (29/96) | 94% (90/96) | 83% (56/46) | 100% (96/96) | 36% (27/72) | 99% (95/96) | Touch (-67) | 0/0/1 |
| z_+0.60gf | 61.5% [59.3, 63.4] | FAILS | 0% (0/96) | 88% (84/96) | 83% (56/46) | 100% (96/96) | 0% (0/72) | 99% (95/96) | Touch (-96) | 0/0/1 |
| b_creep300x | 96.3% [94.1, 98.2] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 97% (77/72) | 99% (95/96) | none | 0/0/1 |
| b_creep3000x | 96.2% [94.0, 98.0] | MEETS | 100% (96/96) | 99% (95/96) | 80% (54/46) | 100% (96/96) | 99% (78/72) | 99% (95/96) | 1 gram (-2) | 0/0/1 |
| c_m2g_22deg+ | 54.4% [51.9, 56.8] | FAILS | 0% (0/96) | 44% (42/96) | 85% (57/46) | 100% (96/96) | 0% (0/72) | 98% (94/96) | Touch (-96) | 0/0/0 |
| c_m2g_22deg- | 63.1% [60.9, 64.9] | FAILS | 0% (0/96) | 97% (93/96) | 83% (56/46) | 100% (96/96) | 0% (0/72) | 99% (95/96) | Touch (-96) | 0/0/5 |
| c_m2g_90deg+ | 14.1% [12.3, 15.7] | FAILS | 0% (0/96) | 0% (0/96) | 85% (57/46) | 0% (0/96) | 0% (0/72) | 0% (0/96) | Touch (-96) | 0/0/0 |
| c_m5g_22deg+ | 22.3% [20.2, 24.4] | FAILS | 0% (0/96) | 0% (0/96) | 91% (60/46) | 0% (0/96) | 0% (0/72) | 43% (41/96) | Touch (-96) | 0/0/0 |
| c_m5g_22deg_fix | 94.1% [91.6, 96.4] | MEETS | 90% (86/96) | 99% (95/96) | 93% (61/46) | 100% (96/96) | 83% (64/72) | 99% (95/96) | Squeeze (-11) | 0/0/0 |
| c_m2g_5deg+ | 96.5% [94.4, 98.4] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 99% (78/72) | 99% (95/96) | none | 0/0/1 |
| c_m2g_5deg- | 92.6% [89.8, 95.0] | INCONCLUSIVE | 100% (96/96) | 98% (94/96) | 83% (56/46) | 100% (96/96) | 76% (56/72) | 99% (95/96) | Squeeze (-19) | 0/0/1 |
| c_m2g_10deg+ | 95.4% [93.0, 97.6] | MEETS | 94% (90/96) | 98% (94/96) | 85% (57/46) | 100% (96/96) | 97% (76/72) | 99% (95/96) | Touch (-6) | 0/0/1 |
| c_m2g_10deg- | 80.4% [78.5, 82.2] | FAILS | 100% (96/96) | 97% (93/96) | 83% (56/46) | 100% (96/96) | 4% (3/72) | 99% (95/96) | Squeeze (-72) | 0/0/1 |
| c_m2g_90deg_fix | 95.6% [93.3, 97.5] | MEETS | 100% (96/96) | 98% (94/96) | 85% (57/46) | 100% (96/96) | 92% (70/72) | 99% (95/96) | Squeeze (-5) | 0/0/1 |
| baseline | 95.8% [93.5, 97.8] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 94% (75/72) | 99% (95/96) | none | 0/0/1 |
| d_range4.6 | 92.6% [89.6, 95.5] | FAILS | 100% (96/96) | 99% (95/96) | 63% (39/46) | 100% (96/96) | 94% (75/72) | 99% (95/96) | 1 gram (-17) | 23/0/1 |
| d_range5.0 | 95.8% [93.5, 97.8] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 94% (75/72) | 99% (95/96) | none | 0/0/1 |
| e_heat0.5Ks_d0.5 | 96.3% [94.1, 98.2] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 97% (77/72) | 99% (95/96) | none | 0/0/1 |
| e_heat0.5Ks_d2 | 96.5% [94.4, 98.4] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 99% (78/72) | 99% (95/96) | none | 0/0/1 |
| e_hyst_after_grip+ | 96.5% [94.4, 98.4] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 99% (78/72) | 99% (95/96) | none | 0/0/1 |
| e_hyst_after_grip- | 91.8% [89.0, 94.0] | FAILS | 100% (96/96) | 97% (93/96) | 83% (56/46) | 100% (96/96) | 72% (53/72) | 99% (95/96) | Squeeze (-22) | 0/0/1 |
| e_drift1gfps_d2 | 13.4% [11.4, 15.2] | FAILS | 0% (0/96) | 0% (0/96) | 80% (49/46) | 0% (0/96) | 0% (0/72) | 0% (0/96) | Touch (-96) | 0/0/0 |
| f_noise0.02deg | 95.8% [93.5, 97.8] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 94% (75/72) | 99% (95/96) | none | 0/0/1 |
| f_inl1.5deg | 96.1% [93.8, 97.9] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 96% (76/72) | 99% (95/96) | none | 0/0/1 |
| f_noise0.1deg | 96.1% [93.8, 97.9] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 96% (76/72) | 99% (95/96) | none | 0/0/1 |
| f_stuckLSB | 95.8% [93.5, 97.8] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 94% (75/72) | 99% (95/96) | none | 0/0/1 |
| f_stuck2LSB | 95.8% [93.5, 97.8] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 94% (75/72) | 99% (95/96) | none | 0/0/1 |
| g_lean | 91.9% [88.6, 94.9] | INCONCLUSIVE | 89% (85/96) | 93% (89/96) | 93% (61/46) | 100% (96/96) | 76% (60/72) | 100% (96/96) | Squeeze (-15) | 0/0/5 |
| g_lean_mild_all | 79.1% [75.7, 82.3] | FAILS | 46% (44/96) | 88% (84/96) | 93% (61/46) | 100% (96/96) | 49% (38/72) | 99% (95/96) | Touch (-52) | 0/0/2 |
| g_mild_all_4ksps | 94.2% [91.5, 96.5] | MEETS | 91% (87/96) | 97% (93/96) | 83% (56/46) | 100% (96/96) | 96% (75/72) | 99% (95/96) | Touch (-9) | 0/0/1 |
| g_lean_mild_fixed | 91.8% [88.7, 94.8] | INCONCLUSIVE | 89% (85/96) | 90% (86/96) | 93% (61/46) | 100% (96/96) | 79% (63/72) | 100% (96/96) | Squeeze (-12) | 0/0/5 |
| g_1ksps | 94.6% [92.2, 96.7] | MEETS | 97% (93/96) | 94% (90/96) | 89% (59/46) | 100% (96/96) | 89% (71/72) | 99% (95/96) | Fragile (-5) | 0/0/1 |
| g_lat2ms | 93.7% [91.3, 96.0] | MEETS | 95% (91/96) | 93% (89/96) | 91% (60/46) | 100% (96/96) | 83% (67/72) | 100% (96/96) | Squeeze (-8) | 0/0/1 |
| g_lean_rmshalf | 93.1% [90.6, 95.6] | MEETS | 95% (91/96) | 93% (89/96) | 93% (61/46) | 100% (96/96) | 78% (61/72) | 100% (96/96) | Squeeze (-14) | 0/0/3 |
| g_lean_mild_all_rmshalf | 80.2% [77.0, 83.6] | FAILS | 51% (49/96) | 86% (83/96) | 93% (61/46) | 100% (96/96) | 51% (40/72) | 99% (95/96) | Touch (-47) | 0/0/2 |
| g_lean_mild_all_neg | 82.3% [79.5, 84.9] | FAILS | 85% (82/96) | 89% (85/96) | 93% (61/46) | 100% (96/96) | 26% (19/72) | 100% (96/96) | Squeeze (-56) | 0/0/14 |
| fix_a_stale+20_ntc | 95.8% [93.5, 97.8] | MEETS | 100% (96/96) | 99% (95/96) | 83% (56/46) | 100% (96/96) | 94% (75/72) | 99% (95/96) | none | 0/0/1 |
| fix_a_stale+20_ntc_unit0.5 | 80.0% [78.0, 81.7] | FAILS | 100% (96/96) | 97% (93/96) | 83% (56/46) | 100% (96/96) | 1% (1/72) | 99% (95/96) | Squeeze (-74) | 0/0/1 |
| fix_c_m5g_22deg_imu | 93.8% [91.3, 96.1] | MEETS | 85% (82/96) | 99% (95/96) | 93% (61/46) | 100% (96/96) | 86% (67/72) | 99% (95/96) | Touch (-14) | 0/0/0 |
| fix_c_m2g_90deg_imu | 96.7% [94.6, 98.4] | MEETS | 100% (96/96) | 99% (95/96) | 85% (57/46) | 100% (96/96) | 97% (76/72) | 99% (95/96) | none | 0/0/1 |

Label key:
- `a_` temperature. `same` = tare and use at that temperature above calibration;
  `stale±ΔT` = tare at calibration temperature, use at ΔT.
- `b_creepN x` = the listed creep times N; `neg` = the reading falls under load.
- `c_mXg_θdeg±` = X g of sensing-side mass, pose change θ after the tare (± sign of
  `base_accel`); `fix` = tare in the pose of use.
- `d_rangeR` = reading range R N.
- `e_` = stale tare or drift.
- `f_` = encoder.
- `g_` = converter: `lean` = 1 kSPS + 2 ms; `mild_all` = every impairment at a mild level.
- `fix_` = candidate fixes.
- `z_` = a constant reading error.

## Findings by impairment

### (a) Load-cell temperature (pub 39 mg/K zero and span)

- **Tare and use at the same temperature:** +10 K and +20 K both 95.8%, the same as the baseline
  (sim). Only span drift is left, 0.1% at 20 K, which no gate can see (calc above).
- **Tare taken cold, used warm or cold (stale tare):**
  - +5 K: 96.5% (sim)
  - +7.5 K: 96.5%
  - +10 K: 94.7% MEETS, but Touch loses 7 cases
  - **+20 K: 54.0% FAILS.** Touch 0/96, Squeeze 0/72, Fragile 44%; phantom contact.
  - **−5 K: 92.2% FAILS.** Squeeze 74%.
  - **−10 K: 79.7% FAILS.** Squeeze 0/72.
- **Threshold (sim):** cooling of about 5 K or warming of 10–20 K between tare and contact
  fails the protocol. Squeeze is the first family to fail when the cell cools, and Touch when it
  warms.
- **Cheapest fix: the free-air tare before every approach**, already in the declared procedure
  ($0). A failure then needs a 5 K change within one approach, which is seconds. Heating at
  0.5 K/s (a generous calc bound for a cell beside the motor) with a 2 s stale tare gave 96.5%
  (sim). **Not a robust fix: a thermistor with the listing coefficient.** It is perfect only if
  the unit's coefficient equals the listing (95.8%). A unit at half the listed coefficient is
  over-corrected by 0.39 gf at +20 K, giving **80.0% FAILS** with Squeeze 1/72 (sim). The listing
  value is one number with no stated spread, so per-unit compensation would need a
  two-temperature station step. That costs station time; it was not priced here.
- **Exposure that remains:** a long grasp that cannot re-tare, such as a carry, while the cell
  warms. Hold (±2 gf) and One gram (relative) do not care. The issue arises only if a light-force
  task follows without opening.

### (b) Creep (pub 1.6 g/h)

- Linear creep, proportional to load, taken at full scale (the listing states no condition):
  - ×1: 95.8% (sim)
  - ×10: 95.8%
  - ×300: 96.3%
  - ×1000: 96.5%
  - ×3000: 96.2% (One gram −2)
- **No failure.** By hand calculation, ×1000 is only 0.07 gf at the end of Squeeze, and the
  0.5 gf gate is reached near ×6900 (calc).
- The sign of creep is not published. Negative creep (the reading falls under load) is the
  harmful direction for Squeeze:
  - −×1000: **94.9% MEETS**, Squeeze 89% (−7)
  - −×3000: **90.5% FAILS**, Squeeze 67% (−26)
  - At the end of Squeeze these are −0.07 and −0.22 gf (calc), consistent with the −0.195 gf
    stale-tare result.
  - So creep fails the protocol only at about 1000–3000× the listed rate, in the negative
    direction. That is equivalent to 1.6 g per 1–4 s.
- **What this does not cover:** the listing is a slow figure, and real cells also have a fast
  anelastic part. The bench's own 0.35 s creep term at 1% of load already fails One gram and
  Squeeze (adversary, ADVERSARY.md). The 1.6 g/h listing cannot rule out a fast term. That is
  a measurement to make, not a simulation.

### (c) Gravity and pose (sensing-side mass read as force)

- The frozen drive gives the cell 2 g of moving mass on its sensing side (`sensor_mass` .002 in
  `team/final/drives.py`; not measured). The free-air tare picks up 0.774 gf for a 22° pose
  step (sim) against 0.749 gf from *m* g sin θ alone. The rest is the device's 0.066 g face mass
  and the free-air loop (test `TareHandCalc.test_pose`, within 3%).
- Tare in one pose, contact after a tilt:
  - +5°: 96.5%
  - −5°: 92.6% INCONCLUSIVE, Squeeze 76% (−19), just above the floor
  - +10°: 95.4%
  - **−10°: 80.4% FAILS** (Squeeze 3/72)
  - **+22°: 54.4% FAILS** (Touch 0/96, Squeeze 0/72)
  - **−22°: 63.1% FAILS**, with 5 new peak hazards
  - **90°: 14.1%**
- With 5 g on the sensing side, 22° gives 22.3% (sim).
- **Threshold (sim):** with 2 g, a tilt of about 5–10° between tare and contact in the harmful
  direction. A tilt that lowers the reading fails Squeeze from about 5° (−0.17 gf). A tilt that
  raises it starts costing Touch at 10° (+0.35 gf) and collapses at 22° (+0.75 gf), by phantom
  contact. This matters because the families 6–9 design tilts the fingers
  about 22° (handover §1 item 8).
- **Cheapest fix:** **tare in the pose of use** ($0, procedure): 90° with the tare in pose gives
  95.6%. Where the pose changes in contact, as when lifting and turning an object, the fix is
  **gravity compensation from pose**. Use the arm's known pose or a $1–3 accelerometer (priced
  sensor) times a declared sensing-side mass (weigh it once). The bench's `law.tip ×
  reference_a` term gives 96.7% at 90° (sim, ideal accelerometer).
- **Keep the sensing-side mass at or below 2 g.** With 5 g, even after compensation (tare in
  pose 94.1%, accelerometer 93.8%), Touch and Squeeze lose 11–14 cases. The inertial term
  *m* × (finger acceleration) is not compensated (sim). A 5 g mass with no pose change at all gives a mean of 95.8%, but Touch
  loses 6, Squeeze 4 and One gram gains 5 (sim). The leftover Touch loss after compensation
  comes from the mass itself.

### (d) Saturation (pub 780 g capacity, 936 g overload)

- The bench grades any reading past `sensor_range` as a trip. The frozen default range is
  already 7.649 N, which equals the 3132 capacity.
- Range sweep (sim):
  - 7.649 N: 95.8%
  - 5.0 N: 95.8%
  - **4.6 N: 92.6% FAILS**, One gram 63% with 23 trips
- So families 1–5 and 10 need a reading range of 4.6–5.0 N, and the 3132's capacity leaves
  **1.53–1.66× margin**.
  The largest bridge force recorded in the nominal runs was 4.638 N, in One gram (4.5 N plus
  1 gf plus loop ripple; median 4.55 N). Squeeze reached 4.12 N, Fragile 0.18 N and Touch
  0.013 N (sim, `bridge_160_48.csv`, `bridge_208_48.csv`). That is 1.65× to capacity and 1.98×
  to overload.
- **Families 6–9 are where it bites (calc):**
  - Lift allows 6 N per side: 7.649/6 = 1.27× to capacity.
  - Slip allows 7.5 N: only **1.02×** to capacity and 1.22× to the 9.18 N overload.
  - Taring removes the ±11.7 g (0.115 N) zero balance in software but not in the converter's
    range.
  - The manip lead caps the reflex at 7.3 N (MANIP.md), 1.05× to capacity.
- **Cheapest fixes (calc):**
  1. Set the converter's full scale at or above the 9.18 N overload rather than the capacity
     ($0; 20% coarser counts).
  2. Cap the slip reflex at about 6.5 N, giving 1.18× (control change; this may cost the
     inherently marginal slip cases).
  3. Add a printed overload stop under the bar so impacts such as obstruction (family 8) cannot
     strain it past 936 g ($0–1). This is **protection**, not operation: the stop must sit above
     7.5 N.
- The 5 kg 3133 would remove the issue, at about 6.4× worse resolution. It was not simulated.

### (e) Stale tare (tare, then a delay with drift)

- **Thermal drift at 0.5 K/s:** 96.3% with a 0.5 s delay and 96.5% with a 2 s delay (sim);
  0.08 gf by calc. Harmless.
- **Hysteresis branch at the tare (worst case, ±0.195 gf):**
  - +: 96.5% (sim)
  - **−: 91.8% FAILS** (Squeeze 72%)
  - The emulation is pessimistic. On the real cell the hysteresis state at the tare (unloaded,
    after a grip) persists until the force rises above about 0.2 N, so the light Touch and
    Squeeze first touch see the same branch as the tare. It is kept as a bound.
- **A drift of 1 gf/s** (about 26 K/s equivalent, unphysical) gives 13.4%. The calc threshold
  for a 2 s delay plus about 0.5 s to contact is 0.19/2.5 ≈ 0.08 gf/s (−) or 0.4/2.5 ≈
  0.16 gf/s (+). That is roughly 2–4 K/s of cell temperature.
- **Cheapest fix:** keep the tare-to-contact interval under a few seconds and keep the cell
  thermally away from the motor (it sits at the fingertip in P_priced).

### (f) Encoder (MT6701)

- All 95.8–96.1% (sim):
  - noise 0.02° and 0.1° rms (2× and 10× the 0.01° typical, pub)
  - first-harmonic INL 1.5° (pub maximum)
  - one stuck low bit and two stuck low bits (exact equivalents, test `StuckLSB`)
- **No family fails, so no threshold was reached.** The force loop closes on the fingertip cell,
  and the encoder feeds only velocity damping and approach. The handover finding that the sensor
  after the transmission decides capability is consistent with this.
- **Not covered:** a stuck high-order bit, which is a gross position fault left to embedded's
  supervisor; the I²C/SSI read latency (embedded found that encoder age above 400 µs matters);
  and magnet misalignment.

### (g) 1 kSPS converter, 2 ms latency, and everything mild together

Embedded's lean schedule samples the force at 1 kSPS (rig `force_period` 20 frames) and reads
it 2 ms late (`latency` 40 frames). The frozen bench samples at 4 kSPS with no added latency.
The per-sample noise stayed at the frozen 1.04 mN unless noted.

| Converter (sim, 96 transfer) | Retention | Weakest family |
|---|---|---|
| 1 kSPS only | 94.6% [92.2, 96.7] MEETS | Fragile 94% (−5), Squeeze 89% |
| 2 ms only | 93.7% [91.3, 96.0] MEETS | Squeeze 83% (−8) |
| **1 kSPS + 2 ms** | **91.9% [88.6, 94.9] INCONCLUSIVE** | Squeeze 76% (−15), Touch 89%, Fragile 93%; **5 new Fragile/Touch peak hazards** |
| 1 kSPS + 2 ms, noise halved (a 4× longer conversion, white noise; calc) | 93.1% [90.6, 95.6] MEETS | Squeeze 78% (−14) |

- **Mechanism (sim, device 162):** with 2 ms latency at 1 kSPS, the first touch of Squeeze
  bounces. The true force reaches 0 inside the scored window (`first_worst_gf` 1.0,
  `lightest_N` 0), and the 1 gf Touch overshoots. One gram *gains* (56 → 61 successes); I did not examine why.
- **This contradicts EMBEDDED.md's "0.5–1 kSPS and ≤2 ms latency" for this design.** Embedded
  tested the mode 4 law on other drives on 16 development devices. On P_priced with the
  relaxation predictor and transfer devices, the combination drops the lower bound below 90%.
  A hypothesis I did not test: the linear 2 kN/m spring and the predictor make the light-contact
  transient faster than on embedded's designs.
- **Everything mild at once:**
  - **79.1% [75.7, 82.3] FAILS** (Touch 46%, Squeeze 49%)
  - sign-reversed temperature and pose: 82.3% FAILS, with 14 new peak hazards
  - halved noise: 80.2% FAILS
  - The mild set is +5 K stale tare, a 5° pose change with 2 g, creep ×10, 0.5 K/s drift with
    a 1 s stale tare, MT6701 noise 0.02°, INL 1°, and a stuck LSB, on the lean converter.
  - Each level alone passes. Their offsets add (about +0.39 gf by calc, the same as a 10 K stale
    tare), and the slow converter leaves less room for them.
  - Decomposition (sim):
    - the same mild set on the frozen 4 kSPS, zero-latency path: **94.2% [91.5, 96.5] MEETS**
      (Touch −9)
    - the lean converter with the mild set but the tare taken at the pose and temperature of
      use: **91.8% [88.7, 94.8] INCONCLUSIVE**, the same as the lean converter alone (91.9%)
    - So the offsets are removed by the procedure, and the converter is what remains.
- **Cheapest fix:** keep the frozen force path (≥4 kSPS, ≤1 ms) for the fingertip cell, and tare
  in the pose and temperature of use.




## Failed hypotheses and surprises (preserved)

- **"Temperature only matters through span; the per-approach tare takes care of zero."** This is
  true only when the tare really is per-approach. With a stale tare the zero drift dominates,
  and the response is **not** linear: above about +0.5 gf the finger stalls in free air.
- **"Errors are symmetric."** They are not. Squeeze fails at −0.19 gf but tolerates +0.39 gf,
  because its final hold already sits +0.25 gf high on the hysteresis branch (sim, device 162).
- **"A thermistor plus the published coefficient fixes temperature."** It fails when the unit
  differs from the listing (80.0%).
- **"Embedded's 1 kSPS / 2 ms is safe for the leader."** For P_priced on transfer it is
  INCONCLUSIVE, with 5 new peak hazards. Each of the two alone passes.
- **"Accelerometer compensation makes a heavier sensing-side mass acceptable."** At 5 g it still
  costs 11–14 Touch or Squeeze cases.
- **"The encoder matters for this design."** Nothing in (f) changed retention by more than one
  case.
- The first light-lane run failed because a loop variable named `lab` shadowed the imported
  module. (A heavy-queue chain was cancelled before it started.) Every row was an exception. The rows were deleted and rerun; no result used them.

## What this does not cover

- Every number is simulation or calculation. The Phidgets temperature figures are single listing
  values with no stated spread or sign; real units may be better or worse.
- Temperature acts as a step between tare and use. Temperature gradients across the bridge,
  transient thermal EMF and self-heating are not modelled.
- Creep is linear in time and driven by the **request**, not the true force. A fast anelastic
  creep term exists in the bench but was left at the frozen value (0). Adversary tested it.
- Pose acts as a constant step in `base_accel`. A pose that changes *during* contact was not
  simulated. The accelerometer fix is ideal: no noise, no delay, and exact declared mass.
- Saturation is graded through the bench's `over` trip. The real reading clamps; the effect on
  the loop when the reading clamps is not modelled. Families 6–9 (where the margin is thin) are
  calc only.
- Hysteresis-at-tare cases are bounding emulations (constant ±0.195 gf), not the stateful loop.
- The lean converter keeps the frozen per-sample noise of 1.04 mN unless marked. The halved-noise
  variant assumes white noise. Embedded's full lean schedule (10 kHz current loop, 5 kHz
  encoder loop, float32) was not reproduced; only the force-sensor rate and latency were changed.
- Only 96 devices (48 pairs). Family-level thresholds have ±3–5 case granularity.
- The reference is unimpaired throughout. This measures whether the candidate still does what
  the nominal reference does, not a symmetric comparison under a shared impairment.

## Process notes (departures from defaults)

- The jobs ran in the **light lane** (`team/run`, one thread, 48 devices per job, 25–40 s each,
  run strictly one after another), not in the heavy queue. Four other investigators' heavy
  jobs were waiting, and each of my jobs fits the light-lane limits (README: under 60 s, 1 core).
  One job from my side ran at a time.
- I downloaded the MT6701 datasheet (maker's PDF via LCSC) to `docs/datasheets/mt6701/`. It is
  **not logged** in `board/datasheet-log.md`, which is outside my paths. **[INTEGRATOR]**
- No git commands. No edits outside my three paths. `team/final` was imported read-only.

## Reproduce

```
cd /home/elliot/Projects/fpga-motor-controller-board
export PYTHONPATH=$PWD
# one impairment, both halves, then merge (light lane):
revc/out/affordable/team/attack2/lane.sh a_stale+20 c_m2g_22deg+ g_lean
# reference rows are cached in revc/out/affordable/team/attack2/ref_160_96.csv
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.attack2.analyze
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.attack2.hand
revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.attack2.attack --set bridge --start 160 --n 48
revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.attack2.test_attack2
```

## Tests (`team/attack2/test_attack2.py`, 19 tests, about 3 s, all pass at 19:34 EST)

- `PrimaryUnchanged`: the rebuilt profile equals the frozen `P_priced` exactly, and the input
  array passes through untouched.
- `StuckLSB`: one or two stuck low bits equal the bench quantizer at 2× or 4× resolution with a
  grid shift, up to a constant (exact).
- `TareHandCalc`: the tare picks up 39 mg/K × 10 K to within 2%, and (2 g + face mass) × g
  sin 22° to within 3%.
- `CreepInput`: the injected creep equals the hand integral to within 1e-9 gf.
- `TouchShift`, `SqueezeTailShift`: simulation versus hand calculation in the linear range,
  within 0.06 and 0.03 gf.
- `PhantomContact`, `Failures`, `MoreFailures`, `KnownFailures`: a known-answer case for every
  impairment that did not MEET (21 labels). Also the pose fixes (re-tare, accelerometer) on
  device 160, NTC over-correction on 163, and a range trip on 172.

## Files

- Code: `revc/force/affordable/team/attack2/{attack,hand,analyze,test_attack2}.py`
- Outputs: `revc/out/affordable/team/attack2/`. Per-label CSVs `<label>_160_96.csv` (and the
  halves), `ref_160_96.csv`, `table.md`, `summary_all.json`, `bridge_*.csv`, lane logs.
- Datasheet: `docs/datasheets/mt6701/MT6701-lcsc-C2856764.pdf` (out of git).
