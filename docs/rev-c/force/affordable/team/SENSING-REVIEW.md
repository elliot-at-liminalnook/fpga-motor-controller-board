# Independent review of SENSING (low-cost force and tactile sensing)

Verifier: independent session, 2026-12-16, 17:40–18:05 EST. I tried to refute
the report. I re-ran the investigator's tests and the cheapest reproductions,
read the code for information leaks, checked the hand calculations against the
cited datasheets, and ran three new checks. Light jobs went through `team/run`.
Three short heavy jobs went through `team/q`, one at a time. Scratch scripts and
outputs are in `revc/out/affordable/team/verify-sensing/`. I did not edit the
investigator's code. Every number below is a simulation or a calculation. None
of it is a physical measurement.

## Verdict

**Mostly supported. The main conclusion holds, including on unseen devices.**
In this bench, a contact-side force sensor is needed, and a bar or a two-Hall
spring gets close to the reference. One gram fails because of the drive and
controller, not the sensor. Every simulation row I re-ran matched the saved
CSVs exactly (336 of 336 rows). All 15 tests pass. I found no controller or
estimator that reads hidden truth.

New evidence from the **transfer population** (48 devices the investigator
never saw):

| Design | Mean retention [95 % interval] | One gram (25 ref.) | Squeeze (41 ref.) |
|---|---|---|---|
| Bar (`bridge_cal`) | 89.7 % [86.3, 93.1] | 48 % | 90 % |
| Hall A, ±0.1 gf hysteresis | 87.6 % [84.2, 91.2] | 40 % | 85 % |
| Hall A, ±0.2 gf hysteresis | 87.8 % [84.3, 91.7] | 44 % | 83 % |

Both designs fail the 75 % family floor because of One gram, as the report
says. On transfer devices Hall A is about 2 points below the bar, not the 5 to 7
points seen on the tune population.

**One statement is wrong, and six are overstated.**

- **Wrong:** "3 gf quantization cost nothing." The grid tested 0.003 N, which
  is 0.31 gf. That is a unit error. At 0.01 N (1.02 gf), One gram and Squeeze
  each lost one case.
- **Overstated:** the claim that Hall A works "only if" spring hysteresis is
  ±0.1 gf rather than ±0.2 gf. On transfer devices the two are
  indistinguishable.
- **Overstated:** the Hall noise figure. The MLX90393 noise used (Fig. 3) is
  for the highest gain, GAIN_SEL = 0x7. At that gain the sensor cannot read the
  24–38 mT field the design uses. Doubling the noise gives 84.1 % on transfer.
- **Overstated:** the shear figure applies to a different design. For Hall A
  it is about 4 times larger.
- **Overstated:** "Latency up to 5 ms and 400 Hz output cost nothing."
  Each costs 2 of 11 One gram cases.
- **Overstated:** "retention ranks exactly by σ_eq across bar, Hall and
  optical". The NAU7802 bar candidate breaks the ranking.
- **Overstated:** "the cable already uses 7.6–7.9 mm". That is true only of
  the marginal devices. The median among Squeeze successes is 6.4 mm.

The sensorless conclusion survives, but its numbers depend on the estimator. A
richer estimator halves the error, though it stays far above the tolerances. An
encoder-position term looks excellent only because it leaks the device's object
position.

## One line per claim

| # | Claim | Verdict |
|---|---|---|
| 1 | Current + encoder cannot observe force (16–19 gf, 0 % in closed loop) | **Supported, numbers estimator-specific.** Re-run is byte-identical. A richer feature set gives 8–14 gf. The closed-loop 0 % comes from a rig proxy, not a sensorless controller. |
| 2 | Speed and latency are not the constraint; gain, zero, creep and hysteresis are | **Supported, two details overstated.** "3 gf quantization" is really 0.31 gf. 400 Hz and 5 ms each cost 2 of 11 One gram cases. The 1 % gain limit is interpolated: only 0.5 % and 3 % were run. |
| 3 | Retention ranks exactly by σ_eq | **Overstated.** True on the 7 curated candidates (Spearman −1, reproduced). `bridge_nau7802` (σ_eq 0.0031 N, 79.6 %) breaks it. |
| 4 | Bar and two-Hall close to each other; One gram below floor | **Supported, and it holds on transfer devices.** All development and tune figures reproduced. The ±0.1 gf hysteresis requirement is not robust. |
| 5 | Squeeze is travel-limited; sensing spring ≥15 N/mm | **Supported, one figure overstated.** All 19 bar failures are travel over 8 mm, and F/k is confirmed. "7.6–7.9 mm used" holds only for marginal devices. No saved output backs "damping or tip mass change nothing". |
| 6 | Hall resolution limited by field range; 0.31 gf for the 1×1 mm design | **Arithmetic reproduced; datasheet basis weak; wording overstated.** The MLX noise is cited at a gain that cannot read the design field. With the 3×2 mm magnet, stiffness *does* change resolution (4.1 → 21.9 gf). |
| 7 | Multi-point station curve needed; shear and stray fields | **Calibration supported (46 / 0.50 / 0.05 gf reproduced). Shear understated** for Hall A: 14.8 gf at 0.1 mm, not 3.4. The stray-field figure is conservative (0.8 gf for Hall A). |
| 8 | Complementary fusion does not help | **Supported.** The "noise removed" column is actually the noise *kept* after the low-pass, but the conclusion is unaffected. |
| 9 | Obstruction needs a contact-side sensor | **Calculation reproduced; plausible, not simulated.** Confidence is correctly labelled low. |
| 10 | Installed cost $27.12 bar, $18.43 Hall | **Supported as allowances.** Prices verified against `prices.csv` files. The cited D21B magnet is not the 1×1 mm magnet in Hall A (the code uses a $0.20 allowance). MLX is priced at quantity 1 while the TMAG uses the 30+ tier. |

