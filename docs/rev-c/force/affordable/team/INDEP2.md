# INDEP2: does the One-gram gain from the relaxation predictor survive an independent model?

**Investigator:** indep2 (round two), 2026-12-16, 18:46–20:40 EST. Every number here is a
**simulation** in an independently written model, or a **calculation**. Nothing was measured on
hardware. No bench (C++) code, team/final file or final population was used.

## Conclusion

**The gain survives, so it is not a bench artefact.** The relaxation predictor and the gated
creep term were re-coded from their written descriptions in a separate model. That model has a
different friction law (LuGre), contact solver, integrator and controller code. On held-out
random relaxing objects the predictor lifts One gram for both drive types. Without contact
slip it never turns a pass into a fail, it loses no elastic object, and Hold is unchanged.

**Held-out objects, One-gram passes (simulation).** Paired arms share noise; p is the
two-sided exact sign test.

| Drive (independent model) | Population | Bare | Relaxation predictor | Gated creep |
|---|---|---:|---:|---:|
| N20 10:1 + 10:1 capstan-like, 3 N dither | 36 strongly relaxing | 16 | **24 (+8 −0, p = 0.008)** | 25 (+9 −0, p = 0.004) |
| N20-like | 36 mildly relaxing (bench-like lags) | 27 | **32 (+5 −0, p = 0.06)** | 32 (+6 −1) |
| GM2804-like gimbal, 0.3 N dither | 36 strongly relaxing | 17 | **24 (+7 −0, p = 0.016)** | 21 (+6 −2) |
| GM2804-like | 36 mildly relaxing | 29 | **35 (+6 −0, p = 0.03)** | 32 (+4 −1) |
| Both | 12 elastic controls | 12 | 12 | 12 |

- **Object mix.** Each relaxing population is 12 single-exponential, 12 two-time-constant
  (Prony) and 12 power-law creep objects.
- **Pooled result.** Over the 72 relaxing objects per drive the predictor scores +13 −0 for
  both drives.
- **Hold** passes 48/48 in every arm.
- **Gated creep** also helps. It lost 2 + 1 objects on GM2804 and 1 on N20, where the
  predictor lost none.

**The predictor has one real weakness, and a simple guard fixes it in this model.**

1. **A contact that slips during the 150 ms fit window breaks the predictor.** Here the
   support moves 0.1 mm away in 5 ms, inside the window. One gram then falls from 12/18 to
   **6/18 (+0 −6, p = 0.03)** on the N20-like drive and from 13/18 to 8/18 on the GM2804-like
   drive. One of six elastic objects fails too. The fit reads the re-approach as relaxation:
   A = 0.67 mm/s with τ at the 5 s top of its grid, against a hand value of
   δ/0.15 s = 0.67 mm/s. At 50 µm the result is +2 −3; at 20 µm it is +2 −0. The bench
   adversary's force pushes (BULLETIN 18:08) never moved the support, so they could not
   show this.
2. **A residual guard is an indep2 proposal, not an owner commitment.** The guard discards
   the fit when the unexplained fraction of Σv² exceeds 0.10. I chose that threshold on
   development data: clean relaxing fits had ≤ 0.037, slip fits 0.41–0.83. On held-out data
   the guard restores the bare result under slip to within one object: 100 µm gives 12/18
   (N20, bare 12) and 13/18 (GM2804, bare 13); 50 µm gives 12/18 (bare 13, −1) and 13/18
   (bare 13). It keeps every gain without slip: strongly relaxing
   24/36 (+8 −0) and 24/36 (+7 −0); mildly relaxing 32/36 and 35/36; stiffening 9/12 (N20). It costs one comparison per fit. Under slip it falls back to bare. It does
   not recover the gain.

**Other findings:**

- **The feed-forward switches on 5 ms before the first scored window** (0.79 s against a
  window of 0.795–0.84 s). The velocity step leaves a transient inside the window. Hand value:
  1.71 gf of extra ripple; simulated: 1.68 gf. Ending the fit 50 ms earlier swaps 2 gains for 2
  losses (N20, 24/36 either way) and costs GM2804 2. So the timing matters for individual
  objects, but not in aggregate.
- **The 2 mm/s cap leaves strongly relaxing soft objects unsolved.** On 8 of the 12 relaxing
  objects that still fail under the predictor (N20), the fitted A is 4.2–26 mm/s.
