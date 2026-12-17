# INDEP2: does the One-gram gain from the relaxation predictor survive an independent model?

**Investigator:** indep2 (round two), 2026-12-16, 18:46–20:40 EST. Every number here is a
**simulation** in an independently written model, or a **calculation**. Nothing was measured
on hardware. No bench (C++) code, team/final file or final population was used.

## Conclusion

**The gain survives, so it is not a bench artefact.** The relaxation predictor and the gated
creep term were re-coded from their written descriptions in a separate model. That model has a
different friction law, contact solver, integrator and controller code. On held-out random
relaxing objects both additions lift One gram for both drive types. Neither loses an elastic
object, and Hold is unchanged (simulation):

| Drive (independent model) | Relaxing objects passing One gram: bare | Relaxation predictor | Gated creep |
|---|---:|---:|---:|
| N20 10:1 + 10:1 capstan-like, 3 N dither | 16/36 | **24/36 (+8 −0, sign p = 0.008)** | 25/36 (+9 −0, p = 0.004) |
| GM2804-like gimbal, 0.3 N dither | 17/36 | **24/36 (+7 −0, p = 0.016)** | 21/36 (+6 −2, p = 0.29) |

The 36 relaxing objects are 12 single-exponential, 12 two-time-constant (Prony) and 12
power-law creep. Under every arm the 12 elastic controls pass 12/12 and Hold passes 48/48.

**Three limits found here were not visible in the bench work.**

1. **A contact that slips during the fit window breaks the predictor.** Here the support
   moves 0.1 mm away in 5 ms, 0.11 s after the request settles. The N20-like drive then falls
   from 12/18 to **6/18 passes (+0 −6, p = 0.03)**, and elastic objects fail too. At 0.05 mm
   the result is +2 −3; at 0.02 mm it is +2 −0. The fit reads the re-approach as relaxation.
   It returns A ≈ 0.76 mm/s with τ at the 5 s top of its grid. The hand value is
   δ/0.15 s = 0.67 mm/s. The bench adversary's force pushes (BULLETIN 18:08) did not move the
   support, so they could not show this.
2. **The feed-forward switches on 5 ms before the first scored window.** The fit ends 0.20 s
   after the request settles, at 0.79 s. The first One-gram window is 0.795–0.84 s. The step in
   feed-forward velocity puts a transient inside that window. On fast relaxers it raises the
   window ripple, for example from 0.80 to 2.48 gf. The hand value of the increase is 1.71 gf
   against 1.68 gf simulated. This explains most of the predictor's remaining One-gram failures
   in this model ("P" failures in the table below). It is a timing coincidence with the
   protocol's One-gram job. A task with a different schedule would see it elsewhere or not at all.
3. **The 2 mm/s cap leaves strongly relaxing soft objects unsolved.** On 9 of the 12 relaxing
   objects that still fail under the predictor (N20), the fitted A at the start of the
   prediction is 2.8–26 mm/s. That is above the cap.

**Failure modes asked for:**

- A **wrong-sign fit** costs passes but stays bounded. N20: 16 → 12/36 (−4) on relaxing
  objects. Elastic objects 12/12 and Hold 48/48 are unaffected.
- An **object that stiffens** (force rises at constant deflection) is helped, not hurt. The fit
  returns a negative A and backs off. N20: 6 → 9/12; GM2804: 7 → 9/12.
- An object that **relaxes quickly and then stiffens slowly** gains nothing: 3/12 in both arms.
  Its error margins get worse (relative error 0.74 → 0.93 gf, for example), but no pass is lost.

## What was built