## Details

### What I ran

- `python3 -B -m unittest revc.force.affordable.team.sensing.test_sensing`:
  15 tests, all pass, in 0.9 s.
- `analyze` on every saved candidate CSV. All headline retentions and intervals
  reproduced: development 92.3 / 90.6 / 90.0 %; tune 89.7 / 84.8 / 82.6 %; and
  the 24-device table, including 34.7 % for HX711, 2.8 % for skins and 0 % for
  FSR and sensorless.
- **Determinism.** `verify-sensing/transfer_check.py development 8` re-ran the
  reference, `bridge_cal`, `hall_x2_stiff` and `hall_x2_stiff_lowhyst`, both
  signs. All 336 rows match the saved CSVs.
- **Transfer.** `transfer_check.py transfer 48` produced the table in the
  verdict (`verify_transfer_0_48.csv`).
- **Noise sensitivity.** `noise_sens.py transfer 48` ran Hall A with 1.5× and
  2× sensor noise: 86.9 % and 84.1 %. At 2× noise, Squeeze falls to 71 %.
- **Richer sensorless estimator.** `richer_sensorless.py` and
  `richer_sensorless2.py` (see claim 1).
- `hall_check.py` recomputed the Hall design numbers independently (claims
  6–7).
- **One departure.** My re-run of `sensorless gm28` wrote to the
  investigator's own `sensing/sensorless_gm28_0.csv`. I saved the original
  first, and the new file is byte-identical (`cmp`), so nothing changed. I ran
  nothing else that writes there.
- I did not run `make check`. The investigator did not run it either.

### Information leaks

- **Sweeps and candidates.** These change only the rig's instrument fields. The
  controller sees only the degraded reading, and its tare and scale stay
  nominal. No leak.
- **Sensorless audit.** The per-device fit uses true force as a label,
  in-sample on the scored windows. That is disclosed and optimistic, which is
  acceptable for a negative claim. The population fit is train → development.
- **Selection bias.** The ±0.1 gf spec for Hall A was chosen from development
  devices (`decompose.py`) and then reported on the same devices. The
  investigator separately reported tune. Transfer (above) shows the bias is
  small.
- **Assumed calibration.** Calibration is assumed, not simulated. Every Hall
  candidate has `bias = 0` (a perfect free-air tare) and `beta = 0.995` (an
  assumed temperature compensation). TMAG5273 offset is ±300 µT typical
  (SLYS045C electrical table), so the tare is essential. It is assumed perfect.

### Claim 1: sensorless

I added lagged current (1–16 ms), acceleration, sign(v), |v|·iq and second
cogging harmonics to the investigator's features. Medians for gm28, no dither,
8 development devices, graded windows:

| Fit | Touch | Hold | Track |
|---|---|---|---|
| Investigator, per device, in-sample | 19.1 | 16.0 | 17.6 gf |
| Richer, per device, in-sample | 7.9 | 7.6 | 9.7 gf |
| Richer, train → development population | 14.1 | 13.4 | 18.2 gf |
| Richer + encoder position, per device, leave one family out | 0.6 | 1.1 | 2.8 gf |
| Richer + encoder position, train → development population | 13.5 | 10.2 | 16.1 gf |

The position row looks like success, but it is a leak. `jobs.sample` gives each
device one `gap` and one material for every family. A per-device fit on the
other families therefore learns that object's position and stiffness, which a
deployed controller does not know. The legitimate population fit stays at
10–18 gf. The conclusion stands for every legitimate estimator tried.

Two corrections:

- The "16–19 gf" figures belong to one estimator. "Smarter estimators" are
  already in not_covered, but the report should say a richer static model
  halves the error.