- **A wrong-sign fit** costs passes but stays bounded. N20: 16 → 12/36 (−4). GM2804:
  17 → 11/36 (−6, p = 0.03). Hold stays 48/48, because the cap bounds the extra lag at 3.9 gf.
- **An object that stiffens** is helped. The fit returns a negative A and backs off. N20
  goes from 6 to 9/12 (+3 −0); GM2804 from 7 to 9/12 (+2 −0). An object that relaxes fast and
  then stiffens slowly gains nothing (3/12 in both arms) and loses nothing.
- **Wear ×1.35 and hinge friction 4 mN** leave the predictor's gain in place:
  N20 +10 −0 and +8 −0, GM2804 wear +9 −0. **The bench's creep cliff under wear does not
  reproduce here:** creep scores +9 −2 at wear ×1.35, and the bare arm does not degrade
  either. This model is known to be insensitive to small friction changes behind a
  presliding bristle (simaudit: hinge threshold 5–20 mN here against 1–2 mN on the bench). So
  this neither confirms nor refutes the bench's wear and hinge cliffs.

## What was built

- **`model.py`** is a copy of simaudit's `indep.py`, made at 18:48. It reproduces that model
  bit for bit when every addition is off (test). It uses LuGre gear friction with a
  load-dependent capacity, a massless series tip and a power-law object, a semi-implicit Euler
  step at 25 µs, and a mode-4-like law re-implemented from HOLD.md. These additions were coded
  in this directory only:
  - **Object relaxation.** A sum of up to 8 exponential branches covers a single exponential, a
    two-time-constant Prony series and an NNLS Prony fit to power-law creep 1 − (1+t/t0)^−n.
    Negative weights give an object that stiffens.
  - **Contact slip.** The support moves by `slip_d` over `slip_T`, starting at `slip_t`.
  - **Load-cell-like sensor.** It has gain β = 1.005 (0.5 % station residual) and a
    Prandtl–Ishlinskii hysteresis: 8 play operators, half-widths 1 mN to 0.5 N, saturating at
    ±1.95 mN. That is the Phidgets 3132 width as modelled by adversary (390 mg total); I did not
    re-read the datasheet. Noise is 1.04 mN rms at 4 kHz, with a free-air tare (zero bias). This
    hysteresis form differs from the bench's single 0.1 N play.
  - **Relaxation predictor, exactly as described in LEARN.md.** On a steady request ≥ 0.5 N it
    accumulates least-squares sums for v = A·exp(−s/τ), where v is the controller's own
    commanded velocity `move`. s runs over 0.05–0.20 s after the request settles. There are 12
    values of τ, log-spaced from 0.02 to 5 s, and A is solved in closed form. The term
    A·exp(−s/τ), capped at ±2 mm/s, is added to the velocity correction. It resets when the
    request moves > 0.02 N, drops below 0.5 N, or the finger opens. I read learn's
    `motion.inc` only to confirm the reset reference and timing; the code is new numpy.
  - **Gated creep, as in CONTROL.md and BULLETIN 17:44/17:57.** It integrates
    `ki·comp·error` (ki 1600) into a velocity term clamped at 1 mm/s. It integrates only while
    a 1.5 Hz low-pass of `move` exceeds 0.2 mm/s, with the same reset rule.
  - **Hooks.** `relax_sign` = −1 is the wrong-sign hook. `relax_guard` is the proposal above
    and is off by default.
  - **Paired noise.** All arms of one object share the noise draws (`noise_groups`).
- **`study.py`** holds the drives, objects, arms and jobs. `tabulate.py` gives the paired
  summaries and sign tests. `failures.py` gives the reason for each failure: R is the relative
  error > 0.25 gf, P is ripple > 2 gf and A is absolute error > 0.10 N. `chain.sh` runs chunks
  one at a time as light jobs.
- **Drives.**
  - *GM2804-like*: simaudit's GM28 constants and law, plus a 0.3 N dither.
  - *N20-capstan-like*: calculated from motors' `n20_10x10`. kt = 1.563 mN·m/A, 100:1 overall,
    η = 0.75, drum 7.82 mm, 19.99 N/A at the contact. Dry friction is 1.56 N plus 0.332 per N:
    a band of 3.06 N at 4.5 N. The MT6701 gives 16384 counts per motor turn. The dither is 3 N
    (0.15 A). LuGre presliding is 0.2 µm, near a rigid stick.
  - *Both*: the reference progressive cable and fingertip. Friction spread is ×U(0.85, 1.15)
    per device (assumed). The controller holds the pre-wear constants (station calibration).
