# A short history removed the observed oscillation at half inductance

**Prefer the 16-sample speed predictor to the rapid two-gain update for the next study.** It retained the same 405 nominal passes out of 576 on new simulations. At 52% inductance, **53 reversals after settling fell to zero**, and eight current excesses fell to zero. The separate startup issue remains. Five light-load cases reversed after settling and the controller still failed below the tested inductance range.

## A pulse can impersonate a change in speed

The [previous observer](MOTION.md) compares voltage, current and an assumed winding model. When the actual inductance is lower, the commanded voltage changes current too quickly. The controller misreads part of that change as rotor motion and adjusts its next voltage in response. The delay in this loop lets a sequence of commands amplify its own errors even at a fixed shaft.

To isolate this path, [one model](../../reve/lab/return_path.py) integrates a single stationary winding exactly under constant voltage per update. It separates the first 65.97% of the update from the rest to match current observation age, then combines consecutive intervals. Time and frequency calculations agree at the digital voltage injection point within 2 × 10⁻¹² in the [transfer checks](../../reve/tests/test_forecast.py). They share the same equations. Neither represents exact switching.

Over the eight nominal winding profiles set to 52% inductance, the fast update's small-error modes grew by factors of 1.13–1.25 per update, near 5.2–5.5 kHz. The slow mode alone was stable. The [individual switching simulations](../../reve/evidence/forecast_check-poles.csv) confirmed growth into a large oscillation. On stationary M83, the scheduled gains gave 14.71 A standard deviation of torque-producing current and a dominant 4.48 kHz component. The new predictor gave 0.0214 A standard deviation. The scalar model cannot give the final frequency of an oscillation that hits a nonlinear bound. In the table, `variable` lists the slow linearization and measured scheduled behavior. `fast` forces the other linearization and its corresponding test.

## Predict without giving every error more authority

The [optimizer](../../reve/lab/inverse.py) fits a finite impulse response, a weighted sum of recent electrical speed samples. The triangle represents motion about 1.84 updates before the center of the next drive interval. Fit amplitude and phase to anticipate that delay over the expected disturbance band. Preserve unit gain at constant speed, penalize noise and cap the gain on a twelve-sided polygon. At 180 frequencies constrain the real part of the ratio

\[
  \frac{1+C P - F D}{1+C P}
\]

above a chosen floor. Here C is the current regulator, P is current observation per volt, D the motion estimate's residual per volt after predicted electrical drops, and F the speed predictor. The denominator describes ordinary current control. Approaching zero in the numerator means a small disturbance can sustain a large signal. The constraint is a sampled design aid. Check the actual discrete poles separately. A stable pole shrinks an error each update.

[Selection rules](FORECAST-TEST.md) · [9,856 trials](../../reve/evidence/forecast-trials.csv.gz) · [Summary](../../reve/evidence/forecast-modes.csv) · [Frozen coefficients](../../reve/evidence/forecast.json). The chosen `focus` design used 16 samples, a 420 Hz fitting scale and a 0.24 projection floor. No unstable example appeared in [64 scalar corners](../../reve/evidence/forecast-risk.csv) among eight machines, 0.50 or 1.4 inductance ratio, winding resistance −22% or +35% and common gain ±1%. The timing offset varied with inductance. The [controller](../../reve/controller/forecast.h) retains the original angle blending and gain scheduling for the phase estimate. Only the final speed correction uses the fixed weights. The filter uses 16 multiply-adds, 64 bytes of state history and 64 bytes of coefficients. Its advantage over the next two methods in the selection set was one success out of 704. Do not infer that 16 is an optimum.

## A good average can still allow reverse torque

Independent challenge devices 2850–2861, all eight motors. Each method completed all 1,728 tests. Count every attempt under the original torque rule. All values below come from the switching simulation with imposed motion.

| Condition | Attempts per control | Slow encoder passes | Original estimate passes | Replacement passes | Replacement reversals after settling / including startup |
|---|---:|---:|---:|---:|---:|
| Nominal, six motions | 576 | 230 | 405 | 405 | 0 / 2 |
| 52% inductance | 96 | 30 | 0 | 53 | 0 / 1 |
| 52%, stationary | 96 | 96 | 0 | 96 | 0 / 0 |
| 50%, resistance −22%, readings +1% | 96 | 31 | 0 | 38 | 0 / 0 |
| 50–64% and varied resistance | 96 | 33 | 4 | 52 | 0 / 0 |
| 130–140% and varied resistance | 96 | 37 | 47 | 47 | 0 / 0 |
| 90 ns gap, skew, varied motor and gains | 96 | 35 | 30 | 36 | 0 / 0 |
| Hot winding and weaker magnets at 60% inductance | 96 | 0 | 0 | 0 | 0 / 0 |
| A tenth of requested current | 96 | 16 | 34 | 37 | 5 / 14 |
| 41.8% inductance | 96 | 30 | 0 | 1 | 9 / 9 |

The [original failed N34 case](../../reve/tests/test_forecast.py) now stays below its exercise ceiling without a reversal. The M83 trial on device 2850 began at 144 rad/s. Its polled encoder estimated 128.46 rad/s on the first active tick. Mean q current was −0.74 A on a +15 A request. The electrical estimator needs prior applied pulses. Require a separate synchronization condition on a moving start. An independent speed and terminal check could supply it. Keep motion disabled without a support and restart policy.

[All changes](../../reve/evidence/forecast_check-stress.csv) · [By motion](../../reve/evidence/forecast_check-motion.csv) · [By motor](../../reve/evidence/forecast_check-motors.csv) · [Held-out rows](../../reve/evidence/forecast_check-trials.csv.gz). These are proposed performance screens only. Stability, phase margin, torque delivery, duty limits and independent cutoff need their own evidence at each operating condition.