- The "population 18–20 gf" figure misquotes the CSV. Touch is 25.1 gf.

The closed-loop "0 %" is the `sensorless_gm28` rig proxy, which is a distorted
bridge reading. It is not a sensorless controller. The report calls it a proxy,
but the headline sentence reads as if it were a closed-loop sensorless result.

Two further notes:

- **Hand-calculation tolerance.** The test passes anything from 0.5 to 3 times
  the band RMS, a sixfold window. The 2.3× gap is attributed to inertia, cable
  and cogging, but nothing decomposes it. Treat that attribution as plausible,
  not shown.
- **Encoder position is not ruled out.** A route that uses encoder position
  after an in-task touch-off to locate the contact (series-elastic deflection
  of the 600 N/m cable) was not tested. The leak result above shows the
  information is in the encoder once contact position is known. Whether a
  deployed controller can learn it without a force sensor is open.

### Claim 2: one-at-a-time sweeps

Every count quoted was confirmed from `sweep_*.csv`, with the following
exceptions:

- **Quantization.** `force_code` grid: 0.001, 0.003 and 0.01 N. "3 gf" is wrong.
  The largest harmless step is 0.31 gf. At 1.02 gf, One gram goes 11 → 10 and
  Squeeze 19 → 18.
- **Rate and latency.** `force_period=50` (400 Hz) and `latency=100` (5 ms)
  both take One gram from 11 to 9. On 11 reference cases this is weak evidence
  either way, but "cost nothing" is not what the data show.
- **Gain limit.** The beta grid is 0.97, 0.9, 0.8 and 1.1, plus 0.995 in
  `bridge_cal`. "At or under about 1 %" is a hand-calculation interpolation
  between 0.5 % (harmless) and 3 % (fatal). It is reasonable: Hold's ±0.02 N
  mean on 1 N allows 2 %. Label it as a calculation.
- **Small samples.** One gram has 10–11 reference successes in every 24-device
  sweep. By the protocol that family is unresolved there. The creep conclusion
  (0.3 % halves One gram) rests on these small numbers. The CreepThreshold hand
  calculation (0.26 %) supports it.

### Claim 3: σ_eq ranking

The seven listed candidates are reproduced, and their Spearman correlation is
−1. The test checks only those seven. `bridge_nau7802` is a bar candidate with
σ_eq = 0.000869 N × √(4000/322.6) = 0.0031 N. It should rank second; it scores
79.6 %, below the Hall candidates at σ_eq 0.0085–0.0103 N. The cause is its
3.1 ms period plus 3.1 ms latency. Say instead: "among candidates that differ
mainly in noise".

### Claim 4: candidates

All reproduced, and the result generalizes to transfer devices (table above).
Hysteresis:

| Hysteresis | Development | Tune | Transfer |
|---|---|---|---|
| ±0.2 gf | 90.0 % | 82.6 % | 87.8 % |
| ±0.1 gf | 90.6 % | 84.8 % | 87.6 % |

The ±0.5 gf sweep result (Squeeze 1/19) does support a limit of about 0.2 gf.
The tighter ±0.1 gf "for a Hall reading" is not robust. The next experiment
(kill A above 0.1 gf) should use 0.2 gf unless better evidence appears.

### Claim 5: travel

Confirmed: 53/72 Squeeze for the bar, and all 19 failures have travel of
8.08–9.62 mm. 15 N/mm gives 49/72, and F/k holds within 10 % on device 1. Among
successful bar runs, travel spans 4.06–7.91 mm (median 6.44 mm). A hand
calculation the report could add: 4 N / 600 N/m = 6.7 mm of cable stretch, plus
a 0.21–1.70 mm gap, gives 6.9–8.4 mm. That explains the failures directly.

On tune devices, the Hall loss is only partly travel. Hall without the spring
already loses 6 Squeeze cases to noise and rate (38 → 32, with the same 10
travel failures).

### Claims 6–7: Hall calculations

- Reproduced: 5.84, 0.94, 0.46 and 0.22 gf; 0.309 gf for Hall A at 1 N;
  calibration errors 46.4, 0.50 and 0.05 gf; Ampère 20 µT; Br tempco 1.2 % per
  10 °C.
- **Datasheet values checked.** TMAG5273 Z noise is 68 µT rms at 1× and 11 µT
  at 32× (CONV_AVG=101b, 825 µs), with offset drift 3 µT/°C typical, all from
  the SLYS045C electrical tables. The SHA-256 of `tmag5273.pdf` matches the
  value in SENSING.md. MLX90393 Fig. 3, p. 16: 77 mG = 7.7 µT at about 1.3 ms.
  The caption reads "for GAIN_SEL = 0x7".