- **Objects.** These are my own seeded draws and contain no bench materials.
  - *Geometry*: pad 0.07–2.4 mm at 1 N, exponent 0.35–1.0, gap 0.21–1.7 mm (simaudit's
    ranges).
  - *Strongly relaxing*:
    - single exponential: fraction 0.3–0.7, τ 5–500 ms;
    - Prony: 0.15–0.4 at 10–100 ms plus 0.15–0.35 at 0.3–3 s;
    - power law: n 0.1–0.4, t0 2–20 ms, relaxed fraction 0.3–0.7 at 30 s.
  - *Mildly relaxing*: the same laws with every fraction × 0.35.
  - *Stiffening*: −0.15 to −0.4 at 50–500 ms.
  - *Mixed*: +0.3–0.5 at 20–80 ms plus −0.2 to −0.4 at 0.3–1 s.
  - *Seeds*: development 20261216; held out 240508073 + 160, +1 and +2 (the transfer
    population seed offset ≥ 160, used only as my own random-number seed).
- **One-gram job.** This is simaudit's re-implementation of the protocol schedule: 1 gf touch,
  a 0.15 s ramp to 4.5 N, a 0.25 s hold, then ±1 gf for 0.2 s and back. Three matched trials
  are scored on 45 ms windows. There is no 8 mm travel rule (simaudit review). There is no
  reference device, so the counts are absolute passes, not "kept of reference successes".
- **No tuning.** No setting of the predictor or the creep term was changed, and the drives and
  law were not tuned. Development objects were used only to check that the code ran and to
  choose the guard threshold.

## Results in detail (simulation)

### Main, strongly relaxing, held out (12 objects per law)
Source: `revc/out/affordable/team/indep2/main_{n20,gm28}_part*.json`; summary in `summary.json`.

| Drive | Law | Bare | Relax | Gated creep |
|---|---|---:|---:|---:|
| N20-like | single exp | 3/12 | 5/12 (+2 −0) | 7/12 (+4 −0) |
| N20-like | Prony 2τ | 6/12 | 8/12 (+2 −0) | 8/12 (+2 −0) |
| N20-like | power law | 7/12 | 11/12 (+4 −0) | 10/12 (+3 −0) |
| N20-like | elastic | 12/12 | 12/12 | 12/12 |
| GM2804-like | single exp | 4/12 | 7/12 (+3 −0) | 7/12 (+3 −0) |
| GM2804-like | Prony 2τ | 4/12 | 6/12 (+2 −0) | 6/12 (+2 −0) |
| GM2804-like | power law | 9/12 | 11/12 (+2 −0) | 8/12 (+1 −2) |
| GM2804-like | elastic | 12/12 | 12/12 | 12/12 |

- **Development objects** (24 per drive) show the same pattern. On the relaxing objects
  (18 per drive), N20 goes from 7 to 14/18 with the predictor and 13/18 with creep; GM2804
  goes from 6 to 13/18 and 12/18.
- **Mildly relaxing objects** (`mild_*.json`): see the Conclusion table. The predictor helps
  all three laws on both drives with no losses.
- **Creep loses 2 power-law objects on GM2804** (k = 37 and 45). Bare and relax pass at
  0.13 gf relative error; creep gives 1.6 gf. The cause was not investigated.
- **Absolute rates are below the bench's** on the strong population, because its lags are
  several gf against the bench's sub-gram lags (LEARN.md T10) and the 2 mm/s cap binds. The
  mild population is closer to the bench (bare 75–81 %, predictor 89–97 %).

### Why the predictor still fails (N20, strongly relaxing, held out)
From `failures.py main_n20`:
- 8 of 12 have a fitted A of 4.2–26 mm/s, far above the cap. Most also show ripple > 2 gf from
  the onset transient.