- `revc/force/affordable/team/indep2/model.py` is a copy of simaudit's `indep.py`, copied at
  18:48. It uses LuGre gear friction with a load-dependent capacity, a massless series tip and
  a power-law object, a semi-implicit Euler step at 25 µs, and a mode-4-like law that was
  re-implemented from HOLD.md. These additions were coded in this directory only:
  - **Object relaxation as a sum of up to 8 exponential branches.** This covers a single
    exponential, a two-time-constant Prony series and a Prony fit to power-law creep
    1 − (1+t/t0)^−n. Negative weights give an object that stiffens.
  - **Contact slip.** The support moves by `slip_d` over `slip_T`, starting at `slip_t`.
  - **Load-cell-like sensor.** It has gain β = 1.005 (the 0.5 % station residual) and a
    Prandtl–Ishlinskii hysteresis. That is 8 play operators with half-widths from 1 mN to
    0.5 N, saturating at ±1.95 mN (Phidgets 3132 table value as used by adversary: 390 mg total
    width; not re-read here). Noise is 1.04 mN rms at 4 kHz, with a free-air tare (zero bias).
    This hysteresis form differs from the bench's single play of 0.1 N.
  - **Relaxation predictor, as written in LEARN.md.** On a steady request ≥ 0.5 N it
    accumulates least-squares sums for v = A·exp(−s/τ). Here v is the controller's own commanded
    velocity `move`, and s runs over 0.05–0.20 s after the request settles. There are 12 values
    of τ, log-spaced from 0.02 to 5 s, and A is solved in closed form. After the fit it adds
    A·exp(−s/τ), capped at ±2 mm/s, to the velocity correction. It resets when the request
    moves > 0.02 N, drops below 0.5 N, or the finger opens. I also read learn's `motion.inc`
    to check the reset reference and timing. That makes the code-level semantics the same, but
    the code is new and in numpy.
  - **Gated creep, as written in CONTROL.md and BULLETIN 17:44/17:57.** It integrates
    `ki·comp·error` (ki 1600) into a velocity term clamped at 1 mm/s. It integrates only while
    a 1.5 Hz low-pass of `move` exceeds 0.2 mm/s, and it uses the same reset rule.
  - **Paired noise.** All arms of one object share the same noise draws (`noise_groups`).
- `study.py` holds the drives, objects, arms and jobs, and `tabulate.py` makes the paired
  summaries and sign tests. `failures.py` gives the reason for each failure: R is the relative
  error > 0.25 gf, P is ripple > 2 gf and A is absolute error > 0.10 N.
- **Drives.**
  - *GM2804-like*: simaudit's GM28 constants and law, plus a 0.3 N dither.
  - *N20-capstan-like*: calculated from motors' `n20_10x10` (`drives.py`). kt = 1.563 mN·m/A,
    100:1 overall, η = 0.75, drum 7.82 mm, 19.99 N/A at the contact. Dry friction is 1.56 N
    plus 0.332 per N, a band of 3.06 N at 4.5 N. MT6701 has 16384 counts per motor turn. The
    dither is 3 N (0.15 A). LuGre presliding is 0.2 µm, close to a rigid stick.
  - *Both*: the reference progressive cable and fingertip. Device spread is friction
    ×U(0.85, 1.15) per device (assumed). The controller is given the pre-wear friction (a
    station calibration).
- **Objects.** These are my own seeded draws and contain no bench materials.
  - *Geometry*, following simaudit's population: pad 0.07–2.4 mm at 1 N, exponent 0.35–1.0,
    gap 0.21–1.7 mm.
  - *Single exponential*: fraction 0.3–0.7, τ 5–500 ms.
  - *Prony*: g1 0.15–0.4 at τ1 10–100 ms plus g2 0.15–0.35 at τ2 0.3–3 s.
  - *Power law*: n 0.1–0.4, t0 2–20 ms, relaxed fraction 0.3–0.7 at 30 s.
  - *Stiffening*: −0.15 to −0.4 at 50–500 ms.
  - *Mixed*: +0.3–0.5 at 20–80 ms plus −0.2 to −0.4 at 0.3–1 s.
  - *Seeds*: design/development 20261216; held out 240508073 + 160 (the transfer population
    seed + 160, used here only as my own RNG seed).
- **One-gram job.** This is the simaudit re-implementation of the protocol schedule: 1 gf
  touch, a 0.15 s ramp to 4.5 N, a 0.25 s hold, then ±1 gf for 0.2 s and back. Three matched
  trials are scored on 45 ms windows. There is no 8 mm travel rule (see simaudit review). No
  reference device exists here, so the counts are absolute passes, not "kept of reference
  successes".

No setting of either addition was changed. The drives and the law were not tuned. The
development run was used only to check that the code ran and that Hold passed.

## Results

### Main (held out, 12 objects per law; simulation)
Source: `revc/out/affordable/team/indep2/main_{n20,gm28}_part*.json` and `summary.json`.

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

Hold (1 N, 1 s) passes 48/48 in all arms for both drives. On development objects (24 per
drive) the pattern is the same. N20: relaxing objects 7 → 14/18 under the predictor (+7 −0) and
13/18 under creep. GM2804: 6 → 13/18 and 12/18.

