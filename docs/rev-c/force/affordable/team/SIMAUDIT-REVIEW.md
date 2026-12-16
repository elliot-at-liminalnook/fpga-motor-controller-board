# Independent review of the simaudit report (verifier, 2026-12-16)

**Status: final, 17:35 EST.** Every number below is simulation or calculation. None is a physical
measurement. Scratch scripts and outputs are in `revc/out/affordable/team/verify-simaudit/`. No
investigator file was edited.

## Verdict

**Mostly supported. Two claims are overstated and one explanation is refuted.**

- **Reproduced.** The bench numerics reproduce bit for bit. All 15 tests pass. No controller in
  either model reads hidden truth. The geared FIT0483-like motor fails one-gram (the ±1 gf adjustment
  at 4.5 N) without dither on every object, seed and model tried.
- **Refuted: damping as the cause of the 10× disagreement.** Removing LuGre bristle damping in the
  independent model at **2 and 5 µm** presliding leaves dither one-gram at **5/8**. The bench gives
  **1/8** at those values. Damping matters only at 20 µm, where simaudit tested it. The disagreement
  between the models on where dither stops working is still unexplained.
- **Overstated: gimbal and dither one-gram counts in the independent model.** The model never applies
  the protocol's **8 mm driven-travel rejection**. Simulated peak travel at 4.5 N exceeds 8 mm on 6
  of the 32 random objects and 3 of the 8 hand-picked objects. Under the protocol rule, GM2804-like
  one-gram is **24/32, not 29/32**, and FIT0483+dither is **19/32, not 24/32**.
- **Overstated: "80 SPS (HX711-class) supports touch and hold after retuning."** The result does
  hold on 32 objects it was not tuned on (31/32). It rests on a sensor model with about 14 ms of
  delay, though. The HX711 datasheet, already in the repository, gives 50 ms output settling at
  80 SPS. With one extra 12.5 ms sample of delay, a slower retune still reaches 29–30/32. With two
  extra samples, the best of 4 tunings reaches about 20/32.

## One line per claim

| # | Claim (short) | Verdict | Basis |
|---|---|---|---|
| 1 | Bench pass/fail converged; energy ≤2.4e-8 | **Reproduced** | Re-ran micro base and refine×4 (96 runs). Success and continuous metrics are identical to their CSV, with 0 flips. CSV: 0 flips in 528 variant outcomes, 0 exceptions, max residual 2.394e-8 |
| 2 | Geared one-gram metrics not converged (margins <1–2 gf are noise) | **Reproduced** (micro rows); rest from files | The re-run micro rows match exactly: relative error 0.745 gf and ripple 2.55 gf under refine×4. The hpcb (Pololu-like 150:1) and independent-model values agree with their files |
| 3 | Independent model reproduces bench verdicts (cheap motors) | **Overstated** | Touch, hold and track are 8/8. FIT0483 one-gram is 0/8 on seeds 0 and 7, and gm28 one-gram is 5/8 and 6/8: all reproduced. But: (a) there is no 8 mm travel rule, so 29/32 becomes 24/32; (b) the doc's "gimbal fails exactly the three relaxing materials" is wrong, because the third relaxing object passes at 0.249 gf against a 0.25 limit; (c) the two models are coded separately but share parameters, law structure and the ideal 4 kHz sensor, so their agreement says nothing about those shared assumptions |
| 4 | Dither rescue depends on presliding compliance AND damping | **Dependency reproduced; damping explanation refuted at 2–5 µm** | Bench re-run: dither 4/8 with rigid stick, 1/8 at 2 µm. Independent model with ζ = 0 against 0.3: 5 vs 5 at 2 µm, 5 vs 5 at 5 µm (median ripple 0.93 vs 0.80 and 1.73 vs 0.92 gf). "Presliding compliance matters" stands. "Damping explains the bench/indep disagreement" does not |
| 5 | Unknown motor friction barely matters (≤2/48) | **Reproduced** | The bench perturbation changes only `world`, and `Profile.modify` does not re-derive the law, so the test is genuine. Verifier test in the other direction (law wrong, plant true): coulomb ×0.5 / ×1.5 and traction ×0.5 on touch, hold and track gives 1 change in 72 |
| 6 | Sensor rate dominant; 80 SPS gives touch and hold after retune | **Overstated** (the rate-dominance part is supported) | The retune was picked from 5 tunings on the same 8 objects it reports. On 32 objects it was not tuned on it still gives 31/32 touch and hold, so the selection was not a fluke. But the HX711 model omits the digital-filter delay. With +1 sample, rates/3 drops to 16–25/32 for micro, and rates/6 recovers 29–30/32. With +2 samples, rates/3 gives 5–6/32 and the best retune about 20–22/32. The report calls the rate "not verified", yet sensing had already logged the datasheet |
| 7 | 0.5 gf zero offset is the next largest effect | **Plausible, not re-run** | Files are consistent. Hand check: a 0.5 gf bias sits exactly on the ±0.5 gf touch window, so about half the cases are expected to fail. The finding is nearly a tautology |
| 8 | Finger-side friction far more harmful than motor-side | **Plausible, not re-run; framing overstated** | Files are consistent. The "2.8 N motor-side static friction still tracks" passes only because the law *compensates* it with known constants. Without compensation, geared track is 0/8, the same as 0.3 N on the finger. "Compensable vs uncompensable friction" is the accurate framing |
| 9 | carrier is also the substep count; scorecard hides exceptions | **Reproduced** | `common.scorecard` catches every exception as success 0 and drops the error text from its rows (code read). SubstepFloor passes. Hand check: ω = sqrt(38190/6e-5) = 2.52e4 rad/s, so ωh = 1.26 at 50 µs and 0.63 at 25 µs |
| 10 | Common random numbers do not bias one-gram | **Plausible, not reproduced for the bench** | Holds only in the independent model, where passing gimbal margins are 0.02–0.11 gf, far from the 0.25 gf limit. The bench's gm28 passes sit at 0.17–0.23 gf, and the bench asserts identical noise (`jobs.adjustments`), so the cases that would be sensitive were never tested |
| 11 | Hand checks pass, 15/15 | **Reproduced** | OK in 45.7 s (`tests.log`). Delay arithmetic checked: sin(π·5·τ) ≤ 0.177 gives τ ≤ 11.3 ms, and 0.5/fs + 2/(π·fs) = 1.137/fs. The presliding test checks bounds only, which the report discloses |

