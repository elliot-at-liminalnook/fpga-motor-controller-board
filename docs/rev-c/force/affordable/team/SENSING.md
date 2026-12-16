# Which cheap sensor still lets a finger do the work? (Investigator 3, sensing)

**Status: last update 17:42 EST 2026-12-16.** Every number is labelled: *sim* (frozen single-finger bench), *calc* (our calculation), *pub* (published measurement), *price* (source price with date). No physical measurement of any of these sensors in a finger exists.

## Conclusion

**Headline: the minimum hardware for the six bench families is a contact-side force sensor with ≤1 % gain error, a free-air tare, ≤0.2 gf hysteresis, ≤0.1 % creep and ≤~1×10⁻⁴ N/√Hz noise; speed barely matters. A $12.62-parts strain-gauge bar meets it and keeps 89.7–92.3 % of reference successes; a $6.18 two-Hall spring keeps 84.8–90.6 % if its spring is nearly hysteresis-free; sensorless, FSR, HX711-rate and magnetic-skin options fail. No sensor fixes the One-gram family, which the controller loses.**

1. **Every bench family (Touch, Fragile, One gram, Hold, Squeeze, Track) needs a force or deflection sensor at the contact.** Motor current plus encoder, even with a friction model and cogging map fitted per device on the scored data itself (optimistic), leaves 16–19 gf (gram-force) RMS (root-mean-square) error on the gm28 direct drive and 32–72 gf on geared motors (*sim*). The tasks need 0.5 gf (Touch), 1 gf (Fragile), 2.5 gf RMS (Track), 5 gf (Hold). Hand calculation: a stationary transmission holds any force within ±(dry friction + efficiency loss × force) = ±12.3 gf at 1 N on the gm28 without changing current (*calc*). The learn investigator reached the same floor with neural estimators (0.094 N best RMS, bulletin 16:51).
2. **Converter speed is not the constraint; error *character* is.** Nothing is lost down to a 400 Hz sensor output with 5 ms extra latency, or with 3 gf quantization (*sim*). The decisive sensor properties, in order (*sim*, 24 devices, one at a time):
   - **gain error**: 3 % kills One gram, Hold, Squeeze and Track (0/24). Station calibration of gain to better than ~1 % is mandatory.
   - **zero error**: 0.5 gf kills Touch (24→3) and Squeeze (19→0). A free-air tare before each approach is mandatory (the adversary showed it works).
   - **creep** (slow relaxation after a load change): 0.1 % harmless, 0.3 % halves One gram, 1 % kills One gram and Squeeze.
   - **hysteresis**: ±0.2 gf harmless for a fast, quiet bar reading, ±0.5 gf kills Squeeze (19→1); a slower, noisier Hall reading needs about ±0.1 gf.
   - **noise density** (noise per root hertz): equivalent to 0.003 N per 4 kHz sample harmless, 0.01 N mild loss, 0.03 N kills Touch, One gram, Squeeze.
