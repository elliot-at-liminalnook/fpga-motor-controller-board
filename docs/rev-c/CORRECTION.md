# A stronger current correction worked only with timely pulses

**Use 0.52 as a provisional heavy-motor tuning for comparison. Keep 0.31 for the slower reference.** The faster tuning brought the largest one-millisecond error in a 50 mA reversal down from 28.5 to 13.8 mA. In a separate test with half the expected inductance and every output one update late, the same 50 mA command eventually produced 49.3 A of torque-producing current. Detect a missed update independently before trusting the faster tuning.

## A modest increase met the proposed target on a clean motor

The gain factor multiplies both parts of the current regulator. The proportional part corrects the present error. The integral part accumulates past errors. The [201 compiled trials](../../revc/evidence/loop-gain.csv) use the same heavy-motor program, 48 V supply, 60 kHz switching and [16 timing positions per clock](PULSE-TIMING.md) except for a separate coarse-timer comparison. All [receiver checks](BISS.md) remain active. The commanded joint reverses from +6 to −6 rad/s over 80 ms. A position sensor updates at 18 kHz and estimates the angle between samples.

| Gain factor | Worst 1 ms error at +50 mA | Root mean square error | Challenges missing any window¹ | Modeled trips with one extra period² |
|---:|---:|---:|---:|---:|
| 0.31 | 28.5 mA | 17.3 mA | 25 | 0 |
| 0.38 | 22.4 mA | 17.6 mA | — | — |
| 0.45 | 17.2 mA | 17.6 mA | 15 | 0 |
| 0.52 | 13.8 mA | 17.8 mA | 12 | 2 |
| 0.60 | 11.6 mA | 18.4 mA | 12 | 2 |
| 0.67 | 14.9 mA | 18.8 mA | — | — |
| 0.75 | 10.9 mA | 19.3 mA | 10 | 3 |

¹ Each tested setting faced 29 separate challenges outside the tuning and coarse-timer sets. Each includes 1,581 overlapping windows. The proposed limit on the absolute mean error is 20 mA plus 0.5% of the absolute request. A dash means the extra trials were skipped.

² Each tested setting faced five steady 50 mA jobs with one additional 50 µs period of delay on every pulse update. A trip is the model's interruption following excess current. None of these results estimates a field failure rate.

At 0.52 both the positive and negative 50 mA reversals met the proposed one-millisecond limit. The same gain with the coarse timer missed 36 windows on the positive test. Finer timing and stronger correction both contributed. Increasing gain beyond 0.52 traded more instantaneous variation and less tolerance of delay for small or inconsistent improvements in the average. The study has no evidence for applying these settings to other motors.

## Sensor accuracy still limits performance

| Separate test at 0.52 | Largest 1 ms error | Misses | What changed |
|---|---:|---:|---|
| Stationary at 50 mA | 2.0 mA | 0 | No motion |
| Reversal at 50 mA | 13.8 mA | 0 | Reference |
| Add bounded noise of one converter count | 17.0 mA | 0 | Independent changes on each sample |
| Add one fixed count to phase U | 40.0 mA | 728 | A persistent error survives averaging |
| Weaken the motor voltage constant by 10% | 24.3 mA | 51 | The speed correction overcompensates |
| Add 0.0004 radian position ripple and 5 µs residual delay | 36.3 mA | 108 | New sample alignment and 16 cycles of error per motor turn |
| Double the reversal speed to ±12 rad/s | 30.8 mA | 6 | Same reversal time |
| Combine assumed errors at 50 mA | 39.5 mA | 236 | Includes gain, timing, angle and motor errors |
| Same combination at 30 A | 188.7 mA | 56 | Proposed allowance is 170 mA |

The [combined case](../../revc/loop_gain.py) increases winding resistance by 30%, reduces inductance by 25% and reduces the voltage constant by 5%. The primary current channels read 0.5% low. Phase U gains a quarter-count offset. All inputs see bounded half-count noise. Timing includes −1 ns of relative skew and ±1 ns variation. The angle model includes the ripple and delay above at a different sampling phase and a starting angle of 111 electrical degrees. These are sensitivity cases. The [measured motor constants and sensor calibration](TRIALS.md) remain missing.

The 60 A reversal at 0.52 had a largest one-millisecond error of 32.3 mA in the nominal model. The calculation imposes the shaft motion. It cannot establish sustained torque, heat rejection or a permissible operating duration. All five tunings tested against bad feedback still accepted the shared half-turn startup error.

## A late command can build up a large current

The [delay experiment](../../revc/evidence/late-pulse.csv) deliberately buffers valid outputs after calculation. Its 100 cases hold a stationary rotor with +50 mA requested. It preserves actual current computation, sensing, switching and the modeled high-current trip. The table uses 8 µH in the plant and a regulator tuned for 16 µH, with gain factor 0.52.

| Extra delay | Peak 50 µs torque-producing current | Largest phase current | Result |
|---|---:|---:|---|
| None | 0.058 A | 0.063 A | Bounded in the test |
| One missed update after 60 ms | 0.058 A | 0.063 A | Bounded in the test |
| Every update one period late from startup | 49.31 A | 72.65 A | Trip in frame 383 |
| Every update one period late after 60 ms | 9.10 A | 72.61 A | Trip in frame 1,423 |
| Same persistent fault with early notification | 0.058 A | 0.063 A | Logic stop in frame 1,201 |

A feedback loop acts on the current it last observed. An old correction can keep pushing in the same direction after the current has crossed the target. In the startup case the error crossed 1 A at frame 292 and 10 A at frame 352. The early-notification case supplies an artificial missed-transfer flag to the compiled input validity check. Hardware must independently establish when a transfer occurred. A separate stop must remain effective if the processor fails.

## The linear calculation identified every trip and nine extra risks

The [independent calculation](../../revc/loop_roots.py) solves the winding and current filter over each sample interval. It keeps the preceding voltage until the next switching boundary and averages the six or seven filtered observations. It adds the regulator's integral state and any extra whole periods of queued voltage. The largest magnitude of the resulting discrete system's eigenvalues measures whether a small disturbance eventually shrinks. A value above one predicts growing oscillation in this idealized linear model.

The [2,268 cases](../../revc/evidence/loop-roots.csv) vary inductance from half to 1.3 times nominal, winding resistance from 0.8 to 1.4 times nominal, gain error up to 2%, sampling schedule, correction and delay. At 0.52 the largest value across 108 on-time cases was 0.898. One extra period put 19 cases above one. At 0.75 even one on-time case exceeded one. The [independent tests](../../revc/test/test_loop_gain.py) compare the closed-form winding solution with the exponential of the continuous system matrix.

Compare the 75 switch simulations with continuous delay from startup, including on-time controls. All 45 linearly stable cases stayed bounded. Of the 30 predicted to grow, 21 tripped and nine stayed bounded during 160 ms. Those nine had factors of growth per update between 1.005 and 1.044. The real-valued linear model drops quantization, dead time, switch nonlinearities, saturation and startup history. The switching model includes several mechanisms that can interrupt small oscillations. Its finite observation time also limits the comparison. Use the discrepancy to motivate testing around the boundary. Neither model proves stability over arbitrary trajectories.

## Reproduce the gain and delay comparisons

Run the [pulse timing checks](PULSE-TIMING.md), then these commands in order. Their manifests pin the [gain trials](../../revc/evidence/loop-gain.json), [linear model](../../revc/evidence/loop-roots.json) and [buffered pulse experiment](../../revc/evidence/late-pulse.json).

```sh
python3 -B -m revc.loop_gain
python3 -B -m revc.loop_roots
python3 -B -m revc.late_pulse
```