## Details

### Leak audit (code read)

- **Bench controller.** `Servo` (`sim/control.hpp`) reads only `Readings`: delayed angle, raw force,
  phase currents, temperature, side and accel. It also reads `Intent{target, opening, scheduled
  current}`. There is no truth signal. As simaudit says, the leak is in the constants: law friction
  equals plant friction (`test_controller_friction_equals_plant`). The measured effect is small
  (claim 5).
- **Inherited presliding** (integrator request 1) is confirmed. Development devices 4, 5 and 6 carry
  `pre` of 0.65, 3.2 and 1.9 µm, with `hard_share` of 0.17, 0.25 and 0.03. `configuration()`
  overrides neither (`bcheck_inherit.json`). Bench micro base one-gram (1/8) passes only on one of
  these devices. With rigid stick it is 0/8.
- **Independent model controller** (`indep.py`). It reads the held sensor sample, the
  encoder-quantised position, a noisy current, the schedule and `opening`. `nominal_law(p)` copies
  motor and cable constants only, never object or gap. Every script builds the law from the
  *unperturbed* plant.
- **Tuning on evaluation objects.** This applies to the `slow_sensor` retune and to the hand-picked
  `OBJECTS`, which were chosen to resemble the bench materials. The held-out re-test (claim 6) shows
  the retune generalises.
- **Train/test split.** No learning is involved.

### Missing 8 mm travel rule (calculation and simulation)

The protocol rejects any case with more than 8 mm of driven travel. `indep.one_gram` never checks
it.

- **Hand calculation** (`travel.py`), using simaudit's own `test_static_travel` formula:
  travel = wall + pad·F^power + tip compression + cable stretch + gap/2, at F = 4.5 N. On the 8
  objects it gives 8.17, 7.49, 6.45, 6.63, 5.03, 5.26, 10.24 and 7.04 mm. The bench reference reports
  8.77, 8.03, 7.14, 6.74, 5.01, 4.90, 9.93 and 7.22 mm on the matching materials.
- **Simulation** (`travel_sim.py`), gm28 at 4.5 N with creep included: peak travel is 9.30, 8.35 and
  10.31 mm on objects 0, 1 and 6. On the population, objects 5, 11, 15, 21, 27 and 28 exceed 8 mm
  (up to 12.3 mm).
- **Re-scoring `population_gram.csv`**: micro 0 → 0, micro+dither 24 → 19, gm28 29 → 24. On the 8
  objects, gm28 drops by one (object 6), to 4–5/8. That is closer to the bench's 4/8, which also
  fails device 6 on travel.
- **Fix (described, not applied):** record the peak of `xm` in `Batch.run` and add `travel <= 8 mm`
  to `ok` in `one_gram`, as `jobs.grade` does. Then update architecture lines B and A+dither.

### Dither versus presliding: the damping explanation (simulation)

- `vcheck.py bristle2`: FIT0483-like motor, dither 115 mA at 239 Hz, the 8 objects.

  | Presliding | ζ = 0 | ζ = 0.3 |
  |---|---:|---:|
  | 2 µm | 5/8 | 5/8 |
  | 5 µm | 5/8 | 5/8 |

  The bench gives 1/8 at both values (re-run here: devices 0–7 at 0 µm `[0,0,0,1,1,1,0,1]`, at 2 µm
  `[0,0,0,0,0,0,0,1]`).
- At 20 µm, ζ = 0 does cut the independent model to 1/8, which is simaudit's result. So damping
  explains the 20 µm point only.
- The bench and the independent model share the dither form: `dither_rad` is only a phase in
  `control.hpp`. Other candidate causes remain untested:
  - the bench's multi-element Maxwell-slip against a single LuGre bristle;
  - the bench's stick detection;
  - the bench's 3-branch relaxation.
