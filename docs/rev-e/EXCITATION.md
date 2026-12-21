# A hidden voltage error eliminates a promising controller

**Keep the slower prediction as the 20 kHz baseline.** On 48 simulated stationary cases, injecting a test voltage after the controller saved its pulse history revealed a minimum phase margin of 20.69° for the previous predictor and 51.87° for the replacement. Before saving history, both exceeded the 45° target. Testing only the easier disturbance would have qualified the wrong controller.

Phase margin here means the extra phase lag at unit feedback gain before the feedback would reinforce a small disturbance. These are estimates at the bias current of a stationary simulated motor. They do not establish stability during motion, voltage saturation, startup or a sensor fault.

## Inject the disturbance where the hardware can create it

Use the [same tuning](REGULATION.md), [bridge with finite transitions](EDGE.md) and [two separate return models](LOOP.md). The [test adapter](../../reve/lab/signal.cpp) adds rotating voltage through integer width changes without changing the center of a pulse. It can include the extra counts in the observer's command history or hide them. Use the actual counts achieved after clipping in both cases. An unrecorded driver error resembles the second case.

[The experiment](../../reve/lab/excitation.py) applies 45 simultaneous tones from 100 to 9,500 Hz with staggered phases. Each 20 ms pattern repeats six times. Discard the first two, take the average Fourier coefficients over four, and repeat at opposite polarity with matched noise. Half the difference isolates the signed response. The remaining half-sum includes even distortion, quantization and noise. For voltage, divide the negative of the proposed controller voltage by the applied digital perturbation to get the return fraction T. Recover loop gain as T/(1−T). Compare directly in T as well. The transformation is sensitive near T = 1.

Use the same [declared bounds](EVALUATION.md). Count every attempt. The resolution screen requires a bracketed crossing, no active clip from tick 400, no drive trip, current-ceiling excess or sign reversal, and relative spread and half-sum ≤15% on both sides of every crossing. That last threshold is a study choice for detecting weak measurements. The phase result takes the lowest interpolated margin. The bandwidth test uses current excitation, a low-frequency gain above 0.90 and the first −3 dB crossing. Check the full frequency record for additional crossings. The gain sweep preloads a bias. It cannot establish a zero-current result.

## The replacement survives nominal disturbances

| Simulated bias case | Current bandwidth ≥1 kHz | Margin ≥45° before history | Margin ≥45° after history | Minimum resolved margin after history |
|---|---:|---:|---:|---:|
| Previous predictor with angle blend | 36/48 | 48/48 | 0/48 | 20.69° |
| Replacement with angle blend | 42/48 | 48/48 | 48/48 | 51.87° |
| Replacement at 72% inductance, 135% winding resistance and +1% measurement gain | 42/48 | 48/48 | 48/48 | 48.77° |
| Replacement at 52% inductance and 78% winding resistance | 7/8 | 8/8 | 0/8 | 35.98° |
| Replacement with one tenth of nominal bias | 7/8 | 4/8 | 6/8 | 46.91° |

[Full-amplitude results](../../reve/evidence/excite-gains.csv) cover eight machines across six device draws, with separate eight-case probes. For nominal post-history excitation, the replacement's margin differed from the independent linear prediction by at most 0.625°. Halving voltage excitation on the first two devices kept all 16 successes. The previous predictor still passed none of those 16. The nominal bandwidth cases lost six BotWheel trials to voltage saturation. The light-load post-history trial included two reversals. Only the **resolved** cases contribute to the margin column.

## Fast response can still miss the settling test

Only 22/48 nominal replacement cases passed a raw current step. This test excludes torque-shaping adjustments so the desired current is unambiguous. After 20 ms at bias, request an increase of 1 A or 35% of bias, whichever is smaller. After 15 ms, step down by twice that size and hold to 120 ms. For each step, measure progress from the preceding 5 ms mean. Require at most 15% overshoot and the entire remaining step inside ±2% of the change for at least the last 1 ms. Check both the physical 50 µs mean and current at the end of each 50 µs. Instantaneous ripple is a separate measure.

- The same six BotWheel cases clipped. All six M83 cases missed settling. The physical ending current had as much as 20.9 mA standard deviation on the high plateau, comparable with the 20 mA tolerance.
- A 1 ms running mean passed the upward step in all 42 unclipped cases. Smoothing can hide effects that reach the winding. Only the raw comparison counts.
- The shaped profile intentionally changes current with angle to produce the requested torque. Its 9/48 result against the unshaped current step is a diagnostic mismatch. Judge it on torque.

[Rebuild](../../reve/README.md#measure-the-response-through-switching) · [Measured quantities in simulation](../../reve/evidence/excite-meter.csv) · [Steps](../../reve/evidence/excite-steps.csv) · [Fourier coefficients](../../reve/evidence/excite-spectra.csv.gz) · [Trace extracts](../../reve/evidence/excite-trace.csv.gz) · [3,456 runs and source hashes](../../reve/evidence/excite.json). Device identifiers 3380–3385 use the challenge population. Calibration and bridge parameters here remain modeled. All motion is restrained in the fixture.
