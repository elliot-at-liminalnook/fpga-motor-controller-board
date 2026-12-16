# Per-unit spread on the frozen primary P_priced

**Conclusion (18:55 EST).**

- **Without per-unit calibration the frozen primary fails.** Under calib's
  assumed per-unit spread, P_priced with only the declared free-air tare keeps
  **32.3 %** [28.6, 36.4] on 96 transfer devices.
- **One station gain point recovers most of it.** That is a single 1 s step and
  hold, 1.21 s of powered station time per unit on average. It brings the
  candidate to **91.8 %** [88.7, 94.8].
- **The fixed power-up breakaway test brings it to 94.0 %** [91.2, 96.5]. That
  is the frozen design's 96.7 % [94.6, 98.5] less 2.7 points (paired 95 % CI
  −5.2 to −0.3).
- **The identified constants are as good as true ones.** With the TRUE drive
  and sensor constants the varied units score 94.8 % [92.4, 97.1]. The
  difference from station + breakaway is −0.8 points (CI −3.2 to +1.6). The
  remaining ~2 points against the frozen design come from the spread itself: units
  with high friction, and fields no arm identifies (spring rate, take-up,
  current-sense gain and zero). They do not come from the identification
  procedure.
- **Scaling the dither to the identified band does not matter.** It scores
  94.0 %, against 94.3 % with the fixed 3 N (difference −0.3, CI −1.5 to +0.8).
- **One gram is the weak family.** It keeps 37 of 50 reference successes (74 %)
  with station + breakaway. That is under the 75 % floor in a family with enough
  reference successes (50 ≥ 24) to be scored. Even with true constants it keeps only 80 %.
  So the primary's One gram margin does not survive unit spread. The mean is
  above 90 %, with a lower bound of 91.2 %.
- **Exceptions: 0** in every arm.

Simulation only. The spreads are calib's assumptions, not measurements.

## Question

Every score of the frozen candidates so far gives the finger a perfectly known
motor and gear model. Its sensor has only a fixed +0.5 % gain error and ±0.195 gf
hysteresis. Real units vary. The economics price a calibration station and a
power-up breakaway friction test. Does that procedure recover the frozen score once
units vary?

## Method

- **Candidate.** P_priced exactly as `team/final/candidates.py` builds it under the
  'bench' condition. The builder `spread/arms.py: nominal()+finish()` reproduces
  `candidates.P_priced` bit for bit when no variation is applied (test
  `test_nominal_is_frozen_primary`).
- **Hidden unit variation.** calib's `truth.SPREAD`, drawn in `truth.draw`'s order
  from its salted generator. The spreads are applied **relative to P_priced's own
  values**, because `truth.draw` uses the gm28 nominal. Fields: kt ±8 %,
  winding R ±6 %, Coulomb `dry` and load friction `per_load` lognormal 0.4,
  viscous lognormal 0.3, extra take-up 0–40 µm, series spring ±12 %,
  current-sense gain ±2 % and zero ±6 mA, cell gain ±10 %, cell zero ±0.3 N,
  cell quadratic ±0.02 N (1 sigma). The commutation angle is skipped because the
  N20 is a brushed DC motor. `curve` is 0 on this spring, so it stays 0.
  The variation goes into the device plant **before** the declared free-air tare.
  The law keeps nameplate constants unless a procedure measures them.
- **Population.** 96 transfer devices (`jobs.POP['transfer']`, indices 0–95). Every
  arm runs on the same devices. The reference is `lab.reference` on `lab.engine`.
