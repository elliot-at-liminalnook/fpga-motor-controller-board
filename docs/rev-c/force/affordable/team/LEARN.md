# Learning helps a little, calibration helps a lot, nothing learned replaces a force sensor, and a two-parameter fit closes the One-gram gap (Investigator 5, slug `learn`)

**Status: results v5 (final), 18:05 EST 2026-12-16.** All results are simulations of the
frozen single-finger C++ bench (`lab.run`), or of my copy of it, unless labelled
calculation, published or source price. No physical measurement exists. The sections
up to E2 score force estimates offline against the plant's true contact force. The
closed-loop and relaxation sections score task success with the protocol's own
grading (`jobs.grade`, `jobs.adjustments`) against the $805.02 reference on the same
devices.

**For the integrator, the most useful result is not learning.** It is a
**per-contact relaxation predictor**: a 2-parameter first-order fit, made once per
contact from the controller's own commanded velocity, then fed forward. On the
leading candidate it matches the control investigator's creep term on One gram
(development: 10/10 kept; tune: 11/13 kept, against 7/13 without either). Under
plant friction wear ×1.2 it does not collapse as the creep term does (tune 48:
24/26 against 9/26). At ×1.35 it also degrades (17/26). See
[Relaxation predictor](#relaxation-predictor-for-one-gram-a-fit-not-a-network)
and conclusion 10.

## Conclusion

1. **Sensorless force on a GM2804 drive fails the delicate jobs regardless of learning.**
   Here, sensorless means current, encoder and command history with no force sensor.
   The test used 24 development devices. The best estimator was a neural network
   plus a per-device correction. Its contact-force root mean square (RMS) error was
   0.074 N. The best non-learned estimator scored 0.121 N. That is a real 39 % gain,
   with a paired 95 % interval of 33–44 %. Even so, 0 of 24 devices met the
   job-4 hold-estimate tolerance of ±0.05 N worst error and ±0.02 N bias. All 24 missed
   the job-1 touch tolerance of 0.5 gf. The median worst touch error was about 7.6 gf.
   **Calculation:** gear stiction plus cogging lets a stationary motor hold a 1 N load
   with any motor force in a band of about ±0.13 N, plus up to ±0.19 N of cogging.
   Learning can narrow that band using motion history. It cannot remove it. Removing the
   force sensor is therefore not a route to the delicate jobs (families 1–4) on this
   drive.
2. **With a cheap, imperfect force sensor, individual calibration is the dominant
   lever. Learning adds a measurable but secondary gain.** The modelled sensor had a
   ±20 % gain spread, offset, square-law nonlinearity, hysteresis and 0.35 s creep, an
   assumed and unmeasured set of distortions.
   - **Raw reading:** 0.288 N contact RMS.
   - **Static per-device fit `a + b s + c s²` from a 3.2 s station run:** 0.043 N.
   - **Per-device memory-bank fit (9 coefficients, same run):** 0.0165 N.
   - **Population network with a per-device residual:** 0.107 N.
   - **Learned residual on top of the per-device bank:** 0.0098 N. That is a ratio of
     0.59 (95 % interval 0.52–0.69) to the bank alone, and 21 of 24 devices improved.

   The learned residual is mixed at task level. Hold estimates passed 23/24 against
   21/24, but 1 gf touch estimates passed only 16/24 against 19/24. The reference
   bridge, well calibrated, scores 0.0049 N and passes 24/24 on both.
3. **Population learning cannot replace individual calibration.** The population
   network, without the per-device fit, was 4.6 times worse (95 % interval 3.7–5.5)
   than a three-coefficient per-device static fit. No device was better, and hold
   estimates passed 1/24 against 21/24. Unit-to-unit gain spread cannot be seen
   without a reference force.
4. **Learning did not repair shifts it had no information about.** With a 15 K sensor
   temperature change, no thermometer and stale calibration, the learned residual
   gave no gain: ratio 1.00 (0.91–1.07). After doubled hysteresis and creep ("aged"),
   the gain was only 6 %. Recalibration, not learning, is the remedy.
5. **Shortcut learning is real here and easy to miss.**
   - **Request as input:** given the force request, a sensorless network looks
     usable. Hold estimates pass 4–9/24, and the 5 Hz tracking RMS of 0.023 N falls
     under the 0.025 N job-10 limit. If the actual force departs from the request
     (station sensor gain 0.8), the error rises to 0.35–0.36 N and hold estimates
     pass 0/24.
   - **Plant-only inputs:** the network still failed outside the training force
     range, with a −0.61 N bias above 4 N. Linear and physics models extrapolated
     gracefully. It also pulled a 1.25 N hold toward the trained 1 N plateau, adding
     a −0.07 N bias in the 0.5–2 N band.

2b. **Closed loop confirms the order: calibration first, learning last.** This test
    used a copy of the bench that runs the estimator inside the controller
    (`team/learn/sim`), with families 1–5 and 10 on 24 development devices.
    Retention against the $805.02 reference with the badly distorted cheap sensor:

    | Arm | Retention | 95 % interval |
    |---|---:|---:|
    | Raw reading | 11.8 % | — |
    | Per-device gain and tare (all the frozen controller can hold) | 34.7 % | 31–39 % |
    | Per-device memory bank in the loop | **79.6 %** | 73–86 % |
    | Bank + learned residual network in the loop | **75.3 %** | 71–79 % |
    | Reference-quality bridge on the same motor | 95.8 % | — |

    **The learned residual made the finger worse in the loop,** even though it
    halved the offline error. Touch went from 21 to 23/24, but Fragile fell from
    24 to 17/24: it moved the estimate near 0.1 N by +0.4–0.8 gf, so the controller
    undershot the ±1 gf Fragile window.

    **The cause is off-policy training.** The network learned from runs where the
    controller closed the loop on the raw reading. Retrained on runs with the bank
    estimator in the loop (on-policy, train devices only), it reached:

    | On-policy residual vs bank | Value |
    |---|---|
    | Retention (development) | **82.6 %** [78.0–87.9] against 79.6 % |
    | Successes | Touch 23, Fragile 24, Squeeze 18/20 |
    | Paired difference | **+3.1 points, 95 % interval −3.1 to +9.5** |
    | Tune devices (8, confirmation) | identical to the bank |

    So learning's closed-loop contribution here is unresolved and at most a few
    points. Weighting the loss toward light forces, an a-priori "task-aware" fix,
    made it worse: 71.1 %, Fragile 12/24, and 4/8 on tune. One gram is lost in every cheap-sensor arm
    (0–1 of 10 reference successes). Its ±0.25 gf steps sit far below this sensor's
    1–5 gf hysteresis.
6. **With a sensor of the quality the current candidates assume, learning has almost
   nothing left to do.** The modelled sensor has ±5 % gain spread and a tenth of the
   distortion above. The per-device bank reaches 0.0038 N contact RMS, with touch
   23/24 and hold 24/24. That is below the 0.0049 N of the reference bridge's own
   reading. A learned residual brings it to 0.0026 N with touch still 23/24: a 1 mN
   gain with no task-level change.
7. **Online adaptation without learning beat learning on offset drift.**
   - **Free-air re-tare:** reading the sensor during the first 2–10 ms of every run,
     before contact, removed the 15 K temperature offset completely. The bank error
     went from 0.045 to 0.017 N and touch from 4/24 to 16/24.
   - **Ensemble uncertainty:** a 4-network ensemble's uncertainty did not notice
     stale calibration. Interval coverage fell from a nominal 90 % to 10 % (temp)
     and 25 % (aged), while the predicted σ stayed at 4.5 mN.
8. **Motor current can audit the force sensor, but only coarsely.** A per-session
   cross-check of the controller's force belief against a station-calibrated
   sensorless estimate gives these sensor-gain RMS errors:
   - learned network + residual: 1.7 %;
   - per-device ridge: 3.0 %;
   - population physics: 6.5 %.

   **Detection rates** use a 3σ threshold set on tune devices. A 10 % gain error is
   flagged on 8–9 of 24 devices and a 5 % error on 0 of 24. That is enough to catch a
   gross fault, such as a swapped calibration file between units that differ by more
   than about 15 %. It is not enough to catch the 1–2 % thermal gain drift that
   costs One gram.

   **The learned monitor is more precise but biased.** It reports a true 0.90 gain
   as 0.93, shrinking toward its training prior. The linear monitor is unbiased,
   reporting 0.895.

9. **Few-shot personalization with a population prior only matters for an
   unrealistically short station run.** The test fitted the per-device bank on
   prefixes of the station run.
   - **0.4 s (rising ramp only):** the plain bank is singular. Condition number is
     8,200 against 19 for the full run, and the error is 0.63 N. Shrinking toward
     the train population's mean coefficients rescues it to 0.047 N.
   - **0.8 s (one load and unload):** the plain bank already gives 0.021 N with
     touch 20/24. Shrinkage adds nothing.
   - **At 1.6–3.2 s:** the tune-selected shrinkage hurts the lightest forces. Touch
     fell to 7–10/24 against 19–20/24.
   - **Station time:** the saved seconds are worth about 3 cents at $45/h, small
     beside fixturing. The station procedure needs a load and unload cycle and light
     steps, not a smarter learner.

10. **A two-parameter per-contact fit fixes the One-gram relaxing-object gap, and is
    more robust to friction wear than the creep integrator.** On the leading
    candidate, development devices (One gram kept of reference successes):

    | Arm | Nominal | Wear ×1.2 | Wear ×1.35 |
    |---|---:|---:|---:|
    | Neither | 8/10 | 8/10 | 7/10 |
    | Relaxation predictor | **10/10** | **10/10** | **9/10** |
    | Creep term | 10/10 | 2/10 | 2/10 |

    It also keeps 10/10 with 4 mN output-hinge friction (creep 3/10), and with the
    force reading 5 ms late (creep 3/10). **Qualification from tune 48:** at wear ×1.2
    it keeps 24/26 and with hinge friction 23/26, but at wear ×1.35 only 17/26 (65 %,
    below the floor; creep 8/26).

    On tune (confirmation): none 7/13, relaxation predictor 11/13, creep term 11/13.
    On the larger tune 48: none 15/26, predictor **24/26 (92 %)**, creep 21/26.
    Retention was 0.930, 0.987 and 0.968. On development 64 the predictor keeps 28/29.
    Every other family is unchanged. This is a physics-structured estimator, not a
    learned network. Learning (offline) only told us the drift is close to one
    exponential.

**Recommendation for the integrated design.**

- **Required:** keep a priced force sensor in the finger, and budget a per-device
  calibration with a structured memory model.
- **Adopt:** the relaxation predictor (`law.relax = 1`) in place of the creep term,
  pending adversary's transfer check. It is 26 doubles of state and no new part.
  It needs about 0.2 s of settled contact before a delicate adjustment.
- **Optional, not recommended now:** a small learned residual. If used, it must:
  - sit on top of that calibration;
  - take no request input;
  - be trained on-policy (data collected with it in the loop);
  - be scored on task success;
  - be bounded, with a fallback to the calibrated estimate.

  Even then, its closed-loop gain was unresolved (+3 points, interval −3 to +9).
- **For the price tiers:** do not count on learning to recover capability lost by
  deleting the sensor.

## Terms

- **Contact RMS:** root mean square of estimated minus true contact force over samples
  where the true force exceeds 5 mN.
- **Hold pass:** estimation-only analogue of job 4. Over the last 800 ms of the 1 N
  hold, |mean error| must be at most 0.02 N and worst error at most 0.05 N.
- **Touch pass:** worst error of at most 0.5 gf (4.9 mN) in the last 45 ms of the 1 gf
  touch.
- These are necessary, not sufficient, conditions for the corresponding job. A
  closed loop adds its own errors.
- **Per-device calibration ("_dev"):** fit on one 3.2 s station run per device,
  `gen.station()`. The run is two slow 0–4–0 N ramps, a 1 N hold with a 5 Hz wobble
  and light steps. The station knows the true force only during this run. Every
  scored trace is a different run: random excitation and jobs 1, 2, 3 (+0 and +1 gf),
  4, 5 and 10.
- **Population ("_pop"):** fitted on 32 train devices, with model size selected on
  8 tune devices and reported on 24 development devices. Splits are by whole device.
- **Memory bank:** the sensor reading, its square and an offset, plus three play
  (backlash) operators of 0.05, 0.1 and 0.2 N half-width and three first-order lags
  of 0.03, 0.3 and 1 s. This is a generic structure. It does not encode the bench's
  exact 0.1 N and 0.35 s values, though it brackets them.

## Setup and information honesty

- **Plant spread:** an assumption declared in `gen.SPREAD`, applied to the plant
  only. Torque constant has σ 4 % and winding resistance σ 5 %. Coulomb and viscous
  friction vary lognormally with σ 0.3, and load-dependent friction with σ 0.4. The
  controller keeps nameplate constants. Without this spread every cheap device in the
  bench would share identical motor friction, and per-device calibration would look
  useless by construction (see the integrator items).
- **Data generation:** the previous agent's staged controller (`common.cheap`, mode 4,
  GM2804 model) closes the loop on the bench force sensor. In the station runs of the
  train population the controller's sensor gain varies 0.9–1.1, so actual force
  differs from the request.
