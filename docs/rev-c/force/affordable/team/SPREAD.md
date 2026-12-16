# Per-unit spread on the frozen primary P_priced

**Status 18:40 EST: draft. The 96-device transfer run is queued behind the
integrator's final run. Results will replace this line.**

All numbers are **simulation** on the frozen bench and the frozen final snapshot
(`sim`, build 98b282da5ecf14ed91053819), or **calculation**. Nobody has measured
these designs. The unit spreads are calib's **assumed** allowances, not measurements.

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

## Results

(pending the queued run: `revc/out/affordable/team/spread/summary_0_96.json`)

## What this does not cover

- Families 6–9 are not scored.
- Only the 'bench' plant condition is used. The rigid, hinge4mN and wear135
  conditions are not crossed with unit spread.
- The spreads are calib's assumptions. Real N20 and capstan unit variation has not
  been measured.
- The station is idealised: perfect contact point, balance readability 0.1 mN.
- The breakaway firmware cut is emulated by re-simulation. It assumes 1 ms
  detection latency and no encoder glitches.
- Traction (load friction) is never identified, so its spread goes uncorrected in
  every arm except the oracle. The oracle has no spread at all, so it is not "perfect
  identification of a varied unit". It is the frozen candidate.

## Files

- Code: `revc/force/affordable/team/spread/arms.py`. The test is
  `spread/test_spread.py` (6 tests, train devices only, about 1 s). Probes:
  `probe2.py` (threshold), `train_ramp.py` (ramp) and `handcheck.py`.
- Outputs: `revc/out/affordable/team/spread/`, which holds rows_0_96.csv,
  calib_0_96.csv, summary_0_96.json, run_0_96.log and the train logs.
- Rerun: `revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.spread.arms 0 96 4`
  Test: `revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.spread.test_spread`
