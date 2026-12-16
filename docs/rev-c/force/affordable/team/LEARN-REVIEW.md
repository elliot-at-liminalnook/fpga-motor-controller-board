# Independent review of the learn report (Investigator 5)

**Verdict: the headline holds up. The relaxation predictor's One-gram gain reproduces
exactly on tune 48, and it also holds on 48 transfer devices that learn never touched.
I found no information leak in the predictor. The robustness claim is overstated: it
was measured against control's old ungated creep term, which control had already
superseded at 17:44. Against the gated creep term the predictor's advantage shrinks to
1–3 devices, and under 5 ms latency it is a tie.** The estimation and learning claims
match their stored results, and all 12 tests pass. I did not retrain any network.

Reviewer: independent verifier, 2026-12-16, 18:04–18:30 EST. Every number below is
**simulation** of the bench copies unless it is labelled calculation. No physical
measurement exists.

## One line per claim

| # | Claim (short) | Verdict | Why |
|---|---|---|---|
| 1 | Relaxation predictor closes the One-gram gap on the leader (tune 24/26, bare 15/26, creep 21/26) | **Reproduced** | Same numbers bit for bit on tune 48. Transfer 48 (held out): bare 17/25, predictor 23/25 (92 %), gated creep 22/25. No leak. |
| 2 | Predictor is more robust than the creep integrator to wear, hinge friction and latency, but not to ×1.35 wear | **Overstated** | The numbers against ungated creep reproduce exactly. Against control's gated creep (17:44) the gaps are 24 vs 21 (wear ×1.2), 23 vs 20 (hinge), 17 vs 14 (×1.35) and 21 vs 22 (latency, predictor slightly behind). The "kept of 10" development rows are below the protocol's 24-success support. |
| 3 | Predictor does not rescue FIT0483 with its stock encoder | **Reproduced** | Tune 48: bare 15/26, predictor 17/26, matching the report. |
| 4 | Mode-4 lag = v/(ω·comp); a one-term fit predicts the window change | **Reproduced** (by test) | T10 passes. 1 gf × 95 /s × 6.78e-4 m/N = 0.63 mm/s, as stated. |
| 5 | Sensorless GM2804 fails the delicate jobs; network better than ridge (0.074 vs 0.121 N) | **Plausible, not re-run** | Matches stored `dev_none.json`. Small labelling issue: 0.074 N uses commanded current and voltage. The investigator flagged these as a shortcut channel. With plant-only inputs the result is 0.080 vs 0.134 N, the same ratio and the same conclusion. |
| 6 | Cheap distorted sensor: per-device calibration dominates; population net 4.6× worse | **Plausible, not re-run** | Splits are by population and device. Caveat: the station calibration run uses the device's own test surface and gap (see details). |
| 7 | Closed loop: off-policy residual hurts; on-policy residual +3.1 [−3.1, +9.5] | **Plausible, not re-run** | Matches `closed_retention.json`. The six-family means include One gram (10 reference successes) and Squeeze (20), both unresolved under the protocol. |
| 8 | Shortcut learning: request-as-input collapses under gain shift | **Plausible, not re-run** | Matches stored results. Sound and useful. |
| 9 | Learning did not repair unseen shifts; re-tare beat learning; ensemble UQ failed | **Plausible, not re-run** | Matches stored results and T7. |
| 10 | Current audits sensor gain only coarsely | **Plausible, not re-run** | T6 passes. |
| 11 | With a good sensor, learning has little left | **Plausible, not re-run** | T8 passes. |
| 12 | No added delay; small computation | **Overstated (minor)** | Code computes 12 `pow` + 12 `exp` per tick while fitting, not 12. State is 29 doubles plus an int, not 26. The tau grid could be precomputed. No microcontroller timing, as stated. |

## What I ran