- **E1 deployed inputs:** measured q-axis current (block mean), current setpoint,
  applied voltage, encoder position, controller velocity and absolute encoder angle.
  The angle enters as sin and cos of 84× and 168× angle, the cogging order: the least
  common multiple of 12 slots and 14 poles in [DRIVES.md](../DRIVES.md). Lags span
  0–32 ms at 2 kHz.
- **E2 deployed inputs:** the cheap sensor reading history plus the same motor
  signals. The request is excluded except in the shortcut test.
- **Truth:** the plant's mean contact force over each 0.5 ms block. It is used only
  for fitting (train, and the station run) and for scoring.
- **Causality:** every feature is causal. Test T3 perturbs future samples and checks
  that past features do not change.
- **Shifts:** applied at test time to development devices only, always with the
  unshifted (stale) station calibration.
  - **hot:** +40 K winding. Copper resistance rises 0.393 %/K (calculation from the
    standard copper coefficient). The torque constant falls 0.12 %/K, a typical NdFeB
    remanence coefficient. **That figure is unverified: no datasheet was read in this
    session.** Grease viscosity falls 30 % (assumption).
  - **worn:** dry and load-dependent friction doubled.
  - **stiff:** surface compliance ×0.3.
  - **scale:** the station controller's sensor gain is 0.8.
  - **temp:** the sensor is 15 K warm with no thermometer. The per-device offset
    coefficient has σ 3 mN/K, an assumption.
  - **aged:** hysteresis and creep doubled.