**The creep term loses 2 power-law objects on the GM2804-like drive** (k = 37 and 45). In
both, bare and relax pass with a relative error of 0.13 gf, while creep gives 1.6 gf. These are
soft, slowly creeping objects, so the gated creep's integrator appears to take part in the
step response here. This was not investigated further.

**Absolute pass rates are lower than the bench's.** My population is harsher than the bench
materials. It reaches relaxed fractions of 0.7 at τ up to 0.5 s. The bare lag is several gf
against the bench's sub-gram lags (LEARN.md T10), so the 2 mm/s cap binds. Compare the paired
gains, not the absolute rates.

### Why the predictor still fails where it fails (N20, held out, 12 relaxing objects)
From `failures.py main_n20`:
- 7 objects have a fitted A of 2.8–26 mm/s, above the 2 mm/s cap. Most of these also show
  ripple > 2 gf from the onset transient (finding 2).
- 3 objects fail on relative error alone, at 0.26–0.41 gf. On these, creep passed two
  (k = 15 and 20, single exponential, τ' ≈ 0.67 s). On slow single-exponential relaxation,
  the integrator does better than a 150 ms fit.
- 1 object (k = 18, 0.10 mm pad) fails on ripple in every arm: stiff contact plus gear
  stick-slip.

### Failure modes (simulation)
| Test | Drive | Bare | Relax | Gated creep |
|---|---|---:|---:|---:|
| Wrong-sign feed-forward (relax_sign = −1), relaxing | N20 | 16/36 | 24/36 (wrong sign: **12/36, −4**) | – |
| Wrong-sign, relaxing | GM2804 | 8/18 † | 11/18 (wrong sign: 5/18, −3) | – |
| Stiffening object | N20 | 6/12 | 9/12 (+3 −0) | 9/12 (+3 −0) |
| Stiffening object | GM2804 | 7/12 | 9/12 (+2 −0) | 9/12 (+2 −0) |
| Relax fast then stiffen slowly | N20 | 3/12 | 3/12 | 2/12 (−1) |
| Relax fast then stiffen slowly | GM2804 | 3/12 | 3/12 | 2/12 (−1) |
| Slip −50 µm (towards), 18 objects | N20 | 14/18 | 14/18 (+1 −1) | 13/18 |
| Slip +20 µm (away) | N20 | 13/18 | 15/18 (+2 −0) | 13/18 (+3 −3) |
| Slip +50 µm | N20 | 13/18 | 12/18 (+2 −3) | 12/18 (+4 −5) |
| Slip +100 µm | N20 | 12/18 | **6/18 (+0 −6, p = 0.03)** | 11/18 (+4 −5) |
| Slip −50 / +20 / +50 µm | GM2804 | 13 / 13 / 13 of 18 | 15 / 17 / 12 | 13 / 13 / 11 |

† The GM2804 wrong-sign run is only one of its two chunks so far (see Status).

Slip details: the support moves at 0.70 s over 5 ms, in all three matched trials. The 18
objects are 6 elastic, 6 single-exponential and 6 Prony, from the held-out seed. With +100 µm
the predictor also fails elastic objects (6 → 5 of 6). There the fit returns A = 0.76 mm/s
and τ = 5 s, and the onset transient then fails the relative-error criterion (0.14 → 0.51 gf).
The gated creep's outcomes are noisy under slip (+4 −5) but it does not collapse.

**The wrong-sign case is a coding check, not a credible fault.** A sign error would show up
at once on the bench. It is still bounded: the 2 mm/s cap limits the extra lag to
2 mm/s ÷ (ω·comp) = 3.9 gf on the N20-like law (ω 78 /s, comp 6.70e-4 m/N, calculation). So
Hold's ±5 gf band survives.

### Not yet in this report (Status)
Wear ×1.35 (N20, GM2804) and output-hinge friction 4 mN (N20) were still running at writing.
So was a timing diagnostic: ending the fit at 0.15 s instead of 0.20 s, which moves the
feed-forward onset 55 ms before the window. See the Update section when it appears.

## Hand calculations and tests

`revc/force/affordable/team/indep2/test_indep2.py`: 10 tests, all pass. Each is light, and
the whole file takes about 45 s.

| Test | Hand calculation | Tolerance | Result |
|---|---|---|---|
| Identity | With every addition off, the copy equals simaudit's indep.py | 0 (bit-identical) | pass |
| N20 constants | NA = 15/η = 19.99 N/A, band = 3.06 N, 3 N dither = 0.150 A | 1 % | pass |
| Power-law Prony | 8 exponentials reproduce 1−(1+t/t0)^−n | 0.03 absolute, 10 ms–10 s | pass |
| Fitted τ | Single-exponential object at constant force creeps with τ' = τ/(1−g) | factor 1.7 (one grid step) for τ' = 0.15, 0.41 and 1.1 s | pass |
| Elastic object | Feed-forward at the first window negligible | < 0.01 mm/s | pass (first version failed, see below) |
| Lag formula (learn T10) | Bare lag e = v_fit/(ω·comp) | 0.15 gf or 30 % | pass: e.g. 1.60 / 1.27 / 2.97 gf sim vs 1.36 / 1.16 / 3.04 hand (first version failed) |
| Feed-forward removes lag | Relax lag < 40 % of bare | 40 % | pass: 0.24–0.37 gf vs 1.3–3.0 gf |
| Onset transient | Window ptp increase = dv/(ω·comp)·(e^−0.005ω − e^−0.050ω) | 50 % | pass: 1.68 sim vs 1.71 gf hand |
| Creep clamp | 0 < creep ≤ 1 mm/s on a strongly relaxing object | exact clamp | pass |
| Hysteresis | Saturated offset = Σ w_k r_k = h | 1e-12 N | pass |

## Failed hypotheses and corrected tests (preserved)

- **"An elastic object gives |A| ≈ 0."** This is false. The 150 ms fit picks up the ramp's
  settling motion: A = 0.19 mm/s on GM2804 and −0.06 mm/s on N20. In every case τ was on the
  0.02 s grid point, so the feed-forward has decayed by e^−8.9 by the window. The test now
  bounds the feed-forward at the window instead of A.
- **"The lag test fails, so learn's T10 formula is wrong in this model."** This is false; my
  test was wrong. The controller holds the cell *reading* at 4.5 N, and the 1.005 gain offsets
  the true force by 2.3 gf. Taken on the reading, the formula holds.
- **"A residual lag under 0.25 gf is a pass criterion."** This is not right. One gram scores
  relative changes. A 0.24–0.37 gf residual lag passes when it is stable.
- **Process failure.** My first development N20 run drew the device spread sequentially, so
  splitting a job into chunks changed the friction values. That run is kept as
  `dev_n20_oldspread.json`. It gave the same counts as the re-run: 7 → 14/18 under relax.
  Spread is now seeded per object index.

## What this does not cover

- **There is no physical measurement.** The two models share parameters, the law's structure,
  the One-gram schedule and an ideal 4 kHz sensor timing. Their agreement says nothing about
  those shared assumptions (simaudit review, item 3).
- **The bench's 8 mm travel rule and reference-conditioned scoring are absent.**
- **Families.** Only Hold was checked for side effects. Touch is below the 0.5 N threshold
  (calculation), and Track resets the predictor every < 41 ms (calculation: a 0.1 N, 5 Hz
  sine leaves a 0.02 N band within 20 ms of a peak). Neither was simulated, and neither was
  Fragile or Squeeze.
- **Slip cases.** The slip is an imposed support motion, repeated identically in all three
  trials. Real slip is tangential and stochastic.
- **Unmodelled physics.** There is no cable creep, no sensor creep and no temperature drift.
- **Fit guards.** I did not test any guard: rejecting fits with τ at the grid edge, a large
  residual, or |A| above the cap, or ramping the feed-forward in. Each is a cheap candidate
  against finding 1 and finding 2, and none has evidence here.

## Reproduce

From the repository root (light jobs, one at a time):

```
PYTHONPATH=. revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.indep2.test_indep2
revc/force/affordable/team/indep2/chain.sh main_n20:0/2 main_n20:1/2 main_gm28:0/2 main_gm28:1/2 \
   wrongsign_n20:0/2 wrongsign_n20:1/2 stiff_n20:0/1 stiff_gm28:0/1 slip_n20:s0 slip_n20:s1 slip_n20:s2 slip_n20:s3
PYTHONPATH=. python3 -B -m revc.force.affordable.team.indep2.tabulate
PYTHONPATH=. python3 -B -m revc.force.affordable.team.indep2.failures main_n20
```
Each chunk takes 26–39 s on one thread. Outputs go to `revc/out/affordable/team/indep2/`.
