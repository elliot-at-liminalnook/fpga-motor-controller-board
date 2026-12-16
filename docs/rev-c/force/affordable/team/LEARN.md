# Learning helps a little, calibration helps a lot, and nothing learned replaces a force sensor (Investigator 5, slug `learn`)

**Status: results v3, 17:30 EST 2026-12-16. All results are simulations of the frozen
single-finger C++ bench (`lab.run`) unless labelled calculation, published or source
price. No physical measurement exists. All closed-loop task success figures belong to
other investigators. This report scores force estimates offline against the plant's
true contact force.**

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

**Recommendation for the integrated design.**

- **Required:** keep a priced force sensor in the finger, and budget a per-device
  calibration with a structured memory model.
- **Optional:** a small learned residual, under three conditions. It must sit on top
  of that calibration. It must take no request input. It must be bounded, with a
  fallback to the calibrated estimate.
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

## Hand calculations and tests (`team/learn/test_learn.py`, 8 tests, all pass at 17:30)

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
- **H8, a population prior makes few-shot calibration materially cheaper:
  falsified** for any run of at least 0.8 s. It helps only on a 0.4 s
  loading-only run, and at full length it costs light-force accuracy.
- **First hand calculations that failed:** T1 without cogging, and T2 closed form.
- **v1 hold-bias bound in T5:** falsified by v2 (0.0166 < 0.02 N).

## What these checks do not cover

- **No closed-loop deployment of any learned or bank estimator.** The frozen
  controller accepts only a static gain and tare. Estimation accuracy is necessary
  but not sufficient for task success.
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
  - calibrated uncertainty estimates;
  - online adaptation.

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
LEARN_SENSOR=gm28s $R python3 -B -m revc.force.affordable.team.learn.fewshot
LEARN_SENSOR=gm28h $R python3 -B -m revc.force.affordable.team.learn.fewshot
$R python3 -B -m unittest revc.force.affordable.team.learn.test_learn
```