## E1 sensorless results (24 development devices, contact RMS in N)

| Estimator | Uses station data? | none | hot | worn | stiff | scale | hold pass | touch worst median, gf |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Physics, nameplate constants | no | 0.292 | 0.300 | 0.334 | 0.302 | 0.303 | 0/24 | 31.9 |
| Physics regressors, population fit | train | 0.257 | 0.255 | 0.301 | 0.268 | 0.283 | 0/24 | 31.1 |
| Ridge on lagged features, population | train | 0.157 | 0.173 | 0.231 | 0.156 | 0.181 | 0/24 | 14.4 |
| Physics regressors, per device | station | 0.270 | 0.239 | 0.281 | 0.426 | 0.353 | 0/24 | 18.1 |
| Ridge on lagged features, per device | station | 0.121 | 0.204 | 0.193 | 0.147 | 0.138 | 0/24 | 16.3 |
| Network, population | train | 0.103 | 0.107 | 0.149 | 0.106 | **0.318** | 0/24 | 7.9 |
| Network + per-device residual | both | **0.074** | 0.095 | 0.125 | 0.082 | **0.298** | 0/24 | 7.6 |

- **Gain from learning:** network + residual over the per-device ridge gives an RMS
  ratio of 0.61 (95 % interval 0.56–0.67, whole-device bootstrap), and all 24
  devices improve. Under hot, worn and stiff the ratios are 0.47, 0.64 and 0.56.
  [`marginal.json`](../../../../../revc/out/affordable/team/learn/results/marginal.json)
- **Delay:** in the squeeze, estimates are aligned with the true force within ±1 ms
  (median). This is the best shift between estimate and true force. The weak point is
  not delay but false contact during approach: every estimator crossed 0.05 N
  hundreds of milliseconds before true contact on 24 of 24 devices. Accelerating the
  rotor and stiction look like contact to a current-based estimator.
- **Physics per device lost to the population fit.** With 11 regressors and stiction,
  the 3.2 s station run is ill-conditioned. Its 4 N squeeze error is 0.33 N. A better
  physical friction-state observer (LuGre or Dahl type) was not tried; see the next
  experiments. **The physics baseline is therefore not "well tuned" in the strongest
  sense.** The floor in T1 limits how much a better one could gain at standstill.

**Shortcut test**
([`request_none_scale.md`](../../../../../revc/out/affordable/team/learn/results/request_none_scale.md)):

| Network + per-device residual | Contact RMS | Hold pass | Hold bias median | Track RMS median |
|---|---:|---:|---:|---:|
| Plant inputs, no request | 0.074 N | 0/24 | 0.017 N | 0.051 N |
| With request, nominal | 0.053 N | **9/24** | 0.006 N | **0.023 N** |
| With request, actual ≠ request (gain 0.8) | **0.365 N** | 0/24 | 0.191 N | 0.183 N |

**Breakdown by force**
([`shortcut_bins.csv`](../../../../../revc/out/affordable/team/learn/results/shortcut_bins.csv)):
with plant-only inputs under the gain shift, the population network's error is
unchanged below 0.5 N. Its bias is −0.07 N at 0.5–2 N and −0.61 N above 4 N, which is
out of training range. The per-device ridge stays near −0.06 N above 4 N.

## E2 cheap-sensor results (24 development devices)

| Estimator | Contact RMS, N | Hold pass | Touch pass | temp (stale cal) | aged (stale cal) | stiff |
|---|---:|---:|---:|---:|---:|---:|
| Reference bridge reading (E1 data, for scale) | 0.0049 | 24/24 | 24/24 | — | — | — |
| Raw cheap reading | 0.288 | 4/24 | 2/24 | 0.289 | 0.345 | 0.293 |
| Static per device (a + b s + c s²) | 0.043 | 21/24 | 10/24 | 0.060 | 0.118 | 0.043 |
| Memory bank, population | 0.266 | 5/24 | 3/24 | 0.267 | 0.306 | 0.268 |
| **Memory bank, per device** | **0.0165** | 21/24 | **19/24** | 0.045 | 0.107 | 0.015 |
| Ridge, all features, population | 0.177 | 0/24 | 4/24 | 0.178 | 0.198 | 0.166 |
| Network, population | 0.196 | 1/24 | 11/24 | 0.193 | 0.201 | 0.166 |
| Network, population + per-device residual | 0.107 | 0/24 | 7/24 | 0.105 | 0.131 | 0.111 |
| Network, 32 ms window only (no bank) | 0.192 | 0/24 | 0/24 | 0.190 | 0.204 | 0.179 |
| **Bank per device + learned residual** | **0.0098** | **23/24** | 16/24 | 0.045 | 0.100 | 0.009 |

- **What learning adds:** the learned residual over the per-device bank has an RMS
  ratio of 0.59 (0.52–0.69). Under temp it is 1.00 (0.91–1.07), under aged 0.94
  (0.92–0.95) and under stiff 0.58 (0.50–0.69).
- **Where the gain goes:** it lands mostly at middle and high force. It made the
  lightest touch worse on 3 devices.
- **What learning does not replace:** individual calibration. Population network
  against the static per-device fit gives a ratio of 4.58 (3.65–5.48).
- **Short windows do not discover slow memory.** The 32 ms-window network showed
  false contact about 475 ms before true contact on 23/24 devices. With the bank as
  input this became about 2 ms. Learning does not discover 0.35 s memory from 32 ms
  windows. Feature design (physics) supplied it.
- **Delay:** all sensor-based estimators align with truth within ±1 ms in the squeeze.
  The memory bank costs no measurable delay.

## Uncertainty, adaptation and monitoring (E2 and E1 extensions)

**Ensemble uncertainty**
([`uq.csv`](../../../../../revc/out/affordable/team/learn/results/uq.csv)). The
estimate is the per-device bank plus the mean of 4 residual networks (different
seeds). The variance is the station residual variance plus the ensemble variance.