- The report's conclusion that dither needs small presliding (threshold unknown within about 10×) is
  still right. The words "and damped" should be limited to the 20 µm case.
- The report's "10–27 gf ripple at 20 µm" describes the bench *dither* runs (median 13.7, max
  27.1 gf). Without dither the bench median is 2.47 gf.

### 80 SPS sensor (simulation; HX711 datasheet read)

**Datasheet.** I read the Avia HX711 datasheet (SparkFun mirror) at
`revc/out/affordable/team/sensing/datasheets/hx711.pdf`, sha256 6050e88a…, which matches SENSING.md.
Table 2, "Key Electrical Characteristics", gives:

- output data rate 10 or 80 SPS;
- output settling time 400 ms at RATE=0 and 50 ms at RATE=DVDD.

Footnote 1 defines settling as the time after power-up, reset, channel change or gain change. It is
not a stated step group delay. Reading it as a filter about 4 conversions long, with a group delay of
about 2 samples, is my inference.

**What simaudit modelled.** Sample-and-hold plus a 20 Hz pole: about 14 ms in total.

**Results.** `vcheck.py slow / slow2`, 32 objects simaudit did not tune on, seeds 0 and 7, passes of
32:

| Sensor model and law | micro touch | micro hold | gm28 touch | gm28 hold |
|---|---:|---:|---:|---:|
| as simaudit, nominal law | 13–14 | 6 | 23–25 | 8 |
| as simaudit, rates/3 | 31 | 31 | 32 | 31 |
| +1 sample (12.5 ms), rates/3 | 18–25 | 16–17 | 20–28 | 32 |
| +1 sample, rates/6 | 29 | 29 | 29 | 30 |
| +2 samples (25 ms), rates/3 | 5–6 | 5 | 5–6 | 5 |
| +2 samples, best of rates/6, rates/12, rates/6 fc20 | 22 | 19 | 21 | 22 |

**Conclusion.** With a sensor modelled in simaudit's way, the claim survives a test on objects it
was not tuned on. For a real HX711, touch and hold at 80 SPS depend on the converter's filter delay,
which should be modelled from the datasheet before the claim is used. Tracking and one-gram at
80 SPS were not re-tested. With more delay they can only get worse.

### Minor errors in SIMAUDIT.md

- **Issue 12.** It says the reference has 5/8 one-gram successes, with all three failures on travel.
  simaudit's own convergence CSV shows **4/8**. Devices 0, 1 and 6 fail on travel (8.77, 8.03,
  9.93 mm). Device 3 fails on relative error (0.30 gf). Family-3 support is even thinner than
  stated.
- **"0/32" for FIT0483 one-gram depends on the noise seed.** Seed 7 gives 1/32. The other population
  numbers reproduce on seed 7: dither 24, gm28 29.
- **Prices are cited correctly.** FIT0483 at $11.90 and GM2804+AS5048A at $38.99 appear in
  `revc/force/affordable/prices.csv` (2026-12-16, with vendor URLs). Phidgets 3132 at $6.00 and
  ADS131M04 at $7.14 are there too.

## Suggested fixes for the investigator (not applied)

1. Add the 8 mm travel rule to `indep.one_gram`, re-run `population gram` and `sweep * gram`, and
   restate architecture lines B and A+dither.
2. Restate claim 4. Compliance is confirmed. Damping explains the 20 µm point only. Run the bristle
   test at 0.5–5 µm and look for the real cause of the bench/indep threshold gap.
3. Model the HX711 from its datasheet (settling 50 ms at 80 SPS: add about 1–2 samples of filter
   delay). Report the 32-object held-out result, not the 8 objects used for tuning.
4. Limit the CRN claim to the independent model and say the bench's borderline gm28 passes are
   untested.
5. Correct issue 12 (reference one-gram 4/8) and the "exactly three relaxing materials" sentence.

## Reproduction (verifier)

```sh
cd /home/elliot/Projects/fpga-motor-controller-board
V=revc/out/affordable/team/verify-simaudit; R=revc/force/affordable/team/run
RTIMEOUT=118 $R python3 -B -m unittest revc.force.affordable.team.simaudit.test_indep revc.force.affordable.team.simaudit.test_bench
RTIMEOUT=118 $R python3 -B $V/conv.py micro
$R python3 -B $V/bcheck.py pre; $R python3 -B $V/bcheck.py inherit; $R python3 -B $V/bcheck.py lawfric
$R python3 -B $V/travel.py; RTIMEOUT=118 $R python3 -B $V/travel_sim.py
RTIMEOUT=118 $R python3 -B $V/vcheck.py base 0,7 touch,hold,track,gram
RTIMEOUT=118 $R python3 -B $V/vcheck.py pop 7
for s in 0 7; do for f in touch hold; do $R python3 -B $V/vcheck.py slow $s $f; done; done
for f in touch hold; do $R python3 -B $V/vcheck.py slow2 0 $f; done
RTIMEOUT=118 $R python3 -B $V/vcheck.py bristle2
```

Each run took 3–85 s as a light job. The heavy queue was not used: a queued attempt was withdrawn
before it started.
