# Check the first pulse separately from steady control

**A spinning motor can apply unwanted torque before its normal estimator has enough history.** Fit a two-dimensional voltage vector while the modeled terminals are unloaded. Keep the rotor wire protocol and calibrated field. Hold a separate comparison of ongoing angle correction so it cannot erase a failed start.

## Fit independent motion evidence before asking for power

Assume three simultaneously sampled line differences during the passive interval. Compare ±30 V 16-bit instrumentation with ±60 V 12-bit conversion, each with unknown gain, additive offset, quantization, noise and clock offset. See [the prior assumptions](COAST.md). Fit 6, 12 and 24 samples ending one tick before the first observation. Compare constant speed with constant acceleration. Keep deployed sensing separate from the earlier magnetic setup. Do not supply initial speed, waveform truth, future motion or phase identity from the simulated device.

On selection devices 2900–2907 use both directions, reversal and vibration with the eight machines. Prefer fewer admitted alignment errors then more useful estimates. To count as aligned require ≤3° electrical and ≤0.08 V equivalent speed error at the first active observation. This screening value corresponds to a 0.40 A current change in 50 µs through a 10 µH winding, far too much on some loads. Compare refusals with and without useful estimates and include a direct check of the issued pulses on other devices. Exercise changed direction, scale, missing signals, motion with a frozen encoder and matched faults. Preserve all startup refusals even if calculating a hypothetical outcome under bypass.

## Use the voltage direction during operation

Correct the phase estimate with the voltage left perpendicular to the rotating field. Vary gain, low-speed regularization and encoder weight. Include the previous [16-sample predictor](FORECAST.md) unchanged. For this selection use standard encoder-only startup in every trial. After 20 ms settling prioritize completed and current-eligible trials, fewer trials with reverse torque, more trials meeting the [torque screen](FIELD-TEST.md), then lower 95th percentile error. Keep light commands in those comparisons. Use devices 2910–2917 and all eight motors across six normal motions, a 52% inductance challenge, 60 ns gap, combined stress and light commands. Use independent challenge runs with the chosen filters, including reduced commands, distinct gap and resistance errors. Keep startup performance, light and full commands and every denied alignment separately visible.

No automatic restart. Retain independent support, motion restrictions, direction and joint zero checks, manual permission, electrical and travel interlocks. Even a good alignment fit cannot establish that the motor is free of current, the link can accept its energy or the load can move safely.