| Shift (stale station calibration) | Coverage of nominal 90 % interval | Coverage of nominal 68 % | Median σ | RMS of z |
|---|---:|---:|---:|---:|
| none | 0.81 | 0.62 | 4.5 mN | 1.78 |
| temp, 15 K | **0.10** | 0.04 | 4.5 mN | 9.8 |
| aged, 2× hysteresis and creep | **0.25** | 0.16 | 4.5 mN | 18.1 |
| stiff | 0.82 | 0.64 | 4.6 mN | 1.64 |

**Free-air re-tare**
([`adapt.csv`](../../../../../revc/out/affordable/team/learn/results/adapt.csv),
`adapt.py`). This is online adaptation without learning. Readings in the first 2–10 ms
of each run, before contact, are compared with the same window of the station run.

| Shift | Estimator | Contact RMS, no re-tare | With re-tare | Touch pass, no / with |
|---|---|---:|---:|---:|
| none | bank per device | 0.0165 | 0.0168 | 19 / 19 |
| temp | bank per device | 0.045 | **0.017** | 4 / 16 |
| temp | bank + learned residual | 0.045 | **0.0105** (hold 24/24) | 4 / 13 |
| aged | bank per device | 0.107 | 0.107 | 14 / 14 |

Re-tare removes the temperature effect only because the declared effect is a pure
offset (`temp1` = 0). A temperature-dependent gain, as the adversary modelled for Hall
sensors, needs a thermometer or recalibration. Aging of the memory terms needs a
station revisit. Neither learning nor re-tare fixes it.

**Better sensor** (`LEARN_SENSOR=gm28h`, `gen.SENSOR_GOOD`, an assumption). Model
size is inherited from the gm28s tune selection; no separate tune run was made.

| Estimator | Contact RMS | Hold | Touch | Contact RMS at temp (stale) |
|---|---:|---:|---:|---:|
| raw | 0.0586 | 15/24 | 6/24 | 0.0593 |
| static per device | 0.0071 | 24/24 | 15/24 | 0.0105 |
| bank per device | **0.0038** | 24/24 | **23/24** | 0.0087 |
| population network | 0.0551 | 13/24 | 5/24 | 0.0576 |
| bank + learned residual | **0.0026** | 24/24 | **23/24** | 0.0082 |

**Sensor-gain monitor**
([`monitor.csv`](../../../../../revc/out/affordable/team/learn/results/monitor.csv),
`monitor.py`, plant-only inputs). Statistic: r = Σ(b·e)/Σ(e·e), where b is the
controller's own force belief and e is the sensorless estimate, over one 13 s session.

| Monitor estimator | Gain RMS error at g = 1 | 3σ threshold (tune) | Flagged at 0.90 / 0.95 / 0.98 / 1.02 | Median estimate at true 0.90 |
|---|---:|---:|---|---:|
| Physics, population | 6.5 % | 16.6 % | 5 / 0 / 0 / 1 of 24 | 0.900 |
| Ridge, per device | 3.0 % | 13.2 % | 8 / 0 / 0 / 0 | 0.895 |
| Network, population | 3.7 % | 11.9 % | 0 / 0 / 0 / 0 | **0.926** |
| Network + per-device residual | **1.7 %** | 7.5 % | 9 / 0 / 0 / 0 | **0.933** |
| Oracle (true force) | 0.006 % | 0.02 % | 24 / 24 / 24 / 24 | 0.900 |

No false alarms occurred at g = 1 on any of the 24 development devices.

**Few-shot calibration**
([`fewshot_gm28s.csv`](../../../../../revc/out/affordable/team/learn/results/fewshot_gm28s.csv),
[`fewshot_gm28h.csv`](../../../../../revc/out/affordable/team/learn/results/fewshot_gm28h.csv),
`fewshot.py`). Contact RMS in N, with touch pass in brackets. "eb" is the empirical-Bayes
shrinkage toward the train population mean, with strength chosen on tune for gm28s and
fixed at 0.01 for gm28h, which has no tune set.

| Station prefix | gm28s static | gm28s bank | gm28s bank eb | gm28h static | gm28h bank | gm28h bank eb |
|---|---|---|---|---|---|---|
| 0.4 s | 0.060 (14) | **0.629** (16) | 0.047 (13) | 0.028 (23) | **0.509** (14) | 0.012 (23) |
| 0.8 s | 0.046 (14) | 0.021 (20) | 0.021 (20) | 0.0076 (23) | 0.0137 (23) | 0.0098 (23) |
| 1.6 s | 0.045 (11) | 0.017 (20) | 0.018 (10) | 0.0072 (11) | 0.0049 (23) | 0.0044 (21) |
| 3.2 s | 0.043 (10) | 0.0165 (19) | 0.0175 (7) | 0.0071 (15) | 0.0038 (23) | 0.0040 (18) |

**Light-force accuracy needs targeted calibration.** A static fit over the whole
0–4.7 N range loses light-force accuracy: on the better sensor, touch falls from
23/24 at 0.8 s to 11–15/24 at 1.6–3.2 s. The quadratic and hysteresis compromise
favours high force. Weight light forces in the station fit, or fit a separate
light-force range.

## Relaxation predictor for One gram (a fit, not a network)

**Takeaway.** The One-gram failure on relaxing objects is predictable from about
150 ms of the controller's own motion. Feeding that prediction forward recovers the
reference's successes without the wear fragility of an integrator.

**Mechanism (calculation, T10).** Mode 4 turns force error into velocity
(`correction = omega·comp·error`). A relaxing object needs continued motion v(t) to
keep the force constant, so the loop must hold an error v/(omega·comp). With
omega = 95 /s and comp(4.5 N) ≈ 6.78e-4 m/N, 1 gf of error buys 0.63 mm/s. The
relaxation slows between the One-gram windows, so the error changes: about
0.65 → 0.30 → 0.20 gf on the delayed objects. That change reads as a step error. T10
checks the formula against simulated window errors on 9 relaxing devices (median
difference 0.05 gf, worst 0.35 gf).

**Offline feasibility (`relax.py`, development gm28 data).** A fit of
v = A·exp(−t/τ) over 0.64–0.79 s, before the first window, predicts the W1 → W2 lag
change to a median 0.10 gf on delayed objects, against an actual change of 0.39 gf.
On non-relaxing materials the fitted A is near zero, with errors of 0.02 gf.
Holding the last velocity instead (no decay) is wrong by 0.5–1.4 gf.

**Controller (`team/learn/sim/motion.inc`, `law.relax`).**
- **When it fits.** On a steady request of at least 0.5 N it accumulates, from 50 to
  200 ms after the request settles, the sums needed to fit the commanded velocity
  `move` for 12 values of τ from 0.02 to 5 s.
- **What it fits.** It picks τ by least squares, with A in closed form. This uses
  only the controller's own command history.
- **What it does with the fit.** It adds A·exp(−t/τ), capped at ±2 mm/s, to the
  velocity correction.
