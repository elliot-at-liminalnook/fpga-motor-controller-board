# A shared DC meter missed two large current errors

**Measure signed power entering each protected branch. Treat the result as an additional check on phase current.** A fast reading per motor offers more coverage than a shared reading. At low torque or while holding still, even a perfect power estimate can miss a consequential current error. Retain the [independent phase checks](WITNESS.md), analog cutoff and a separate check of calibration.

## Two motors can hide each other's error

In one simulated heavy drive, a reference error made all five phase measurements on each motor read half the true value. Motor A tried to supply 15 A at 12 rad/s. Motor B tried to brake with −15 A at 18 rad/s. Both reached approximately twice the intended current. The independent current monitor saw the wrong values agree and left both drives active. The two converters had opposing power flows.

| Reading point | Mean physical DC current | Predicted from commands and phase readings | Detection |
|---|---:|---:|---|
| A only | +6.003 A | +2.986 A | 0.447 ms with two 200 µs windows |
| B alone, by subtraction | −5.991 A | −3.011 A | No separate B threshold scored |
| Both before the storage correction | +0.012 A | −0.025 A | Missed with both window lengths |

Means use the last 20 overlapping 1 ms estimates in [H_cancel](../../revc/evidence/phase-power.csv). The dynamometer imposes motion, including the faster returning motor. With 30 A peak sinusoidal phase amplitude, each motor loses about 56.34 W from 1.5 × 30² × 41.73 mΩ. The ideal shaft powers are +230.4 W and −345.6 W. Dividing their sum plus copper loss by 48 V and including two 31.1 mA pole charging estimates gives approximately +9.5 mA at the shared meter. The [regression](../../revc/balance.py) requires the simulated value to agree within 20 mA and separately checks the locked, motoring and braking single-motor results. This tolerance allows for winding ripple and partial charge recovery. Reducing the maximum integration step by four changed the moving and stationary discrepancies by less than 0.25 mA.

## The location and integration time change fault coverage

The [executed controller](COMBINED.md) drives two bridges with 60 kHz switching and 20 kHz updates. The [test fixture](../../revc/tools/balance.cpp) integrates actual current entering each simulated bridge. The prediction multiplies each measured phase current by the fraction of time its upper transistor is commanded on. When both transistor commands are off it approximates the current path from the measured sign. It removes the average of the three readings because these motors have no neutral connection. These calculations are separate from the motor's DC current integration.

| Meter and assumed uncertainty | Gain faults detected with 200 µs windows | With 1 ms windows |
|---|---:|---:|
| A alone after the capacitor | 29 of 38 | 28 of 38 |
| Shared pair after storage | 26 of 38 | 26 of 38 |
| Pair upstream of two uncertain capacitor currents | 5 of 38 | 18 of 38 |

The 38 cases vary scale, pose, motor, speed, current and braking. They include two numerical refinements. The counts describe this chosen test set. No threshold was crossed in the 32 healthy cases or the qualifying intervals before fault injection, even with the meter shifted toward a false alarm. No backup-current check stopped the drive during the deliberately shared faults. These experiments do not estimate the probability of a field failure.

- In H_run, the physical reading was 6.004 A and the estimate was 2.986 A. H_oppose returned 3.589 A while the estimate showed 1.810 A returned. Both discrepancies survived the assumed uncertainties.
- In H_still the gap was 0.620 A at a 15 A request. Reducing the request to 3.75 A at rest left only 0.065 A of discrepancy. The same relative error escaped. Neither small-motion tests nor current near zero can rely on this check.
- The short upstream window contains the largest capacitor uncertainty. A 470 µF capacitor changing by 0.1 V contributes 235 mA over 200 µs or 47 mA over 1 ms. Two such capacitors can conceal a much larger error. Improving voltage timing or moving the sensor changes that result.

## This is a diagnostic proposal with an explicit error budget

Each test compares two consecutive, non-overlapping windows of the same sign. The scorer tries each 50 µs alignment. A positive result must persist even at the least favorable modeled bus measurement. Earliest detection includes alignment to tick 1,680 and excludes reporting and reaction time. The comparison runs alongside the control loop. It has no permission to interrupt this simulation.

The proposed meter has 1% gain uncertainty plus 0.05% of one selected positive current span per motor. The phase-based prediction has a separate allowance of the same form, applied to each estimated contribution before summing. The detector bounds meter error from its observed value. It adds a one-sided allowance of three full pole charges per switching cycle, based on the [trial stage](STAGES.md). The upstream experiment adds the full uncertain capacitor term to both the possible measurement error and the threshold. These are design assumptions. The direct meter would have to integrate switching pulses without clipping or disrupting the local switching loop. The storage trial bounds charge only. A physical meter ahead of local electronics must also account for their loads and filter delay.

Repeat with `python3 -B -m revc.balance`. The [source and measurement record](../../revc/evidence/phase-power.json) contains input hashes. The raw time series is regenerated locally under `revc/out/balance`. Verify meter linearity in both directions, synchronized voltage sampling, switching noise, auxiliary draw, storage, fault independence and response time before relying on these results. This experiment gives no physical short-circuit protection credit.