- 3 fail on relative error alone (0.26–0.41 gf). On two of them (single exponential, slow
  τ' ≈ 0.67 s) creep passes. An integrator follows slow relaxation better than a 150 ms fit.
- 1 (k = 18, 0.10 mm pad) fails on ripple in every arm: stiff contact plus gear stick-slip.

### Failure modes
| Test (held out) | Drive | Bare | Relax | Other arm |
|---|---|---:|---:|---|
| Wrong-sign feed-forward, 36 relaxing | N20 | 16 | 24 | wrong sign **12 (−4)** |
| Wrong-sign, 36 relaxing | GM2804 | 17 | 24 | wrong sign **11 (−6, p = 0.03)** |
| Stiffening, 12 | N20 / GM2804 | 6 / 7 | 9 / 9 | creep 9 / 9 |
| Fast relax then slow stiffening, 12 | N20 / GM2804 | 3 / 3 | 3 / 3 | creep 2 / 2 |
| Slip −50 µm (towards), 18 objects | N20 / GM2804 | 14 / 13 | 14 / 15 | creep 13 / 13 |
| Slip +20 µm (away) | N20 / GM2804 | 13 / 13 | 15 / 17 | creep 13 / 13 |
| Slip +50 µm | N20 / GM2804 | 13 / 13 | 12 / 12 | creep 12 / 11; **guard 12 / 13** |
| Slip +100 µm | N20 / GM2804 | 12 / 13 | **6 / 8** | creep 11 / 12; **guard 12 / 13** |
| No slip (same 18 objects) | N20 / GM2804 | 13 / 13 | 16 / 17 | guard 16 / 17 |
| No slip, main 48 | N20 / GM2804 | 28 / 29 | 36 / 36 | guard 36 / 36 |
| No slip, mild 36 | N20 / GM2804 | 27 / 29 | 32 / 35 | guard 32 / 35 |
| Stiffening + mixed 24 | N20 | 9 | 12 | guard 12 |
| Wear ×1.35 (constants not re-identified), 36 relaxing | N20 / GM2804 | 17 / 16 | 27 / 25 | creep 24 (+9 −2) / 21 (+7 −2) |
| Output hinge 4 mN, 36 relaxing | N20 | 16 | 24 | creep 25 |
| Fit ending 50 ms earlier (relax_T 0.10), 36 relaxing | N20 / GM2804 | 16 / 17 | 24 / 24 | T 0.10: 24 / 22 |

- **Slip set-up.** The support moves at 0.70 s over 5 ms, in all three matched trials. The 18
  objects are 6 elastic, 6 single-exponential and 6 Prony.
- **Hold under the wrong sign** stays 48/48. By calculation, the cap limits the extra lag to
  2 mm/s ÷ (ω·comp) = 3.9 gf on the N20 law (ω 78 /s, comp 6.70e-4 m/N).
- **The wrong-sign case is mainly a coding check.** A sign error would show on the bench at
  once.

## Hand calculations and tests

`revc/force/affordable/team/indep2/test_indep2.py` has 13 tests, all passing. The file takes
about 65 s on one thread.

| Test | Hand calculation | Tolerance | Result |
|---|---|---|---|
| Identity | All additions off reproduce simaudit indep.py | 0, bit-identical | pass |
| N20 constants | NA = 15/η = 19.99 N/A; band = 3.06 N; 3 N = 0.150 A | 1 % | pass |
| Power-law Prony | 8 exponentials reproduce 1−(1+t/t0)^−n | 0.03 absolute, 10 ms–10 s | pass |
| Fitted τ | Exponential object at constant force creeps with τ' = τ/(1−g) | one grid step (×1.7), τ' = 0.15 / 0.41 / 1.1 s | pass |
| Elastic object | Feed-forward at the first window negligible | < 0.01 mm/s | pass (first version failed, below) |
| Lag formula (learn T10) | Bare lag e = v_fit/(ω·comp) | 0.15 gf or 30 % | pass: 1.60 / 1.27 / 2.97 gf sim vs 1.36 / 1.16 / 3.04 hand |
| Feed-forward removes lag | Relax lag < 40 % of bare | 40 % | pass: 0.24–0.37 vs 1.3–3.0 gf |
| Onset transient | ptp increase = dv/(ω·comp)·(e^−0.005ω − e^−0.050ω) | 50 % | pass: 1.68 sim vs 1.71 gf hand |
| Slip reads as relaxation | Flat fit A = δ/T = 0.667 mm/s, τ = 5 s | 35 % | pass: 0.672 mm/s, τ 5 s |
| Wrong sign mirrors right sign | (e_right + e_wrong)/2 = e_bare | 0.15 gf or 20 % | pass |
| Guard | Slip residual ≈ 1 − w/T = 0.83 (w ≈ 2/ω); clean creep ≈ 0 | slip > 0.3 and discarded; clean < 0.05 and kept | pass |
| Creep clamp | 0 < creep ≤ 1 mm/s | exact | pass |
| Hysteresis | Saturated offset = Σ w_k r_k = h | 1e-12 N | pass |

## Failed hypotheses and corrected tests (preserved)

- **"An elastic object gives |A| ≈ 0"** is false. The fit picks up the ramp's settling motion:
  A = 0.19 mm/s on GM2804, with τ on the 0.02 s grid point, so the feed-forward has decayed by
  e^−8.9 by the window. The test now bounds the feed-forward at the window.
- **"Learn's T10 lag formula fails in this model"** is false; my first test was wrong. The loop
  holds the cell *reading*, and the 1.005 gain offsets the true force by 2.3 gf.
- **"Residual lag must be < 0.25 gf"** is the wrong criterion. One gram scores relative
  changes, and a stable 0.24–0.37 gf lag passes.
- **"Moving the feed-forward onset away from the window recovers the ripple failures"** is
  only half true. It fixes 2 objects and breaks 2 on N20, because a shorter fit is worse. It
  costs 2 on GM2804.
- **"The bench's wear and hinge cliffs should appear here"** did not hold. They do not
  reproduce; the reason is a known model difference, so this is unresolved rather than
  refuted.
- **Process failures:**
  - My first development N20 run drew friction spread sequentially, so chunked jobs changed
    devices. It is kept as `dev_n20_oldspread.json`, with the same counts. Spread is now seeded
    per object.
  - A background waiter matched its own command line in `pgrep` and stalled. I killed it and
    re-ran the queue by hand, with no data lost.

## What this does not cover

- **There is no physical measurement.** The two models share parameters, the law's structure,
  the One-gram schedule and an ideal 4 kHz sensor timing. Their agreement says nothing about
  those (simaudit review, item 3).
- **Scoring rules are absent.** There is no 8 mm travel rule and no reference-conditioned
  scoring.
- **Families not simulated.** Only Hold was checked for side effects. Touch is below the 0.5 N
  threshold (calculation). Track resets the predictor within about 41 ms of each sine peak,
  before the 50 ms fit start (calculation). Neither was simulated, and neither was Fragile or
  Squeeze.
- **Slip is idealised.** It is an imposed support motion, repeated identically in all three
  trials. Real slip is tangential and random. The guard threshold was chosen on 16
  development objects and checked on two held-out sets of 18 and 48 objects (they share the 6
  elastic draws). It has not been tested on the
  bench.
- **Unmodelled physics.** There is no cable creep, no sensor creep and no temperature drift.
- **Families 6–9** were not modelled.

## Reproduce

From the repository root (light jobs, one at a time, each chunk 26–39 s):

```
PYTHONPATH=. revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.indep2.test_indep2
revc/force/affordable/team/indep2/chain.sh main_n20:0/2 main_n20:1/2 main_gm28:0/2 main_gm28:1/2 \
  mild_n20:0/2 mild_n20:1/2 mild_gm28:0/2 mild_gm28:1/2 wrongsign_n20:0/2 wrongsign_n20:1/2 \
  wrongsign_gm28:0/2 wrongsign_gm28:1/2 stiff_n20:0/1 stiff_gm28:0/1 \
  slip_n20:s0 slip_n20:s1 slip_n20:s2 slip_n20:s3 slip_gm28:s0 slip_gm28:s1 slip_gm28:s2 slip_gm28:s3 \
  wear_n20:0/2 wear_n20:1/2 wear_gm28:0/2 wear_gm28:1/2 hinge_n20:0/2 hinge_n20:1/2 \
  timing_n20:0/2 timing_n20:1/2 timing_gm28:0/2 timing_gm28:1/2 guarddev_n20:0/1 \
  guard_n20:s0 guard_n20:s1 guard_n20:s2 guard_gm28:s0 guard_gm28:s1 guard_gm28:s2 \
  guardmain_n20:0/2 guardmain_n20:1/2 guardmain_gm28:0/2 guardmain_gm28:1/2 \
  guardmild_n20:0/2 guardmild_n20:1/2 guardmild_gm28:0/2 guardmild_gm28:1/2 guardstiff_n20:0/2 guardstiff_n20:1/2
PYTHONPATH=. python3 -B -m revc.force.affordable.team.indep2.tabulate     # -> summary.json
PYTHONPATH=. python3 -B -m revc.force.affordable.team.indep2.failures main_n20
```
Outputs are in `revc/out/affordable/team/indep2/`, and the run log is `chain.log`.