- **Arms.**
  - (a) `oracle`: the frozen candidate as-is, with no unit variation.
  - (b) `tare`: variation + the declared free-air tare only.
  - (c) `gain`: (b) + ONE station step-and-hold gain point (calib
    `station.stop_steps`, 1 s hold, and calib's 0.1 s idle zero). The fit goes
    through the idle zero and the one step.
  - (d) `gain_bk`: (c) + power-up free-air breakaway Coulomb ID with the
    review's fixes. Its result goes to law `coulomb`, and the dither is scaled to the
    identified band: dither = 3 N × band_id / band_nom. Here band = coulomb +
    traction × 4.5 N, and the nominal band is 3.055 N.
  - (e) `gain_bk3`: (d) with the dither fixed at 3 N.
- **Breakaway procedure (fixed).** Own encoder and own commanded current only.
  1. A forward ramp from 0 to 3 × nameplate Coulomb current over 1.2 s.
  2. Breakaway is 3000 motor-encoder counts, which is 90 µm at the tip. The
     firmware cuts the current 1 ms later. This is emulated by re-running the
     causal simulation with the cut.
  3. The test waits for standstill: the encoder unchanged for 50 ms.
  4. The same reverse ramp is cut the same way.
  5. The estimate is coulomb = nameplate N/A × (i_fwd − i_rev)/2.

  A missing leg, travel over 8 mm, or an estimate outside 0.25–4 × nameplate
  falls back to nameplate. The unit is flagged and counted. NaN is never written.
  Traction (`per_load`) cannot be seen in free air, so it stays nameplate.
- **Choices made on TRAIN devices, not on transfer:**
  - The 3000-count threshold (`threshold_train16.log`). The bench's inherited
    presliding length reaches 37 µm, and calib's 3-count threshold fires during
    presliding at 0.2–0.6 × friction.
  - The 1.2 s ramp. The controller-referred estimate is 1.22 × (range 1.07–1.43)
    with a 0.4 s ramp and 1.09 × (1.02–1.19) with 1.2 s (`ramp_train16.log`).
  - **Disclosure:** transfer devices 0–5 were run once through a threshold probe
    (3 to 30 000 counts) before the choice was moved to train. No retention was
    looked at then.

## Hand calculation: gain residual after a one-point station fit

The own bridge reads raw = β·F + bias + nl·(F/R)², with R = 7.649 N, plus
hysteresis h = 0.00195 N. A line through the idle zero and one step at F_s has
slope β + nl·F_s/R² (± h/F_s). At F = 1 N the controller's relative force error is

  e = (β + nl/R²)/(β + nl·F_s/R²) − 1 ≈ nl·(1 − F_s)/(β·R²) ± h/(β·F_s).

With nl = 0.02 N (1 sigma), F_s ≈ 4–6 N and β ≈ 1: e ≈ 0.10–0.17 % from the quadratic
term, plus 0.03–0.05 % from hysteresis. The Hold tolerance is 0.02 N at 1 N, which is
2 %. The station residual uses about 1/10 of it at 1 sigma. Without the station
(tare only) the error is β − 1, with a 10 % standard deviation. Only about 16 % of
units fall inside ±2 %. That is the predicted mechanism for tare-only losses.

Simulation against hand on train 0–7 (`handcheck_train8.log`): the absolute
difference is 0.024–0.056 %. The bound h/(β·F_s) + 0.05 % is 0.077–0.106 %, and
every device is inside it. The test `test_gain_residual_matches_hand` fails outside
that bound, and also if |e| ≥ 0.5 %.

**Remaining gap.** The 0.02–0.06 % that the formula does not explain is hysteresis
(its sign is unknown at the step) and averaging noise. The step force F_s is 3.9–6.8 N,
not the nominal 3 N. The station level adds 1.5 × nameplate Coulomb, and the stop
absorbs whatever friction does not use. The hand formula takes the measured F_s.

## Results (96 transfer devices, 'bench', simulation)

Retention is the protocol mean over families 1, 2, 3, 4, 5 and 10 of the fraction of
reference successes the arm keeps. The 95 % CI is a bootstrap over whole devices
(2000 resamples; `common.bootstrap`). Reference unconditioned successes: Touch 96,
Fragile 96, One gram 50, Hold 96, Squeeze 81, Track 96. Reference exceptions: 0.

### Full truth.SPREAD (headline; `summary_0_96.json`)

| Arm | Mean [95 % CI] | Touch | Fragile | One gram | Hold | Squeeze | Track | Exceptions |
|---|---|---|---|---|---|---|---|---|
| (a) oracle: frozen P_priced, no spread | **0.967** [0.946, 0.985] | 1.00 (96) | 1.00 (96) | 0.86 (66) | 1.00 (96) | 0.96 (85) | 0.98 (94) | 0 |
| (b) spread + tare only | **0.323** [0.286, 0.364] | 0.99 (95) | 0.66 (63) | 0.02 (3) | 0.09 (9) | 0.09 (7) | 0.09 (9) | 0 |
| (c) + station gain point | **0.918** [0.887, 0.948] | 1.00 (96) | 0.93 (89) | 0.74 (52) | 1.00 (96) | 0.91 (79) | 0.93 (89) | 0 |
| (d) + breakaway, dither scaled | **0.940** [0.912, 0.965] | 1.00 (96) | 0.97 (93) | 0.74 (57) | 1.00 (96) | 0.95 (82) | 0.98 (94) | 0 |
| (e) + breakaway, dither 3 N | **0.943** [0.917, 0.969] | 1.00 (96) | 0.97 (93) | 0.76 (58) | 1.00 (96) | 0.95 (82) | 0.98 (94) | 0 |
| extra: spread + TRUE constants | **0.948** [0.924, 0.971] | 1.00 (96) | 0.97 (93) | 0.80 (61) | 1.00 (96) | 0.94 (81) | 0.98 (94) | 0 |

Each cell gives the retained fraction, then the arm's **unconditioned** success count
in brackets. That count includes successes where the reference failed. "TRUE
constants" (`unit_oracle`) sets these to the unit's true values: kt, N/A, Coulomb,
traction, drag, phase R and sensor gain. The dither goes to 3 N × true band / nominal
band. That arm cannot be deployed. It only shows how much a perfect identification
of those fields would buy.

Paired differences on the same devices (`analyse_0_96.log`; bootstrap over devices):

| Comparison | Δ points [paired 95 % CI] |
|---|---|
| tare only − oracle | −64.4 [−68.6, −59.7] |
| station gain − oracle | −4.9 [−7.8, −2.2] |
| gain + breakaway − station gain | **+2.2** [+0.5, +3.9] |
| gain + breakaway − oracle | −2.7 [−5.2, −0.3] |
| gain + breakaway − TRUE constants | −0.8 [−3.2, +1.6] |
| TRUE constants − oracle | −1.9 [−3.8, −0.5] |
| dither scaled − dither 3 N | −0.3 [−1.5, +0.8] |

### calib's subset only: sensor gain, zero and quadratic, plus Coulomb and load friction (`summary_0_96_subset.json`)

These are the fields calib's `candidate.py` varied on the earlier candidate.

| Arm | Mean [95 % CI] | One gram | Squeeze | Track |
|---|---|---|---|---|
| oracle | 0.967 [0.946, 0.985] | 0.86 | 0.96 | 0.98 |
| tare only | 0.330 [0.292, 0.371] | 0.04 | 0.09 | 0.10 |
| + station gain | 0.932 [0.903, 0.960] | 0.80 | 0.93 | 0.93 |
| + breakaway, dither scaled | 0.951 [0.927, 0.974] | 0.82 | 0.95 | 0.97 |
| + breakaway, dither 3 N | 0.951 [0.928, 0.974] | 0.82 | 0.95 | 0.97 |
| TRUE constants | 0.956 [0.933, 0.977] | 0.84 | 0.94 | 0.98 |

calib found 29 %, 84 % and 91 % = oracle on the earlier candidate (econ's assembled
build, 8 development devices). Here the figures are 33 %, 93 % and 95 % against 96.7 %.
The steps follow the same pattern. Station gain is the large step and breakaway is the
small one. The other fields (kt, R, viscous friction, take-up, spring rate,
current-sense gain and zero) cost about 1.1 points more (0.951 → 0.940).

### Calibration procedure figures (full spread, `calib_0_96.csv`)

- **Station seconds per unit:** mean 1.21 s, max 2.3 s. That is powered test time
  only: 0.1 s idle zero, 0.1 s approach and a 1 s hold. One unit of 96 needed a
  second step, because the friction stalled it short of the stop. Handling and
  fixturing are not included.
- **Station gain residual at 1 N:** standard deviation 0.16 %, maximum |e| 0.62 %.
  The hand calculation below predicts 0.10–0.17 % at 1 sigma, with a 3-sigma tail
  of about 0.5 %. The Hold budget is 2 %.
- **Breakaway (power-up, not station time):** mean 1.21 s.
  - Maximum travel 0.17 mm, inside the 8 mm stroke.
  - Estimate / controller-referred truth: median 1.10, 5–95 % range 1.02–1.20.
    Controller-referred truth is dry × nameplate kt / true kt, which is the
    constant the law actually needs.
  - Against plain true Coulomb friction: median 1.08, 5–95 % range 0.94–1.27.
- **Fallbacks: 1 of 96.** Device 23 has a true Coulomb friction of 5.84 N, 3.7 ×
  nameplate. The ramp peak is 3 × nameplate, so the unit never broke away. It fell
  back to nameplate, and no NaN was written. It lost Fragile, One gram and Track. The
  TRUE-constants arm loses only Fragile on that unit.
  - A real line should treat this as a **failed calibration**, rejecting or reworking
    the unit, rather than ship it on nameplate. The fallback only prevents the
    silent NaN.
- **Scaled dither range:** 2.3–5.6 N, against the frozen 3 N. It made no measurable
  difference here. Under 'bench' the dither margin is not the binding constraint.
  Adversary's wear runs, where it was binding, were not crossed with spread.

### Where the losses are

- **Fragile:** the three units lost with station + breakaway (5, 23, 69) are also
  lost with TRUE constants. These units have high friction: Coulomb 2.0–5.8 N against
  1.56 N nameplate. So the loss comes from the spread itself, not from the identification.
- **One gram:**
  - The frozen oracle already loses 7 of 50.
  - Station + breakaway loses 13. TRUE constants lose 10.
  - The extra losses fall on units with low kt or high traction, or a small Coulomb
    overestimate (1.10–1.18 ×, for example units 26, 28, 82 and 92). One gram is the
    family most sensitive to a few percent of friction-constant error. That matches
    every earlier One-gram finding.

## Hand calculation check: tare-only Hold

Without the station the controller's gain error is β − 1. Here β = 1.005 × (1 + 0.10 z).
The calculation predicts P(|β − 1| < 2 %) = Φ(0.149) − Φ(−0.249) = 0.157, so about
15 of 96 units keep Hold. Simulation: 9 of 96. That is 1.7 binomial sigma low. The
gap is consistent with the hysteresis, the quadratic term and the tare noise. Those
eat part of the 2 % budget, so the effective tolerance is slightly narrower than ±2 %.
This link has no test. It is a plausibility check only.

## What this does not cover

- Families 6–9 are not scored.
- Only the 'bench' plant condition is used. The rigid, hinge4mN and wear135
  conditions are not crossed with unit spread.
- The spreads are calib's assumptions. Real N20 and capstan unit variation has not
  been measured.
- The station is idealised: perfect contact point, balance readability 0.1 mN.
- The breakaway firmware cut is emulated by re-simulation. It assumes 1 ms
  detection latency and no encoder glitches.
- The 'TRUE constants' arm keeps the frozen control gains. A per-unit retune
  could do better, so it is not an upper bound on what calibration can buy.
- Traction (load friction) is never identified, so its spread goes uncorrected in
  every arm except the oracle. The oracle has no spread at all, so it is not "perfect
  identification of a varied unit". It is the frozen candidate.

## Files

- Code: `revc/force/affordable/team/spread/arms.py`. The test is
  `spread/test_spread.py` (6 tests, train devices only, about 1 s, all pass).
  Analysis: `analyse.py`. Probes: `probe2.py` (threshold), `train_ramp.py` (ramp)
  and `handcheck.py`.
- The first 5-arm run, before `unit_oracle` was added, is kept in
  `v1_5arms/`. The re-run reproduced its five arms exactly.
- Outputs: `revc/out/affordable/team/spread/`, which holds rows_0_96.csv,
  calib_0_96.csv, summary_0_96.json, run_0_96.log and the train logs.
- Rerun: `revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.spread.arms 0 96 4`
  Test: `revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.spread.test_spread`