- **Reset.** It resets when the request moves by more than 0.02 N, falls below
  0.5 N, or opening starts.
- **Cost.** Memory is 26 doubles. Computation is 12 exponentials per tick during
  the 150 ms fit and one afterwards. No new sensor and no calibration.
- **Choice of settings.** They were set once from the offline fit window. They were
  not tuned on any closed-loop run.
- **Identity.** With relax = 0 the copy reproduces the frozen bench (T11a). Device
  results also matched the frozen gm28 run on 6 devices.

**Results** (simulation, 24 devices each; One gram kept of reference successes;
retention is the six-family protocol mean with device bootstrap). Source:
[`relax_retention.json`](../../../../../revc/out/affordable/team/learn/results/relax_retention.json).
Columns: kept by neither / by the relaxation predictor / by the creep term.

| Drive | Population | Plant | Neither | Relaxation predictor | Creep term |
|---|---|---|---|---|---|
| Leader | development | nominal | 8/10, 95.8 % | **10/10, 99.2 %** [97.4–100] | 10/10, 99.2 % |
| Leader | development | wear ×1.2 | 8/10, 95.8 % | **10/10, 99.2 %** | 2/10, 85.8 % [81.7–90.7] |
| Leader | development | wear ×1.35 | 7/10, 94.2 % | **9/10, 97.5 %** | 2/10, 85.8 % |
| Leader | development | hinge friction 4 mN | 8/10, 95.1 % | **10/10, 98.5 %** | 3/10, 86.8 % |
| Leader | development | force reading 5 ms late | 8/10, 90.4 % | **10/10, 93.8 %** | 3/10, 81.4 % |
| Leader | tune | nominal | 7/13, 92.3 % | **11/13, 97.4 %** [93.6–100] | 11/13, 97.4 % |
| GM2804, plant spread | development | nominal | 8/10, 95.8 % | **10/10, 99.2 %** | 8/10, 95.8 % |
| GM2804 | development | wear ×1.35 | 8/10, 95.8 % | **10/10, 99.2 %** | 8/10, 95.8 % |
| GM2804 | tune | nominal | 6/13, 91.0 % | **9/13, 94.9 %** | 7/13, 92.3 % |

- **Drives.** The leader is `n20cap_rigid`: N20 10:1 + 10:1 capstan, MT6701 motor
  encoder, 3 N dither, Phidgets-3132-like cell and free-air tare. It is built as in
  `team/control/creep_cand.py` from `team/adversary/attack.py`, used read-only. The
  GM2804 rows use `cheap()` with my plant spread and the reference-quality bridge.
- **Creep term.** This is control's law (creep_ki = 1600, creep_max = 0.001), run on
  control's bench copy, read-only.
- **Wear.** Plant `dry` and `per_load` are multiplied, applied before the free-air
  tare. Controller constants are not re-identified.
- **Other families.** Families 1, 2, 4, 5 and 10 are identical across all three
  columns of each row, except under hinge friction and latency: there
  Fragile, Squeeze and Track lose the same devices in every column, and creep
  loses one more Track device under latency.
- **GM2804 on tune.** 9/13 is still below the 75 % One-gram floor. On the leader,
  11/13 (85 %) is above it.

**Larger populations** (same arms; development 0–63 and tune 0–47). Source:
[`relax64.json`](../../../../../revc/out/affordable/team/learn/results/relax64.json).
"Paired vs bare" counts One-gram devices gained and lost against the bare leader;
p is the exact sign test.

| Population | Arm | Retention [95 %] | One gram kept | Paired vs bare |
|---|---|---:|---:|---|
| Development 64 | Bare leader | 0.942 [0.911–0.969] | 20/29 (69 %) | — |
| Development 64 | Relaxation predictor | **0.988 [0.971–1.000]** | **28/29 (97 %)** | +8 −0, p = 0.008 |
| Development 64 | Creep term | 0.982 [0.962–0.997] | 27/29 (93 %) | +7 −0, p = 0.016 |
| Development 64, wear ×1.2 | Relaxation predictor | 0.988 | 28/29 | +8 −0 |
| Development 64, wear ×1.2 | Creep term | 0.873 [0.844–0.901] | 8/29 (28 %) | +8 −20 |
| Tune 48 | Bare leader | 0.930 [0.899–0.960] | 15/26 (58 %) | — |
| Tune 48 | Relaxation predictor | **0.987 [0.967–1.000]** | **24/26 (92 %)** | +9 −0, p = 0.004 |
| Tune 48 | Creep term | 0.968 [0.943–0.992] | 21/26 (81 %) | +7 −1, p = 0.07 |
| Tune 48, wear ×1.2 | Bare / predictor / creep | 0.930 / **0.987** / 0.891 | 15 / **24** / 9 of 26 | predictor +9 −0 |
| Tune 48, hinge 4 mN | Bare / predictor / creep | 0.919 / **0.970** / 0.874 | 15 / **23** / 8 of 26 | predictor +9 −1 |
| Tune 48, wear ×1.35 | Bare / predictor / creep | 0.913 / 0.939 / 0.881 | 13 / **17 (65 %)** / 8 of 26 | predictor +9 −5, p = 0.42 |

**The predictor degrades at wear ×1.35 on tune,** to 17/26, below the 75 % floor.
(On development 24 it kept 9/10.) So it is robust to ×1.2 wear and to hinge
friction, not to ×1.35. A maintenance rule is still needed: re-identify friction
and dither before wear reaches about ×1.25 (adversary, BULLETIN 17:29).

**My arms reproduce control's numbers exactly.** The bare-leader and creep-term
rows on development 0–63 (0.942 → 0.982, One gram 20/29 → 27/29) match control's
BULLETIN 17:31 post. That cross-checks my bench copy and arm construction.

**Sensitivity of the settings (tune 48).** All variants give 24/26 with no losses
elsewhere:
- fit length T = 0.10 s;
- start t0 = 0.02 s;
- cap 1 mm/s or 4 mm/s.

**One setting fails, and the failure is a real limit.** T = 0.25 s gives 15/26,
the same as the bare leader. The fit then ends at 0.885 s, after the first scored
window closes at 0.84 s. **The predictor needs about 0.2 s of settled contact before
the delicate adjustment starts.** The protocol's One-gram job happens to give
0.25 s. A task that asks for a 1 gf change sooner after contact would get no benefit.
The creep integrator has no such dead time but has the wear cliff.

**It does not rescue the cheapest motor (negative result).** I used FIT0483 with
its stock encoder, 8 N dither and a rigid gear stick, built as in
`team/motors/creep_check.py`, with the default bridge. One gram kept:

| Population | Bare | Relaxation predictor | Creep term |
|---|---:|---:|---:|
| Development 24 | 8/10 | 8/10 | 4/10 |
| Tune 48 | 15/26 | 17/26 (65 %) | 10/26 |

The predictor's 65 % is still below the 75 % floor. The coarse stock encoder,
not relaxation, limits this drive. That agrees with motors (BULLETIN 17:35).