All runs used the leader built exactly as `team/learn/closed.py` `cand*` arms build
it. My scratch script is `revc/out/affordable/team/verify-learn/vrelax.py` and its
outputs are in `verify-learn/runs/`. The summary is `verify-learn/summary.json`.
Everything ran as one heavy queue job at a time: about 6 minutes in total.

- `python3 -B -m unittest -v revc.force.affordable.team.learn.test_learn`: 12 of 12
  pass. Log: `verify-learn/tests.log`.
- Tune 0–47 and transfer 0–47: reference, bare leader, predictor (`relax=1`),
  ungated creep (`creep_ki 1600, creep_max .001`) and **gated creep** (`+ creep_vfc
  1.5, creep_vmin .0002`, control 17:44 and CONTROL.md). Tune was run nominal and
  under wear ×1.2, wear ×1.35, hinge 4 mN and 5 ms latency. Transfer was run nominal
  and under wear ×1.2.
- FIT0483 bare vs predictor on tune 0–47.

### One gram kept of reference successes (six-family retention in brackets)

| Population, plant | Bare | Predictor | Ungated creep | **Gated creep** |
|---|---:|---:|---:|---:|
| Tune 48, nominal | 15/26 (0.930) | **24/26** (0.987) | 21/26 (0.968) | 22/26 (0.974) |
| Tune 48, wear ×1.2 | 15/26 | **24/26** (0.987) | 9/26 (0.891) | 21/26 (0.968) |
| Tune 48, wear ×1.35 | 13/26 | **17/26** (0.939) | 8/26 | 14/26 (0.920) |
| Tune 48, hinge 4 mN | 15/26 | **23/26** (0.970) | 8/26 | 20/26 (0.951) |
| Tune 48, reading 5 ms late | 14/26 (0.891) | 21/26 (0.936) | 12/26 (0.871) | **22/26** (0.942) |
| **Transfer 48, nominal** | 17/25 (0.939) | **23/25** (0.979 [0.954–0.996]) | — | 22/25 (0.972) |
| **Transfer 48, wear ×1.2** | 17/25 | **23/25** (0.979) | — | 20/25 (0.959) |
| FIT0483, tune 48 | 15/26 | 17/26 | — | — |

Every learn-reported tune number reproduces exactly. Families 1, 2, 4, 5 and 10 lose
no device to the predictor on development 64 (from learn's CSVs), tune 48 or
transfer 48. This agrees with adversary's 96-transfer run (BULLETIN 18:02: predictor
One gram 94 %, gated creep 88 %).

## Details

### Leak check of the predictor: clean

`team/learn/sim/motion.inc` `relax_ff()` reads only these:
- the request `set`;
- the opening flag;
- the tick length;
- the controller's own commanded velocity `move`.

It reads no plant state, true force, material or seed. The state lives in `Servo`
members, so it is per run. Nothing carries over between trials. The leader's
free-air tare (`attack.free_air_tare`) uses only the sensed reading with zero request,
a declared procedure. The settings (t0 0.05, T 0.15, cap 2 mm/s) are flat in the
sensitivity sweep except T 0.25, so there is no sign of closed-loop tuning on tune.
The transfer result above is the out-of-sample check, and it holds.

### Limits of the headline that the report understates

1. **The gain comes from two material models.** Materials cycle with device index
   (`unseen.PADS`, index mod 8). On tune, all 9 gains are `wu_b` (3) or `delayed`
   (6). On development 64 the gains are 7 `delayed` and 1 `wu_b`. On transfer 48 all 6
   gains are `delayed`. The sign test treats
   devices as independent, which is fine inside this simulator. But "relaxing
   objects" here means two relaxation models.
2. **The design fits the One-gram job's timing.** The request settles at 0.59 s and
   the step comes at 0.84 s (`jobs.BASE`). The fit window 0.64–0.79 s was chosen
   offline from that schedule. `relax_jump` = 0.02 N exceeds the 1 gf (0.0098 N)
   step, so the prediction carries through the ±1 gf change. An adjustment of more
   than 2 gf would reset the fit and leave about 0.2 s with no compensation. That
   was not tested. The report states the 0.2 s dead time but not the 2 gf reset.
