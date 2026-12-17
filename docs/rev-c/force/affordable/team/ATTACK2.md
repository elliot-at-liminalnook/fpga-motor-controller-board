# Attack 2: sensor, pose and converter impairments on the frozen primary P_priced

Investigator slug `attack2` (round two). Status: DRAFT 19:10 EST 2026-12-16, being updated.
**Simulation and calculation only. No physical measurement exists of any design here.**
Labels: **sim** = this repository's frozen snapshot simulation; **calc** = hand or script
calculation; **pub** = a published maker's figure, cited; nothing here is a source price.

## Conclusion (read this first)

PENDING_CONCLUSION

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

So the zero error that survives the tare must stay within about **−0.15 to +0.35 gf** (sim;
96 transfer devices; the edges are where the first family falls below the 75% floor). That
band is the specification. Each impairment below is a way to use it up.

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

PENDING_TABLE

## Findings by impairment

PENDING_FINDINGS