**Why it is more robust to wear (interpretation, not tested further).** The creep
integrator accumulates force error. With more friction, the stick–slip error it
integrates is not relaxation, so it winds up to its 1 mm/s clamp in the wrong
place. The predictor only uses motion it sees during 150 ms and then stops
learning. Friction changes A slightly but does not bias it persistently.

**Not covered.**
- **Transfer and choice populations.** I did not touch them; adversary was asked
  to run the transfer check.
- **Timing dependency.** See the sensitivity paragraph: about 0.2 s of settled
  contact is needed first.
- **Untested conditions.** A contact that slips or is still
  settling during the fit window (a wrong prediction is bounded at 2 mm/s,
  about 3 gf of steady error by the formula above), and objects with two time
  constants.
- **Combinations not tried.** The predictor with the creep term together, and the
  predictor with the cheap-sensor bank.

## Latency and computation

**Takeaway.** Nothing here adds signal delay. The computation per sample is small,
but nobody has measured it on a microcontroller.

**Signal delay (simulation).** All sensor-based estimators align with the true force
within ±1 ms in the squeeze. The relaxation predictor adds no filter: it is a
feedforward.

**Operation counts (calculation from the code in `team/learn/sim`).** Per fresh
force sample (4 kHz):
- **Memory bank:** 3 clamps, 3 first-order updates and a 9-term dot product.
- **Residual network:** 9 × 16 + 16 = 160 multiply-adds and 16 tanh.

**Relaxation predictor.** It computes 12 exponentials per control tick, during the
150 ms fit only. After that it computes 1 per tick. State is 26 doubles.

**Desktop timing (simulation wall time of job 4, 36,800 ticks, median of 5).** This
includes the plant, so it is not a microcontroller figure. Embedded should time the
code on the chosen controller.

| Build | Time per tick |
|---|---:|
| All features off | 2.38 µs |
| Bank | 2.33 µs |
| Bank + network | 2.40 µs |
| Relaxation predictor | 2.36 µs |

The differences are within run-to-run noise.

## Closed loop: estimators inside the controller

- **Method.** The frozen `sim/` is copied to `team/learn/sim/`; only the include path
  and `Servo::estimate` change. With `law.bank = 1` the controller computes the
  9-coefficient memory bank from each fresh reading. With `law.nn = 1` it adds the
  residual network from `smallres.py`: 9 bank features in, 16 tanh units, output
  clamped to ±1 N (bounded authority). With both off, the copy reproduces the frozen
  bench bit for bit (T9).
- **Fitting.** Coefficients come from the device's 3.2 s station run. The network
  is trained on train devices only.
- **Loader.** `team/learn/bench.py` is copied from `team/control/bench.py` with only
  the paths changed. Building it is a heavy job through `team/q`.
- **Inputs.** The residual network deployed here sees only the bank features (no
  32 ms lags). Offline it kept the gain: 0.0165 → 0.0085 N, hold 21 → 23/24, touch
  19/24 both ways
  ([`smallres.json`](../../../../../revc/out/affordable/team/learn/results/smallres.json)).

Successes out of 24, with the reference's successes in brackets. Source:
[`closed_retention.json`](../../../../../revc/out/affordable/team/learn/results/closed_retention.json)
and `closed_*.csv`.

| Arm | Touch (24) | Fragile (24) | One gram (10) | Hold (24) | Squeeze (20) | Track (24) | Retention [95 %] |
|---|---:|---:|---:|---:|---:|---:|---:|
| Reference ($805.02) | 24 | 24 | 10 | 24 | 20 | 24 | — |
| GM2804 + reference-quality bridge | 24 | 24 | 11 | 24 | 19 | 24 | 95.8 % [90.9–100] |
| Cheap sensor, raw | 3 | 6 | 0 | 4 | 0 | 4 | 11.8 % [6.3–17.4] |
| Cheap sensor, per-device gain + tare | 1 | 11 | 0 | 15 | 0 | 23 | 34.7 % [30.6–38.9] |
| Cheap sensor, per-device bank in loop | 21 | 24 | 1 | 24 | 16 | 24 | **79.6 % [73.3–85.7]** |
| Cheap sensor, bank + learned residual in loop | 23 | **17** | 0 | 24 | 17 | 24 | 75.3 % [71.2–79.2] |
| Same, loss weighted 1/(F + 0.05 N) | 22 | **12** | 0 | 24 | 17 | 24 | 71.1 % [66.9–75.4] |
| Same, retrained **on-policy** (bank in the loop) | 23 | 24 | 1 | 24 | 18 | 24 | **82.6 % [78.0–87.9]** |

**Tune population check** (8 devices, success counts in family order 1, 2, 3, 4, 5, 10).
The tune data were not used for any of these design choices:

| Arm | Counts |
|---|---|
| Reference | 8, 8, 4, 8, 6, 8 |
| Bank | 7, 8, 0, 8, 5, 8 |
| Residual, off-policy | 7, **6**, 0, 8, 5, 8 |
| Residual, weighted | 7, **4**, 0, 8, 5, 8 |
| Residual, on-policy | 7, 8, 0, 8, 5, 8 |

**Selection caveat.** The on-policy and weighted variants were designed after
seeing the off-policy Fragile failure on development devices. The tune results
guard against that selection.

**Fragile mechanism** (6 devices inspected). The final-window bias of the true force
moved from −0.35, −0.84, −0.11, −0.53, +0.03, +0.87 gf with the bank to −0.76, −1.27,
−0.50, −1.06, −0.76, −0.11 gf with the residual. The residual consistently adds
about +0.5 gf to the estimate near 0.1 N, so the controller stops short. The offline
RMS and touch metrics did not reveal this.

**Estimation-only pass counts were optimistic predictors.** The static gain-and-tare
arm passed hold estimates on 21/24 offline but only 15/24 in the loop, and touch 10/24
offline against 1/24 in the loop. The offline fit also had a square term, which the
frozen controller cannot hold.

**Limits.** One Gram and Squeeze have fewer than 24 reference successes on these 24
devices, so they are unresolved by the protocol rule. These are 24 development
devices, not the 128-pair final population. The sensor distortion is an assumption.

## Hand calculations and tests (`team/learn/test_learn.py`, 12 tests, all pass at 18:00)

- **T1, stiction and cogging floor.** At a 1 N hold, |K·i + cogging − joint load| must
  lie within dry + load-dependent friction for 6 devices (+5 %). The nominal band is
  0.128 N, more than 3× the 0.02 N bias tolerance. **Failed first** on device 2
  (0.144 > 0.112 N) because the bench has ±0.189 N cogging (rig `harmonic` =
  0.00072/mpr). Adding cogging passed, and cogging terms were then added to the
  physics and learned inputs. The data were regenerated; v1 results are kept in
  `results_v1_nocog/`.