3. **The comparator is stale (claim 2).** Gated creep was posted at 17:44 (BULLETIN).
   It is in control's bench and documented in CONTROL.md, yet every learn creep arm
   is ungated. LEARN.md's "creep integrator collapses under wear" is true only of
   the ungated law. The fair statement is this: on tune 48 the predictor beats gated
   creep by 1–3 One-gram devices under nominal, wear and hinge conditions, ties it
   under 5 ms latency, and both fail the 75 % floor at wear ×1.35 (17/26 against
   14/26). None of these paired differences against gated creep was tested for
   significance, and with 1–3 devices they would not be resolved.
4. **Support.** The development "kept of 10" robustness rows (claim 2) have fewer than
   24 reference successes, so the protocol calls them unresolved. The 64- and
   48-device rows meet support (29, 26 and 25 successes).
5. **The opening paragraph of LEARN.md is stale.** It still quotes tune "11/13 kept"
   (24 devices) and "24/26 against 9/26" against ungated creep.

### Estimation and learning claims (5–11)

I did not retrain the networks (est, est2, smallres and onpolicy are heavy). I checked
the code paths and the stored results:

- **Splits are correct.** Population models are fitted on `train`, selected on
  `tune` and reported on `development`. Per-device calibration uses only each
  device's station run, which is excluded from scoring (`est2.evaluate` drops
  `kind == "cal"`). The residual network is trained on train devices. On-policy data
  is regenerated on train devices. There is no frame-level split.
- **Possible minor object leak (untested).** The station calibration run
  (`gen.traces`, r = 0) presses the device's **own test surface at its own gap**.
  A real station would use a station fixture. The memory bank maps reading to force,
  so the object should matter little. Still, the protocol separates calibration from
  test by object. Fix: run the station excitation on a fixed reference surface
  (for example a `hard` pad at a fixed gap) and confirm that the bank's 0.0165 N
  and the closed-loop 79.6 % do not move.
- **E1 input labelling.** The E1 headline (0.074 N) includes `icmd` and `volt`. In
  the station data these came from a controller closing the loop on the force sensor.
  LEARN.md calls the row "Plant inputs". The truly plant-only run (`LEARN_BASE=plant`)
  gives 0.080 vs 0.134 N. The conclusion is unchanged, because both fail 0/24.
- **Unresolved families in the closed-loop retention.** `closed_retention.json`
  averages One gram (10 reference successes) and Squeeze (20) into the six-family
  mean. Neither meets the 24-success support rule. Report them as unresolved beside
  the mean.
- **T5, T12 and parts of T10 check stored JSON and CSV values.** They guard against
  report drift, not against a wrong simulation. T11 and T9 do run the C++ copy.

## Fixes I recommend (not applied; the investigator owns the code)

1. Add a `candgated` arm to `closed.py` (control's `creep_vfc 1.5, creep_vmin .0002`).
   Restate claim 2 against it, with paired sign tests.
2. Correct the LEARN.md opening paragraph to the 48-device numbers. Name the creep
   variant compared.
3. State the 2 gf reset (`relax_jump`) as a limit. Test a 3 gf adjustment, or make
   the reset threshold independent of the job's step size.
4. Report which materials the gains come from.
5. Correct the cost line: 24 transcendental calls per tick while fitting, and 29
   doubles of state. Better, precompute the 12 τ values.
6. Re-run the station calibration on a fixed reference surface. This removes the
   object exposure from E2 and the in-loop bank.

## What this review does not cover

- Retraining or re-running E1, E2, the ensemble, the monitor, few-shot or on-policy.
  I checked only their stored results and code paths.
- Choice-population runs, and transfer beyond 48 devices. Adversary covered 96.
- Slipping, two-time-constant or larger-step contacts for the predictor.
- Microcontroller timing.
- Prices. The learn report cites none for its claims.
