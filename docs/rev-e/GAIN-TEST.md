# A disturbance inside the bridge must count

**Recheck the fast motion estimate at two different points in the loop.** The [predictor screen](FORECAST.md) changed the voltage sent to the motor and the record used by the controller. A voltage error in the bridge can change the motor alone. Require the [same proposed margin](EVALUATION.md) at both points. These are test projections and never a grant to operate.

## Select dynamics independently of moving-task results

Use a stationary shaft and scalar winding equations in both axes. For each of the eight three-phase profiles include the nominal case and the corners of 0.72–1.25 inductance, 0.78–1.35 winding resistance, ±1% common reading gain and ±0.4 µs effective averaging delay. Hold the extra path at 5 mΩ. These are challenge levels, not universal manufacturing tolerances. Also report outside corners at 52% and 140% inductance. Compare old gains with gains from each inductance separately. Include control without the voltage estimate and filters designed for both injection points.

1. First reject a growing mode. Check the poles independently of any frequency plot. Keep all crossover frequencies, both loop breaks and the least angular distance to the critical point at unit loop gain. A missing crossover is unresolved.
2. At each corner require a margin ≥45°, true current bandwidth ≥1 kHz and step overshoot ≤15%. Use the first −3 dB crossing relative to the steady value for both the one-update physical mean and the end current. Report settling to ±2%. Confirm sensitivity to time resolution. An unfavorable outside case limits the proposed envelope.
3. Rank eligible methods by the count of passing profiles, then by motion tracking on selection devices 3310–3313, across [the same duties](EDGE-TEST.md). Prefer no wrong-direction events and fewer missed decisions. Break ties on upper-tail error, then cost. Freeze choices before attempting the separate challenge.

## Test the actual control program

Carry a baseline with ordinary winding gains. Close the loop with quantization, the three switching stages and independent magnetic model. Change the current command and inject known sinusoidal voltage before and after the record. Estimate the returned signal using both phases of each disturbance. Measure the amplitude of the response and identify runs that clip, reverse, violate current or fail to settle. Try an alternate amplitude. Compare the plant model and emitted command separately. Trust the nonlinear model over a linear prediction for the same motor if the two disagree. Retain the disagreement. No linear phase-margin claim under clipping, coupled motion or changing limits.