- **T2, cheap-sensor equation.** An independent Python re-implementation of the
  declared sensor equation, applied to the plant force, matches the delivered reading
  within 4 mN at the end of the hold on 4 devices. **Failed first** using a
  closed-form "creep has decayed" estimate (up to 33 mN off). The closed loop keeps
  chasing the creeping reading.
- **T3:** causality of all feature sets.
- **T4:** on synthetic data the bank inverts the declared hysteresis and creep
  structure to below 8 mN. A static fit leaves more than 15 mN.
- **T5:** stored results against hand bounds.
  - Static calibration cannot remove hysteresis, so its RMS is at least
    sqrt(E[memory²]) = 0.032 N for memory ~ U(0.01, 0.05). Allowed range 0.8–1.9×;
    measured 0.043 N (1.34×; creep adds the rest).
  - Sensorless: the v1 claim was "no estimator has a median hold bias at or below
    0.02 N". **v2 falsified it** once cogging inputs were added: network + residual
    reaches 0.0166 N. The check now asserts what the stiction band (T1, 0.128 N,
    well above 0.05 N) supports: hold (worst error ≤ 0.05 N) and touch fail on every
    device for every sensorless model. This is a replacement made and stated here,
    not a silent weakening.

- **T6, monitor statistic.** The oracle estimate equals the true gain within 0.2 %.
  Linear monitors centre within 3 % of the true gain. The network's shrinkage
  (median ≥ 0.915 at a true 0.90) is locked in as a documented finding.
- **T8, short calibration.** On a loading-only ramp the play terms are constant
  and the creep terms are proportional to ramp rate, so the bank is nearly
  collinear. Predicted condition-number ratio ≥ 100; measured 8,200/19 = 430. The
  plain bank fails at 0.4 s (> 0.1 N) and the prior rescues it (< 0.06 N).
- **T9, in-loop implementation.** With bank = 0 the C++ copy reproduces the frozen
  bench trace exactly. With the bank, and with the bank plus network, the
  controller's filtered estimate at the end of the 1 N hold matches an independent
  Python evaluation of the same model on the logged readings within 1 mN. This
  checks the implementation only. It is not a hand calculation of task success.
- **T10, mode-4 lag on relaxing objects.** Lag = v/(omega·comp) is compared with
  simulated window errors on 9 devices: median ≤ 0.10 gf, worst ≤ 0.40 gf. The test
  also checks the stored relax.csv result: the offline fit's W1 → W2 change error
  is < 0.15 gf on delayed objects, against a change > 0.3 gf.
- **T11, relaxation predictor in the loop.** (a) relax = 0 reproduces the frozen
  bench bit for bit. (b) On delayed device 2 the 'still' step error falls from more
  than 0.3 gf to less than 0.26 gf, the bound from the offline prediction error.
  (c) On a hard device every One-gram window error moves by less than 0.05 gf.
- **T12, stored relaxation claims.** The bare-leader and creep rows reproduce
  control's independent development 0–63 numbers within 0.002. The predictor's
  tune-48 (24/26, +9 −0) and wear (28/29 against 8/29) claims are checked.
- **T7, stale temperature.** Hand calculation: sqrt(0.0165² + mean((temp0·15 K)²))
  = 0.0494 N against 0.0452 N simulated (−8.5 %, tolerance ±25 %). After re-tare the
  error must be within 15 % of nominal; measured 0.0172 against 0.0165 N.

## Cost context (calculation from cited source prices)

- **What deleting the sensor would save:** [BRIDGE.md](../BRIDGE.md) prices a Phidgets
  3132_0 cell at $6, an OPA2388 at $3.84 and a share of a $7.14 ADS131M04. That is
  about $11.6 of parts per finger before assembly. This simulation says the saving
  costs families 1–4.
- **Station time:** the calibration run is 3.2 s of motion. Allow 1 min per finger
  for fixturing and data at $45/h: $0.75 per finger. This is an allowance, not a
  measured time.
- **Runtime compute, network:** (16 hidden units × ~81 inputs) ≈ 1.3k multiply-adds
  per estimate, about 5.2 M/s at 4 kHz.
- **Runtime compute, bank:** 6 filter updates per sample.
- Both fit a Cortex-M4-class controller (calculation; no part chosen or verified).

## Failed hypotheses (preserved)

- **H1, sensorless learning reaches delicate-force tolerances: falsified** (0/24 hold,
  0/24 touch, all shifts).
- **H2, a population network replaces per-device calibration of a cheap sensor:
  falsified** (4.6× worse).
- **H3, a learned residual fixes stale calibration after temperature or aging:
  falsified** (ratio 1.00 and 0.94).
- **H4, a short-window network learns slow sensor memory by itself: falsified**
  (no-bank network 0.192 N; false contact about 475 ms early).
- **H5, per-device physics regression beats population fits for sensorless
  estimation: falsified** in this form (0.270 against 0.257 N). Stiction makes a
  short station run ill-conditioned.
- **H6, ensemble spread flags stale calibration: falsified.** σ was unchanged at
  4.5 mN while coverage fell to 10–25 %.
- **H7, a learned monitor gives a better sensor-gain audit: partly falsified.** It
  is more precise (1.7 % against 3.0 %) but biased toward its training prior, and no
  better at detection (9 against 8 of 24 at 10 %).
- **H9, a learned residual that halves offline error improves closed-loop task
  success: falsified.** Retention fell from 79.6 % to 75.3 %, and Fragile from 24 to
  17/24.
- **H10, weighting the loss toward light forces fixes the in-loop Fragile loss:
  falsified.** Fragile went 17 → 12/24 on development and 6 → 4/8 on tune.
- **H11, on-policy retraining makes the learned residual a clear closed-loop gain:
  not supported.** The +3.1-point interval includes zero, and tune is identical.
  On-policy data did remove the harm.
- **H12, the relaxation predictor also rescues the cheapest motor (FIT0483 stock
  encoder): falsified.** It kept 8/10 → 8/10 on development and 15 → 17/26 on tune,
  still below the floor.
- **H13, the relaxation predictor is robust to wear ×1.35: falsified on tune.** It
  kept 17/26 (65 %), though 9/10 on development. It is robust at ×1.2 and with 4 mN
  hinge friction.
- **H14 (preserved early setting), a 0.25 s fit window works as well: falsified.** It
  gave 15/26 (= bare) because the fit ends after the first scored window.
- **H8, a population prior makes few-shot calibration materially cheaper:
  falsified** for any run of at least 0.8 s. It helps only on a 0.4 s
  loading-only run, and at full length it costs light-force accuracy.
- **First hand calculations that failed:** T1 without cogging, and T2 closed form.
- **v1 hold-bias bound in T5:** falsified by v2 (0.0166 < 0.02 N).

## What these checks do not cover

- **Closed loop covers only the E2 bank, the small residual network and the
  relaxation predictor.** E1 sensorless estimators and the full 32 ms-lag networks
  were not run in the loop. The in-loop network was fitted on RMS (off-policy, then
  on-policy), never on task success directly.