3. **Cheapest sensing that comes close to a strain-gauge bridge: two Hall-effect sensors reading a stiff steel spring (~$6.18 parts, ~$18.43 installed allowance) — but only if the spring's hysteresis is held to about ±0.1 gf, its 0.35 s creep to 0.1 %, and the gain is temperature-compensated to ~0.5 %. With the ±0.2 gf hysteresis first assumed it does not generalize.** On the 72 development devices the design was chosen on, it retained 90.0 % [86.7, 93.0] of reference successes against 92.3 % [89.5, 95.0] for the $12.62-parts amplified bar (*sim*). On 48 *tune* devices not used for that choice it fell to **82.6 % [78.3, 86.8]** against 89.7 % [86.8, 93.1] for the bar; Squeeze 68 % (below the 75 % floor) against 100 %. The decomposition on tune (Squeeze successes /48, bar 38): the 15 N/mm spring alone costs 4 through the 8 mm travel cap (34); ±0.2 gf spring hysteresis on the slower Hall reading costs another 6–8 (26–28); at ±0.1 gf it costs about 2 (31–32), close to zero hysteresis (32–33). Even the ±0.1 gf version retains only **84.8 % [81.1, 88.1]** on tune (Squeeze 82 %, One gram 27 % vs the bar's 38 %), about 5 points below the bar. **So the bar-class cell stays the leader sensor; the two-Hall spring is a conditional research lead that saves ~$6 of parts (~$9–25 installed) at a cost of ~2–7 retention points.** **Neither sensor passes the protocol**: One gram is kept at 58 % (bar) and 55 % (Hall) on 72 devices, below the 75 % family floor; that loss is the controller's on relaxing materials (adversary, 17:04), not the sensor's. The spring conditions are assumptions, not measurements: they are the experiment to do first on real hardware. The adversary found the ±0.2 gf version at 90.2 % on 16 transfer devices and 89.4 % on 48 transfer devices with an N20 capstan drive (Squeeze 70.7 %, bulletin 17:09), falling further with uncompensated temperature (−3 points per 10 K).
4. **Ruled out for precision families:** HX711-class 80 samples/s converters (fails even as an optimistic bound: 34.7 % retention), force-sensing resistors (datasheet actuation ~0.2 N is above the 0.10 N Fragile target; 0 %), magnetic skins used as normal-force sensors (real-data error from SKINS.md gives 2.8 %), sensorless current (0 %). A single cheap Hall sensor (one TMAG5273, 32x averaging) reaches only 70 %.
5. **Families 6–9 (not in the bench, *calc* + manip's model):** Lift and Slip can be passed by a fixed squeeze without a force sensor (manip, 16:49). Obstruction detection within 15 ms needs a contact sensor here: the soft cable makes force rise at only 12 N/s, so a 0.3–0.6 N current threshold takes 26–51 ms (*calc*). Let go needs a placement observable (manip: pad sensor + tilt 84/96, shear skin 96/96). A 3-axis Hall sensor gives shear for free in principle, but its normal reading is then corrupted by lateral magnet motion (below).

## Terms

- **gf (gram-force)**: 0.00980665 N, the weight of one gram.
- **Hall-effect sensor**: a chip measuring magnetic field. On a spring, a magnet moves with force, so field indicates force.
- **Noise density**: noise RMS divided by the square root of bandwidth. A slower converter with the same per-sample noise averages fewer samples per second, so its density is *higher*.
- **Hysteresis**: the reading on loading differs from the reading on unloading at the same force.
- **Creep / relaxation**: the reading keeps changing for a while after a load change.
- **Retention**: protocol score; the fraction of cases the reference passes that the candidate also passes, averaged over families.
- **Sensorless**: contact force estimated from motor current and encoder only.

## Method

The bench (`common.cheap`: gm28 motor, mode-4 controller, development devices) reads force at the contact face (`sim/measure.hpp`). Sensor imperfections are rig fields: `force_rms` (noise per output sample), `force_period` (output period in 50 µs ticks), `latency`, `force_code` (quantization), `beta` (gain), `bias` (zero), `memory` (hysteresis half-width over a 0.2 N reversal), `relax` (fraction of a 0.35 s relaxing term), `nonlin`, `sensor_mass`. World fields `beam_k`, `beam_b` put the reading on a compliant beam (the sensing spring). The controller is unchanged and is not told about any error. Every candidate with a gain or zero error is also run with the opposite sign; a case counts as passed only if both signs pass (`analyze.py`).

## Results

### E1. One sensor field at a time (sim, 24 devices 0–23)

Successes out of 24. Reference ($805 hinge) on the same devices: 24, 24, 10, 24, 20, 24. Bench baseline (bridge + amplifier, perfect gain): 24, 24, 11, 24, 19, 24.

| Setting | Touch | Fragile | One gram | Hold | Squeeze | Track |
|---|---:|---:|---:|---:|---:|---:|
| baseline (noise 0.00104 N per 4 kHz sample) | 24 | 24 | 11 | 24 | 19 | 24 |
| noise 0.003 / 0.01 / 0.03 / 0.1 N | 24/23/4/0 | 24/24/21/1 | 11/8/2/0 | 24/24/24/9 | 19/17/1/0 | 24/24/24/19 |
| output 2 kHz / 1 kHz / 400 Hz / 200 Hz | 24/24/24/24 | 24/24/24/21 | 11/10/9/3 | 24/24/24/23 | 19/19/19/10 | 24/24/24/16 |
| latency +0.5 / 1 / 2 / 5 ms | all 24 | all 24 | 11/10/10/9 | all 24 | all 19 | all 24 |
| quantization 1 / 3 gf (0.001/0.003 N) | 24 | 24 | 11 | 24 | 19 | 24 |
| zero +0.2 / +0.5 / +1 / +2 / −1 / +5 gf | 24/3/0/0/0/0 | 24/24/0/0/9/0 | 12/12/11/11/10/12 | 24/24/24/9/24/0 | 19/0/0/0/0/0 | 24/24/24/24/24/0 |
| gain 0.97 / 0.9 / 0.8 / 1.1 | 24 | 24/3/0/16 | 0 | 0 | 0 | 0 |
| hysteresis ±0.2 / 0.5 / 1 / 3 / 10 gf | 24/24/24/24/3 | 24/24/16/0/0 | 11/11/10/1/0 | 24/24/24/0/0 | 19/1/0/0/0 | 24/24/24/24/0 |
| creep 0.1 % / 0.3 % / 1 % / 3 % / 10 % / 30 % | 24/24/24/24/24/24 | 24/24/24/24/24/0 | 10/5/0/0/0/0 | 24/24/24/24/24/0 | 19/19/0/0/0/0 | 24/24/24/24/24/0 |
| nonlinearity up to 0.1 N at full scale | 24 | 24 | 10–11 | 24 | 19 | 24 |
| sensing-side mass 5–20 g | 24 | 24 | 10–12 | 24 | 19 | 24 |

Files: `revc/out/affordable/team/sensing/sweep_<field>.csv`. What this does not cover: the error types are applied one at a time; temperature fields (`temp0`, `temp1`) are inactive because the bench jobs hold temperature constant; shear and off-centre fields are inactive because these families apply no side load.

**Hand calculations (tests in `test_sensing.py`):**
- *Noise*: the mode-4 loop (ω = 95 rad/s ≈ 15 Hz) passes sensor noise with an equivalent bandwidth of π/2 × 15 = 23.6 Hz of a 2 kHz band, so contact noise ≈ 0.109 × sensor noise. Touch needs 3 × that < 0.5 gf → threshold 0.015 N. Sim: 23/24 at 0.01 N, 4/24 at 0.03 N. Test fails if 0.01 N keeps <90 % of baseline Touch or 0.03 N keeps >50 %.
- *Creep*: at the first One-gram window the 0.35 s term still carries relax × 4.5 N × e^(−0.25/0.35) and moves 43.5 % of that across a 200 ms window; 0.25 gf tolerance → relax* = 0.26 %. Sim: 0.1 % keeps 10/11, 0.3 % keeps 5/11. Test tolerance: 0.1 % keeps ≥80 %, 0.3 % ≤70 %.
- *Gain*: Hold needs mean within 0.02 N at 1 N → |gain error| < 2 % (adversary and calib agree).

### E2. Sensorless observability (sim)

Run the bridge-controlled finger, record what a sensorless estimator could see (q-axis current, encoder velocity and position), fit `F = a·i + b·tanh(v/v0) + c·v + d + cogging sin/cos` on 8 train devices, test on 8 development devices, plus a per-device in-sample fit (an upper bound on what a calibration station could achieve).

| Motor | dither | population RMS (Hold window) | per-device in-sample RMS | worst |
|---|---|---:|---:|---:|
| gm28 | off | 20.0 gf | 16.0 gf | 86.5 gf |
| gm28 | 239 Hz | 14.7 gf | 9.4 gf | 61.6 gf |
| roller | 239 Hz | 13.0 gf | 10.6 gf | 49.6 gf |
| micro / hpcb / dc25 | 239 Hz | 31–38 gf | 19–26 gf | 78–80 gf |

Hand calculation: gm28 dry friction 0.025 A × 11.32 N/A × 0.28 = 0.079 N, efficiency loss 4.2 % → static band ±12.3 gf at 1 N; a uniform error over it has RMS 7.1 gf. Sim per-device RMS is 16 gf, 2.3× the uniform-band RMS: inertia, cable dynamics and the remaining cogging add to it. Test tolerance: 0.5–3× the band RMS, and ≥10× the 0.5 gf Touch tolerance. Files: `sensorless_<motor>_<dither>.csv`. Not covered: a sensorless controller would also lose the contact-side force *feedback* the bench controller uses to move; the closed-loop proxy (`sensorless_gm28`, hysteresis 0.10 N) retains 0 %.

### E3. Candidate sensors (sim, 24 devices 0–23, both error signs must pass)

| Candidate | Parts $ | Retention [95 % CI] | Touch | Fragile | One gram (10 ref) | Hold | Squeeze (20 ref) | Track |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| Strain-gauge bar + OPA2388 + ADS131M04 (`bridge_amp`) | 12.62 | **95.8 %** [90.9, 100] | 100 | 100 | 80 | 100 | 95 | 100 |
| 2 × MLX90393 Hall, 5 N span + stop (`hall_mlx_x2_stop`) | 6.15 | **92.5 %** [86.7, 97.6] | 100 | 100 | 70 | 100 | 85 | 100 |
| 4 × TMAG5273 Hall, 32x averaging (`hall_tmag_x4`) | 11.82 | 88.3 % [82.9, 93.5] | 100 | 100 | 70 | 100 | 60 | 100 |
| 1 × MLX90393 Hall (`hall_mlx_soft`) | 3.36 | 85.8 % [78.9, 92.2] | 100 | 100 | 70 | 100 | 45 | 100 |
| Bar + NAU7802 at 320 samples/s | 8.57 | 79.6 % [69.3, 90.0] | 100 | 88 | 60 | 96 | 55 | 79 |
| Reflective optical (TCRT5000) on flexure, assumed budget | 1.80 | 73.5 % [65.6, 81.0] | 71 | 100 | 40 | 100 | 30 | 100 |
| 1 × TMAG5273 32x | 4.35 | 70.3 % [64.1, 76.1] | 75 | 92 | 30 | 100 | 25 | 100 |
| 1 × TMAG5273 1x, 4 kHz | 4.35 | 54.3 % | 21 | 75 | 10 | 100 | 20 | 100 |
| Bar + HX711, optimistic bound | 7.00 | 34.7 % | 92 | 75 | 0 | 33 | 0 | 8 |
| Magnetic skin (normal force) | 14.45 | 2.8 % | 17 | 0 | 0 | 0 | 0 | 0 |
| FSR 400 | 8.70 | 0.0 % | 0 | 0 | 0 | 0 | 0 | 0 |
| Sensorless gm28 (proxy) | 0 | 0.0 % | 0 | 0 | 0 | 0 | 0 | 0 |

One gram and Squeeze have fewer than 24 reference successes on 24 devices, so by the protocol every row is **unresolved** there.

**72 devices (0–71) for the top candidates (sim):**

| Candidate | vs reference [95 % CI] | One gram (33 ref) | Squeeze (55 ref) | vs bridge [95 % CI] | One gram / Squeeze vs bridge |
|---|---|---:|---:|---|---|
| Bridge + amplifier | 92.3 % [89.5, 95.0] | 58 % | 96 % | — | — |
| 2 × MLX90393, hysteresis ±0.2 gf | 91.3 % [88.1, 94.1] | 61 % | 87 % | 93.1 % [89.9, 95.9] | 68 % / 91 % |
| 2 × MLX90393, no hysteresis (devices 24–71) | 92.3 % [88.6, 95.5] | 57 % | 97 % | 95.0 % [91.7, 98.2] | 70 % / 100 % |
| 4 × TMAG5273 | 86.7 % [83.0, 90.2] | 55 % | 65 % | 89.3 % [85.8, 92.6] | 68 % / 68 % |
| **2 × MLX90393 on a 15 N/mm spring, compliance modelled (`hall_x2_stiff`)** | **90.0 % [86.7, 93.0]** | 55 % | 85 % | 93.3 % [89.8, 96.2] | 71 % / 89 % |
| Bar with 0.5 % residual gain error, both signs (`bridge_cal`) | 92.3 % [89.5, 95.0] | 58 % | 96 % | identical to the bar | — |
| Two-Hall stiff with ±0.1 gf spring hysteresis (`hall_x2_stiff_lowhyst`) | 90.6 % [87.3, 93.5] | 55 % | 89 % | — | — |

On the 48 tune devices the same two leader specs give: bar with 0.5 % gain residual 89.7 % [86.8, 93.1] (identical to the perfect-gain bar); two-Hall ±0.1 gf 84.8 % [81.1, 88.1], Squeeze 82 %, One gram 27 %. File `candidates_tune_0_48_bridge_cal_hall_x2_stiff_lowhyst.csv`.

**Squeeze decomposition (sim, 72 devices, `decompose.py`, successes /72, reference 55):** bar reading 53, and *all 19 failures are driven travel over the 8 mm cap*, not force errors; bar reading on the 15 N/mm spring 49 (23 over travel); Hall noise and rate without the spring 48 (9 miss the 0.5 gf gentle tail); Hall on the spring with zero spring hysteresis 49 (travel only); full design with ±0.2 gf hysteresis 47 (7–8 miss the tail); with ±0.1 gf hysteresis 49 for both gain signs (1 misses the tail), equal to zero hysteresis. So for the slower, noisier Hall reading the spring hysteresis must be **well below ±0.2 gf** (the bar tolerates ±0.2 gf), and Squeeze in this bench is mostly a travel problem of the soft cable.

**Geared motor (sim, Pololu HPCB 150:1 model, 24 devices):** bar 81.8 % / with dither 86.8 %; two-Hall stiff 78.3 % / 85.0 %. The sensor difference is again Squeeze (85 % vs 70 %); One gram is set by the motor (10 % → 40 % with dither) for both sensors. File `crossmotor_hpcb_24.csv`.

**Tune population (sim, 48 devices, not used to choose the design):** bar 89.7 % [86.8, 93.1]; stiff two-Hall (±0.2 gf) 82.6 % [78.3, 86.8], Squeeze 68 %, One gram 27 % vs bar 38 %; relative to the bar 86.4 % [81.2, 91.0]. Squeeze decomposition on tune (/48): bar 38, bar on spring 34, Hall without spring 32–35, Hall + spring with 0 / ±0.1 / ±0.2 gf hysteresis 32–33 / 31–32 / 26–28 (both gain signs). Files `candidates_tune_0_48.csv`, `decompose_squeeze_tune_48.csv`. **The development-population result overstated the Hall design by about 5 points; selection on one population and confirmation on another mattered.**

On devices 24–47 alone, the stiff design's Squeeze (17/18 reference) equals the bar's (17) with or without spring hysteresis, and a bar-quality (low-noise) reading on the same 15 N/mm spring also gives 17: that 24-device subset cannot separate hysteresis, noise and travel. File `candidates_development_0_72_hall_x2_stiff.csv`.

The spring's hysteresis costs Squeeze; the Hall's noise density costs One gram. Every case's other four families are kept at 100 %. Files `candidates_development_0_24.csv`, `candidates_development_24_48.csv`. File: `candidates_development_0_24.csv`; analysis `python3 -B -m revc.force.affordable.team.sensing.analyze <csv>`.

**Cheapest sensing that keeps each family (sim, ≥90 % of reference successes on 24 devices, both error signs):**

| Family | Cheapest keeper | Parts $ | Note |
|---|---|---:|---|
| Touch | 1 × MLX90393 Hall | 3.36 | optical flexure keeps 71 % |
| Fragile | optical flexure (assumed budget) | 1.80 | every Hall option keeps ≥75 % |
| Hold | optical flexure; 1 × TMAG5273 at 4 kHz | 1.80 / 4.35 | tolerant of noise, intolerant of gain error |
| Track | optical flexure | 1.80 | tolerant of noise; needs ≥400 Hz |
| Squeeze | strain-gauge bar + amplifier (95 %) | 12.62 | 2 × MLX90393 keeps 85 % (≥75 % floor, <90 %) |
| One gram | none reach 90 %; bar 80 %, 2 × Hall 70 % | — | unresolved: reference has only 10 successes |
| Lift, Slip | none needed in manip's model (fixed squeeze) | 0 | not in this bench |
| Obstruction | contact sensor (calc: current-only takes 26–51 ms vs 15 ms) | ≥1.80 | not in this bench |
| Let go | needs a placement observable (manip: pad sensor + tilt, or shear) | ≥3.36 | not in this bench |

**One-number spec (calc, test `EquivalentNoise`):** convert each candidate's noise to the 4 kHz per-sample noise with the same density, σ_eq = σ × √(4000 / f_out). The Hall/optical/bridge ranking by retention follows σ_eq exactly (Spearman ρ = −1): bridge 0.001 N, 2×MLX 0.0049, 4×TMAG 0.0085, 1×MLX 0.0103, optical 0.0127, 1×TMAG avg 0.017, 1×TMAG fast 0.029. Squeeze is kept only below about σ_eq = 0.005 N, i.e. 0.005/√2000 ≈ 1.1 × 10⁻⁴ N/√Hz.

### E4. Where each candidate's numbers come from

| Candidate | Source of each modelled parameter |
|---|---|
| Bridge + amplifier | Noise 0.106 gf/sample: BRIDGE.md calculation (OPA2388 SBOS777D, ADS131M04 SBAS890D). Hysteresis ±0.195 gf, nonlinearity 0.39 gf: Phidgets 3132_0 listing maxima. Gain assumed station-calibrated exactly. |
| HX711 | 90 nV RMS at gain 128, 80 SPS; settling 50 ms (Avia HX711 datasheet p. 2). 3.385 µV/gf from 800 µV/V × 3.3 V / 780 gf. Bench cannot represent a 12.5 ms period; 5 ms period + 5 ms latency is an *optimistic* bound. |
| NAU7802 | 150 nV at 80 SPS (BRIDGE.md, datasheet rev 2.7 p. 4); doubling at 320 SPS is an *assumption*. |
| Hall (TMAG5273) | Z noise 68 µT (1x, 50 µs) / 11 µT (32x, 825 µs), offset drift 3 µT/°C, sensitivity drift ±5 %: TI SLYS045C §5.7 p. 8, §5.11 p. 10. |
| Hall (MLX90393) | Z noise ≈7.7 µT RMS at 1.3 ms, highest gain: Melexis rev 012 Fig. 3 p. 16 (read from the plot). |
| Magnet | N42 Br ≈1.3 T (Indigo Instruments N42 page); Br temperature coefficient −0.12 %/°C (E-Magnets UK data sheet). Field from the textbook on-axis formula (`hall.py`). |
| Spring hysteresis 0.002 N, creep 0 | *Assumption* for a steel flexure; unmeasured. Adversary: printed PLA flexure creep 0.12 % (Latsch et al. 2023) is near the threshold. |
| Optical | TCRT5000 Vishay 83760 Fig. 9 p. 4 (≈60 %/mm near side), Fig. 5 p. 3 (CTR 0.1–0.3 %/°C), read from plots; ADC noise budget *assumed*. |
| FSR 400 | Interlink datasheet p. 2: actuation ~0.2 N, hysteresis +10 %, repeatability ±2 % / ±6 %, drift <5 % per decade of time. Dead zone represented by a 0.02 N zero error (bench has no dead-zone field: *optimistic*). |
| Magnetic skin | SKINS.md real-data errors (14.98 gf RMS new skin; 3.88 gf RMS at 0–20 gf); the split into noise/hysteresis/gain is our *assumption*. |

Datasheets were downloaded today to `revc/out/affordable/team/sensing/datasheets/` (SHA-256 below), not to `docs/datasheets/`, because this investigator may write only in its own paths. [INTEGRATOR] please log them in `board/datasheet-log.md`.

### E5. The Hall design is range-limited, travel-limited and shear-sensitive (calc + sim)

- **Range-limited** (*calc*, `hall.py`): force noise ≈ k × σ_B / (dB/dz). Across magnet sizes and spring stiffnesses it collapses to F_span × σ_B / usable field span (~25–30 mT inside the ±40 mT range): 530–590 N/T for every reasonable design with a 7.5 N span. Halving the sensed span (hard stop at 5 N) or averaging two sensors is what lowers noise, not a softer spring.
- **Travel-limited** (*sim*, `compliance.py`, 16 devices): the bench finger already uses 7.6–7.9 mm of the protocol's 8 mm driven-travel cap at 4 N because the cable is soft (600 N/m). A sensing spring adds F/k. 15 N/mm keeps 11/13 Squeeze, 7.5 N/mm 9/13, 3 N/mm 6/13; every loss is a travel violation (device 1: 7.57 → 8.38 mm sim vs 7.57 + 0.82 = 8.39 mm calc). Raising beam damping from 0.8 % to 15 % or cutting tip mass to a quarter changes nothing. So the sensing spring must be stiff (≥15 N/mm) *or* replace part of the cable's compliance (mech domain).
- **A stiff design keeps the noise** (*calc*): a 1 × 1 mm magnet at 1.4 mm on a 15 N/mm spring gives 0.31 gf per MLX90393 conversion at 1 N, 0.19 gf at 4.5 N.
- **Shear coupling** (*calc*, dipole model, test `ShearCoupling`): a sideways magnet shift r lowers Bz by 3(r/z)²: 0.1 mm at a 4 mm gap reads 3.4 gf low, 0.03 mm reads 0.3 gf. Small gaps are worse. Either make the spring ≥30× stiffer sideways than along the axis (mech's folded double parallelogram) or calibrate Bz against the chip's own Bx, By on a combined-load station. This is also the route to shear sensing for Let go and Slip, untested.
- **A gain-only station is not enough for a Hall spring** (*calc*, `hall.calibration_error`, test `StationCurve`): the field is strongly curved in gap, so a zero-plus-gain line through two loads leaves up to 46 gf error over 0–5 N (parabolic hand estimate agrees within a factor of 2). A cubic through 5 loads leaves 0.50 gf; a quartic through 9 loads 0.05 gf (noise-free, exact station standard). The calibration investigator's gain-only station (bulletin 16:49) therefore under-prices this design: count about nine loaded points per finger, plus temperature points if the gain compensation is fitted per unit.
- **Stray fields from motor current** (*calc*, Ampère's law, test `StrayField`): a single motor lead carrying 1 A reads as 40 µT at 5 mm, 20 µT at 10 mm and 10 µT at 20 mm, i.e. 2.4 / 1.2 / 0.6 gf through the 590 N/T design ratio, and it moves with the motor current, so a tare cannot remove it. A twisted or adjacent go-and-return pair (1 mm apart) falls to 0.48 / 0.12 / 0.03 gf. Design rule: route phase leads as tight pairs at least 10 mm from the sensor, or read the two Hall sensors differentially on opposite sides of the magnet so a uniform field cancels. The gimbal rotor's own multipole field was not estimated.
- **Moving mass and pose** (*calc*): every gram on the sensing side reads 1 gf when the finger turns from horizontal to vertical. A 0.5 g pad is at the Touch tolerance, so tare in the pose of use.
- **Temperature** (*calc*): Br −0.12 %/°C makes a 0.33 mm, 15 N/mm design drift ~3–14 gf/°C at zero if the magnet sits in a biased field (`hall_budget.csv`). A free-air tare removes it before each approach; within a 2 s task a 0.1 °C change is 0.3–1.4 gf, close to the Touch tolerance. The span drifts 1.2 % per 10 °C — above the ~1 % gain budget — so temperature compensation with the chip's thermometer is required. A field-null arrangement (magnet moving across the sensor so Bz or Bx is zero at zero force) turns remanence drift into a span error only; untested.

### E6. Installed cost per finger (calc, allowances labelled)

| Option | Parts (source prices) | Board share (allowance) | Labour incl. 3 min station (allowance, $45/h) | Installed |
|---|---:|---:|---:|---:|
| Bridge + amplifier + ¼ ADS131M04 | 12.62 | 1.00 | 13.50 | **27.12** |
| 2 × MLX90393 Hall on steel spring | 6.18 | 1.00 | 11.25 | **18.43** |
| 4 × TMAG5273 Hall | 11.82 | 1.50 | 11.25 | 24.57 |
| Sensorless | 0 | 0 | 0 | 0 |

Prices: TMAG5273 $3.386 at 1–9, $2.6378 at 30+ (LCSC C3716049, read in a browser by econ 2026-12-16; my earlier search-snippet figure of $1.33 was wrong and is not used). K&J D21B-N52 magnet $0.168 each. MLX90393 $2.39 at 1 (LCSC C2649492, econ bulletin 17:01). HX711 $0.50 and FSR 400 ~$8.50 are search-engine snippets: **unverified**. The Hall rows charge only 3 station minutes, but a Hall spring needs a ~9-point curve (E5), so its station time is under-counted. The econ investigator's full boundary (yield, 9 starts per 8, bring-up) gives +$18.36 for a Hall sensor and +$43.66 for a load cell on an N20 base (`revc/out/affordable/team/econ/sensing_increment.csv`); prefer those for tier decisions. At a $150 finger, sensing is 12–30 % of the budget.

## Minimum sensing specification (what to buy or build)

Derived from E1 (*sim*, one field at a time, gm28 mode 4) and E5 (*calc*). A sensor at the contact that meets every line keeps the bench families as well as the reference's bridge does; none of it fixes the controller's One-gram gap.

| Property | Requirement | Basis |
|---|---|---|
| Zero | tare in free air, in the pose of use, before each approach; drift during a task <0.2 gf | 0.5 gf zero error kills Touch, Squeeze |
| Gain | within ~1 % after calibration and over temperature | 3 % kills four families; Hold needs <2 % |
| Curve | multi-point station calibration for any spring-and-field sensor (≈9 loads) | E5 calibration calc |
| Hysteresis | ≤ ±0.2 gf for a bar-quality reading; ≤ ~±0.1 gf for the two-Hall reading | ±0.5 gf kills Squeeze; decomposition |
| Creep (0.35 s) | ≤ 0.1 % of the load change | 0.3 % halves One gram |
| Noise density | ≤ ~1 × 10⁻⁴ N/√Hz (0.005 N per sample at 4 kHz) | σ_eq ranking |
| Output rate / latency | ≥ 400 Hz / ≤ 5 ms (bench outer loop stays 4 kHz) | no loss in E1 |
| Series compliance | ≥ 15 N/mm with the bench cable, or counted in the 8 mm travel budget | E5 travel |
| Shear coupling | lateral stiffness ≥ ~30× axial, or Bx/By-compensated | E5 dipole calc |

## Candidate architectures for the integrator

| Sensing | Parts $ (source) | Installed $ (allowance) | Evidence | Status |
|---|---:|---:|---|---|
| A. 2 × MLX90393 + 1 × 1 mm N52 magnet on a 15 N/mm steel flexure, hard stop at 5 N, differential read | 6.18 | ~18.43 (econ full boundary +18.36) | 90.0 % [86.7, 93.0] on 72 dev, **82.6 % [78.3, 86.8] on 48 tune** at ±0.2 gf hysteresis; ±0.1 gf: 90.6 % dev, 84.8 % [81.1, 88.1] tune (sim); adversary 89.4 % on 48 transfer | research lead only: ~5 points below the bar on tune even at ±0.1 gf; conditional on spring hysteresis, creep and temperature compensation |
| B. Phidgets 3132_0 bar + OPA2388 + ¼ ADS131M04 | 12.62 | ~27 (econ +43.66) | 92.3 % [89.5, 95.0] dev 72, 89.7 % [86.8, 93.1] tune 48 (sim) | **safer choice** (integrator's leader uses it); does not fit a 10 mm fingertip (BRIDGE.md); its own compliance is NOT modelled (bench bar is rigid) |
| C. 4 × TMAG5273 (cheapest verified Hall price) | 11.82 | ~25 | 86.7 % (sim) | dominated by A |
| D. Sensorless (current + encoder) | 0 | 0 | 0 % on families 1–5, 10 (sim) | only for Lift/Slip-type work (manip) |

## Failed hypotheses (preserved)

- *Motor current with a calibrated friction model can replace a force sensor on a low-friction direct drive.* Falsified: 16 gf RMS per-device in-sample (gm28), 9 gf with dither, against 0.5–5 gf needed (E2).
- *A single cheap 3-axis Hall sensor on a spring matches a strain-gauge bridge.* Falsified at the TMAG5273's datasheet noise: 54–70 % retention (E3).
- *A softer sensing spring improves Hall resolution.* Falsified by calculation (range-limited) and costs travel in the bench (E5).
- *An HX711 at 80 samples/s is enough because only slow families matter.* Falsified even as an optimistic bound: Track 2/24, Squeeze 0/19 (E3).
- *Magnetic skins (AnySkin-style) can serve as the normal-force sensor.* Falsified with the real-data error level from SKINS.md: 2.8 % (E3).
- *Sensor fusion: motor current can fill in the fast band of a noisy Hall reading (complementary filter).* Falsified offline (`fusion.py`, gm28, 8 devices, per-device in-sample current model): the current-estimate error above 5 / 20 / 50 Hz is still 15.5 / 14.4 / 12.6 gf RMS in the graded windows, while the Hall noise a low-pass would remove is only 0.03–0.10 gf (calc). The current error is fast (control activity, inertia, cogging), not a slow friction offset, so it cannot be split off by frequency.
- *Lowering the controller's force-filter corner (fc 170 → 100 → 60 Hz) recovers the noisy Hall sensors.* No effect on 12 tune devices (1 × MLX90393 Squeeze 4/4/3 of 12; 1 × TMAG5273 1/1/1).
- *FSRs are a cheap force sensor for gentle touch.* Datasheet actuation ~0.2 N exceeds the 0.10 N Fragile target and 1 gf Touch; 0 % even with an optimistic dead-zone model.

## What this does not cover

- No physical sensor; no spring hysteresis or creep measurement; no temperature in the bench jobs; no stray field from the motor magnets near a Hall sensor (a gimbal motor is a strong field source; distance and shielding unassessed).
- Families 6–9 only by calculation and the manip investigator's separate model.
- One controller (mode 4) not retuned for any sensor. A controller tuned for a noisier sensor could recover some loss.
- The bench friction model of each drive is itself an uncertain assumption (`prototype.configuration`).
- Retention at One gram and Squeeze is unresolved on 24 devices (reference successes <24).

## Ranked next experiments

1. **Measure a steel flexure's hysteresis and 0.35 s creep** at 0.1–5 N on the calibration station (the two assumptions that decide architecture A). Kill criterion: hysteresis >0.2 gf or creep >0.1 %.
2. **Temperature-compensate the Hall gain** with the on-chip thermometer over 20–45 °C; kill criterion: residual gain error >1 %.
3. **Re-run A with a single bench change at a time on the transfer population** (adversary) and with the manip model for Let go (shear from Bx/By).
4. **Make the sensing spring the series spring** (mech): if the cable's 600 N/m compliance is replaced by a stiffer cable, the Hall spring no longer competes for travel.
5. **Model the rotor's stray field** and the motor lead routing in the finger layout.

## Open questions

- Is the bench's 0.35 s relaxing term the right shape for a steel flexure's anelastic creep? Real creep has several time constants.
- Can the controller be told the sensing spring (calibrated compliance) so the travel penalty shrinks?
- What does a station-grade multi-point curve cost in station minutes (calib/econ)?

## Items for the integrator

- Log the six datasheets above in `board/datasheet-log.md` (this investigator may not write there).
- The bench's jobs hold temperature constant and apply no side load, so `temp0`, `temp1`, `shear`, `offcenter` are untested by every team member's bench run; temperature and shear conclusions are calculations.
- Squeeze in this bench fails mostly through the 8 mm driven-travel cap when any series compliance is added: worth a protocol note so that compliant designs are judged on purpose.
- Rule departures (CLAUDE.md): datasheets were stored in this investigator's scratch directory rather than `docs/datasheets/`, and not logged in `board/datasheet-log.md`, because the team rules restrict writes to owned paths. `make check` was not run (heavy and outside scope); `python3 -B -m unittest revc.force.affordable.team.sensing.test_sensing` passes (15 tests).
- Hall station time: a ~9-point curve per finger, not the 3-minute gain-only allowance used here.

## Reproduce

```sh
R=revc/force/affordable/team; S=revc.force.affordable.team.sensing
$R/q python3 -B -m $S.sweep --reference baseline force_rms force_period latency force_code
$R/q python3 -B -m $S.sweep bias beta memory relax nonlin sensor_mass
$R/run python3 -B -m $S.sweep relax_fine
$R/run python3 -B -m $S.sensorless gm28; $R/run python3 -B -m $S.sensorless gm28 --dither
for m in micro hpcb dc25 roller; do $R/run python3 -B -m $S.sensorless $m --dither; done
$R/q python3 -B -m $S.candidates 24 0
$R/q python3 -B -m $S.candidates 48 24 bridge_amp hall_mlx_x2_stop hall_x2_no_hysteresis hall_tmag_x4
$R/q python3 -B -m $S.candidates 72 0 hall_x2_stiff --noref
$R/q python3 -B -m $S.compliance 16
$R/q python3 -B -m $S.crossmotor hpcb 24
$R/q python3 -B -m $S.candidates 48 0 bridge_amp hall_x2_stiff --pop tune
$R/run python3 -B -m $S.decompose; $R/run python3 -B -m $S.fusion
$R/run python3 -B -m $S.hall; $R/run python3 -B -m $S.budget
$R/run python3 -B -m $S.analyze revc/out/affordable/team/sensing/candidates_development_0_24.csv
python3 -B -m unittest revc.force.affordable.team.sensing.test_sensing
```

## Datasheets consulted (2026-12-16, SHA-256)

| File | Document | SHA-256 |
|---|---|---|
| tmag5273.pdf | TI SLYS045C (Apr 2026) | `3fed45fde64b43affb501a9cc1408e527741df93c576987180c02f3bd5738a88` |
| mlx90393.pdf | Melexis MLX90393 rev 012 | `b622dfc463eeb13cee8397ad3f01a5df2d8c506197fdb37154845449845cbfa2` |
| hx711.pdf | Avia HX711 (SparkFun copy) | `6050e88a5e938ff9ac3292bfbc9fea2afa0ca73d1a649d5398ae8de5ab7c017e` |
| tcrt5000.pdf | Vishay 83760 rev 1.7 | `fbf04bfbc82a74ab339756fd0c975522bef64c75cdbd78ea97b348166c2b61b4` |
| fsr400.pdf | Interlink FSR 400 series (TeachEngineering copy) | `149c7d9d1bcae0e28a215fc4d0097fefffb037402b98d6727ee1b0d761c0cccb` |
| tmag5170.pdf | TI TMAG5170 (downloaded, not used) | `9a888e7e03c7f68c15a6f18b6773a9821fcedb01d236a671fe2e81eeaf3a0d6a` |

The HX711 and FSR copies are third-party mirrors of the maker's datasheet, not the maker's own site.