- **Gain-range gap.** Datasheet footnote 8 (p. 14) says the highest gain
  covers at least ±4.8 mT. Table 17 (p. 32) gives 0.242 µT/LSB for Z at gain 7.
  With the 17.4-bit ADC span, that is about ±21 mT at most. Hall A operates at
  22–38 mT, so it needs GAIN_SEL ≤ about 4, where no noise figure is published
  in what was read. The 0.31 gf figure is therefore an extrapolation. Treat it
  as unverified. Sensitivity: 2× noise costs about 3.5 points on transfer.
- **"Limited by field range, not stiffness."** True only if the magnet is
  re-chosen for each stiffness. With the fixed 3×2 mm magnet, k/S goes 590 →
  842 → 1408 → 3152 N/T as deflection falls from 1 to 0.1 mm. "530–590 N/T"
  applies to the 1 mm, 7.5 N design. Hall A has 394 N/T at 1 N.
- **Shear.** The 3.4 gf figure uses a 4 mm gap and 590 N/T, which is
  `hall_mlx_soft`. For Hall A (1.40 mm gap, 24 mT, 394 N/T) the same dipole
  rule gives 14.8 gf at 0.1 mm and 1.3 gf at 0.03 mm. The dipole model is crude
  at 1.4 mm from a 1 mm magnet, but the direction is clear. Shear compensation
  from Bx and By, or a combined-load station, is more important than stated.
- **Stray field.** For Hall A, 20 µT gives 0.80 gf, so 1.2 gf is conservative.
- **Temperature.** The Br tempco moves Hall A's zero by 1.17 gf/°C
  (`design()` output). The per-approach tare removes this, but it explains why
  the tare is mandatory. The report lists only the 1.2 % span change.

### Claim 8: fusion

`fusion.csv` reproduced: 15.5, 14.4 and 12.6 gf. The `hall_lp_noise_gf`
column (0.03–0.10 gf) is the Hall noise left after the low-pass, not the noise
it removes (about 0.2 gf). The verdict is unchanged: the current error is about
60 times larger. Even the richer current model (8–14 gf) would not change it.

### Claim 9: obstruction

Arithmetic reproduced: 12 N/s, 26–51 ms, 1.1 ms and 3.4 ms. It assumes the
force rise is set by the 600 N/m cable alone. A compliant face in series would
slow every route, and the contact-side sensors keep their margin. Not
simulated; labelled low confidence. Fair.

### Claim 10: cost

Verified prices:

- TMAG5273: LCSC 1:3.386, 30:2.6378 (econ `prices.csv`).
- MLX90393: LCSC 1:2.3898 (10+: 2.0163).
- ADS131M04: DigiKey 7.14 (`revc/force/affordable/prices.csv`).
- OPA2388: 3.84. Phidgets 3132: $6.
- ECON.md: +$43.66 and +$18.36.
- `installed_cost.csv`: 27.12 and 18.43.

Inconsistencies:

- **Tiers.** The batch-of-eight design uses 16 MLX parts, which would be in
  the 10+ tier ($2.02). The quantity-1 price overstates Hall A by about $0.75.
- **Magnet.** The report cites the D21B (3.2 × 1.6 mm) price, but Hall A needs
  a 1×1 mm magnet. That is a $0.20 allowance, correctly labelled in code.
- **Stale notes.** The SOURCE strings in `hall_tmag_fast` ($1.33) and
  `hall_mlx_soft` ($2.13) still quote the snippet prices that the module
  docstring calls wrong. The numbers used are correct.

### Code and test nits (fixes described, not made)

- In `test_sensing.py`, the `if __name__ == "__main__": unittest.main()` line
  sits before eight test classes. Run as a script, the file would skip them.
  Move it to the end.
- **NoiseThreshold.** This checks Touch only and the hand calculation is
  coarse, but it passes with margin.
- **EquivalentNoise.** Add `bridge_nau7802` and expect it to fail, or narrow
  the claim.
- **Sensorless.** Tighten the 0.5–3× tolerance, or decompose the 2.3× gap.
- **Quantization.** Correct "3 gf" to 0.31 gf in SENSING.md and the headline.
- **Fusion.** Rename `hall_lp_noise_gf` to `hall_noise_kept_gf`.
- **Shear.** Recompute shear for Hall A's geometry, and add a test.
- **Hall noise.** State the MLX90393 gain-setting limitation next to every
  0.22 / 0.31 gf figure.

## What this review does not cover

- No physical check of spring hysteresis or creep, or of the Hall or bar
  noise.
- No independent electromagnetic model; the shear figure uses the same dipole
  rule as the report.
- Families 6–9 are not covered.
- `crossmotor.py` and the "60 Hz filter corner" failed hypothesis were not
  re-run.
- Combined sensor errors were not tested; nor were they by the investigator.
- `make check` was not run.