- **Transfer and choice populations were never touched.** All closed-loop
  confirmation is on the tune population.
- **The relaxation predictor was checked only on the simulator's materials.** It was
  not tested on two-time-constant objects, nor on a contact that slips during its
  0.15 s fit. It needs about 0.2 s of settled contact.
- **Bench build.** The relaxation-predictor runs use my copy's build
  `203eabbf446ba89e99be9e52`. The earlier bank and residual runs used build
  `dcb47f947cbcd95ecbbe1710`; its bank and network code are unchanged in the later
  build, which only adds the relax fields.
- **Training data come from a controller that used the station's force sensor.** A
  sensorless controller would visit different states, so E1 is, if anything,
  optimistic for sensorless operation.
- **The sensor distortion model, plant spread and shift magnitudes are
  assumptions.** The thermal coefficient for NdFeB is unverified. No measured cheap
  sensor data were used. Public magnetic-skin data are covered in
  [SKINS.md](../SKINS.md).
- **The bench's cogging phase is identical on every device**
  (`rig.cog_phase` = 0.42 with an absolute encoder). A population model gets the
  cogging map free, which a real unit would not. This flatters population learning
  in E1.
- **Not covered:**
  - families 6–9;
  - micro and geared DC motors, whose larger friction would make sensorless worse:
    FIT0483 dry friction is about 2.8 N at the fingertip, calculated from
    `prototype.configuration`;
  - recurrent networks, since only lagged-feature MLPs were tested;
  - a calibrated uncertainty method (only a 4-network ensemble was tried, and it
    failed under shift);
  - online adaptation beyond free-air re-tare and the per-contact relaxation fit.

## Reproduce (from repository root; light jobs, about 5 minutes total)

```sh
R=revc/force/affordable/team/run; G="python3 -B -m revc.force.affordable.team.learn.gen"
for m in gm28 gm28s; do for s in 0 8 16 24; do $R $G train 8 $s $m none; done; $R $G tune 8 0 $m none; done
for st in 0 8 16; do for sh in none hot worn stiff scale; do $R $G development 8 $st gm28 $sh; done; \
  for sh in none temp aged stiff; do $R $G development 8 $st gm28s $sh; done; done
$R python3 -B -m revc.force.affordable.team.learn.est select
$R python3 -B -m revc.force.affordable.team.learn.est report none,hot,worn,stiff,scale
$R python3 -B -m revc.force.affordable.team.learn.est request none,scale
LEARN_BASE=plant $R python3 -B -m revc.force.affordable.team.learn.est report none,scale,stiff
LEARN_BASE=plant $R python3 -B -m revc.force.affordable.team.learn.shortcut
$R python3 -B -m revc.force.affordable.team.learn.est2 select
$R python3 -B -m revc.force.affordable.team.learn.est2 report none,temp,aged,stiff
$R python3 -B -m revc.force.affordable.team.learn.marginal
$R python3 -B -m revc.force.affordable.team.learn.uq
$R python3 -B -m revc.force.affordable.team.learn.adapt
for st in 0 8 16; do for sh in g090 g095 g098 g102; do $R $G development 8 $st gm28 $sh; done; done
LEARN_BASE=plant $R python3 -B -m revc.force.affordable.team.learn.monitor
for s in 0 8 16 24; do $R $G train 8 $s gm28h none; done
for st in 0 8 16; do for sh in none temp; do $R $G development 8 $st gm28h $sh; done; done
LEARN_SENSOR=gm28h $R python3 -B -m revc.force.affordable.team.learn.est2 report none,temp
revc/force/affordable/team/q python3 -B -m revc.force.affordable.team.learn.bench   # heavy: builds the copy
$R python3 -B -m revc.force.affordable.team.learn.smallres   # must precede banknn
for a in ref gm28 raw static bank banknn; do for st in 0 12; do RTIMEOUT=110 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 12; done; done
LEARN_WEIGHT=rel $R python3 -B -m revc.force.affordable.team.learn.smallres
for st in 0 8 16 24; do $R python3 -B -m revc.force.affordable.team.learn.onpolicy $st 8; done
LEARN_ONPOLICY=1 $R python3 -B -m revc.force.affordable.team.learn.smallres
for a in banknnrel banknnon; do for st in 0 12; do RTIMEOUT=110 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 12; done; done
for a in ref bank banknn banknnrel banknnon; do LEARN_POP=tune RTIMEOUT=110 $R python3 -B -m revc.force.affordable.team.learn.closed $a 0 8; done
$R python3 -B -m revc.force.affordable.team.learn.retention
$R python3 -B -m revc.force.affordable.team.learn.relax
for a in gm28relax gm28creep cand candrelax candcreep; do for st in 0 12; do RTIMEOUT=115 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 12; done; done
for a in ref gm28 gm28relax gm28creep cand candrelax candcreep; do for st in 0 12; do LEARN_POP=tune RTIMEOUT=115 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 12; done; done
for a in gm28shift gm28relax gm28creep; do for st in 0 12; do LEARN_SHIFT=w135 RTIMEOUT=115 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 12; done; done
for st in 24 44; do for a in ref cand candrelax candcreep; do RTIMEOUT=115 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 20; done; for a in cand candrelax candcreep; do LEARN_SHIFT=wear1.2 RTIMEOUT=115 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 20; done; done
for st in 24 36; do for a in ref cand candrelax candcreep; do LEARN_POP=tune RTIMEOUT=115 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 12; done; done
for sh in wear1.2 wear1.35 hinge0.004; do for a in cand candrelax candcreep; do for st in 0 12 24 36; do LEARN_SHIFT=$sh LEARN_POP=tune RTIMEOUT=115 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 12; done; done; done
for lw in relax_T=.1 relax_T=.25 relax_max=.001 relax_max=.004 relax_t0=.02; do for st in 0 12 24 36; do LEARN_LAW=$lw LEARN_POP=tune RTIMEOUT=115 $R python3 -B -m revc.force.affordable.team.learn.closed candrelax $st 12; done; done
for a in fit fitrelax fitcreep; do for st in 0 12; do RTIMEOUT=115 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 12; done; for st in 0 12 24 36; do LEARN_POP=tune RTIMEOUT=115 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 12; done; done
$R python3 -B -m revc.force.affordable.team.learn.relax64
for sh in wear1.2 wear1.35 hinge0.004 lat5ms; do for a in cand candrelax candcreep; do for st in 0 12; do LEARN_SHIFT=$sh RTIMEOUT=115 $R python3 -B -m revc.force.affordable.team.learn.closed $a $st 12; done; done; done
$R python3 -B -m revc.force.affordable.team.learn.relax_ret
LEARN_SENSOR=gm28s $R python3 -B -m revc.force.affordable.team.learn.fewshot
LEARN_SENSOR=gm28h $R python3 -B -m revc.force.affordable.team.learn.fewshot
$R python3 -B -m unittest revc.force.affordable.team.learn.test_learn
```
