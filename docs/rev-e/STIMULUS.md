# A simple voltage sweep can test the whole converter, with a second check

**Test converter curvature independently from current gain.** A shared station could survey every working code with the motor absent and check the scale at just ±0.6 A or ±6 A. The [prior current-only procedure](INCREMENTS.md) lost accuracy beyond its training range. A solution must also work at larger currents, where a tiny error that repeats every turn can vibrate a joint.

The proposal adds access to the converters and a fixture. It cannot see a bent response in the shunt, amplifier or mounting. Keep the [outside reference](REFERENCE.md), full-path validation, independent shutdown and real wiring checks open.

## Two sweeps can conceal the same error

A capacitor charges quickly at first and slowly near the top. Count the converter outputs below each transition on the way up, and above it on the way down. Divide by the respective durations in samples. Call these times \(u,v\). For a linear capacitor with constant source resistance the same unknown normalized transition \(x\) satisfies

\[
1-x=A\exp(-a u),\qquad x=B\exp(-b v).
\]

We can fit four constants to thousands of observations using the constraint that the right sides sum to one. Small residuals confirm consistency with this model. They cannot establish the absence of a shared error.

**Here is an indistinguishable pair.** Take one ideal system. Transform both the physical voltage and each converter threshold by

\[
 y=\frac{r x}{1+(r-1)x}.
\]

This preserves every noiseless comparison. For the second system use a capacitance, relative to the original, of \(C(y)=r/[r-(r-1)y]\). Increase the charging conductance by the factor \(r\). Leave the discharge conductance unchanged. The derivative of the transformation gives \(C(y)dy/dt=r(1-y)\) on the rising waveform and \(C(y)dy/dt=-y\) on the falling waveform in their respective time units. Both voltages now obey physical charging equations.

- At \(r=1.002\) the two maps differ by up to **2.046 counts**. Independent trapezoidal integration across 2.5–97.5% of the voltage range agreed in elapsed time within 7.1 billionths of one nominal time constant. The [regression](../../reve/tests/test_density.py) checks identical comparator codes.
- Give the fitter a correct midpoint and the same **span** at ±6 A. Apply the wrong curve to three ideal sinusoidal phase currents on a ±100 A input. At 60 A, the torque-producing projection has just 0.016 mA mean error, yet its third harmonic alone reaches **12.72 mA root mean square**. At 20 electrical Hz that is a 60 Hz disturbance above the 10 mA target. The [calculation](../../reve/evidence/voltage-search.json) compares a normalized voltage transfer, before closing the current loop. A second absolute check at a distinct level could disambiguate the pair.
- To see why a second-order error makes a third harmonic, the projection multiplies each phase error by a cosine. For a quadratic distortion this leaves cosine cubed. Its fundamental cancels over three phases while its third harmonic adds.

## Four untrimmed resistors can test additivity

Switch each of four resistors between the two reference levels. If the conductances stay constant the voltage is proportional to the **sum** of whichever conductances are high. The exact resistance of each part can remain unknown. Of the 16 combinations omit both rails. Fit the 14 readings to a constant and four individual weights. Inspect the component that no weighted sum can explain. This overdetermined check can estimate common curvature across the three converters.

The [algorithm](../../reve/controller/ladder.py) projects powers of the observed voltage off the same five columns. It fits a common quadratic correction to the remaining error, then repeats the additive check. It refuses inconsistent polarity, taps, spread and excessive nonlinearity. A common fractional change in branch conductance in the high state produces exactly the transformation above with \(r=G_{high}/G_{low}\). **The station can fool itself again.** Keep a separate check of the divider at several levels.

| Fixture assumption | What needs checking |
|---|---|
| 33, 18, 12 and 8.2 kΩ with independent ±1% errors | These values keep the non-rail levels away from clipping. Check switching, self-heating, humidity and leakage on the assembled fixture. |
| [TI TMUX1134, SCDS412B §6.6](https://www.ti.com/lit/ds/symlink/tmux1134.pdf#page=8) | At 3.3 V, 3.7 Ω typical resistance, 0.13 Ω channel matching and 1.9 Ω flatness motivate a sensitivity case. We assign the entire flatness as a systematic high−low difference and ±0.065 Ω per path. The data sheet test uses 10 mA. The fixture operates differently. |
| [OPA320, SBOS513F](https://www.ti.com/lit/ds/symlink/opa320.pdf#page=7) | Approximate 0.1 count offset, 0.05 count smooth nonlinearity, branch leakage ±0.35 nA and 0.75 count noise. These are modeling choices. Check stability, charge injection, sample settling and the effect of driving multiple inputs. |
| Same 12-bit converter on a spare pin | Program identical timing for the test and current paths. Even a correct converter map can fail to transfer between pins. Check reference noise, source impedance, preceding channel and clock settings. |

[ST ES0430 rev 10 §2.7–2.10](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=17) describes interactions among simultaneous converters, including trigger clock restrictions. For the G474 candidate examine normal conversions with a common synchronous source, identical divide-by-four prescalers and a matching trigger source prescaler. At 168 MHz this gives 42 MHz and 28 converter clocks per sample. Confirm pin assignment, silicon revision, timing and reference routing before relying on it. Certain digital toggles can disturb the reference or an internal amplifier. The affected comparator revisions have a substituted offset specification down to −20 mV. No internal comparator serves as the independent veto here.

## The fitter sees measurements only

1. Generate alternating 34 ms sweeps at 1.5 million samples per second with about 6.8 ms time constant, ±7% common and ±0.8% separate rate variation. Numerically integrate the charging law. A sweep starts at the preceding endpoint. Vary both asymptotes and sample phase. Retain a histogram per direction on each channel.
2. In [the fitter](../../reve/controller/density.py), use only the middle 90% of thresholds. Estimate the rates from nominal levels, then refine both simultaneously. Weight each direction by its local timing sensitivity. Normalize offset and slope, smooth code centers and limit the slope of the correction. The sweep consistency screen requires <0.6 count root mean square disagreement.
3. Observe 8,192 simultaneous samples at each of 14 divider levels. Apply the additive constraint. Require <0.15 count residual root mean square. Check both correction magnitude and slope again when building the table.
4. Use [independent reference readings](REFERENCE.md) at four stationary test points. Simulate opposite current polarities on two paths, U with V then U with W. The assumed common scale error is uniform within ±0.15%. Add a constant reference offset up to 1 µV across 15 mΩ and per-reading tracking variation ±20 parts per million. Compare both estimates of U and the inactive channel. Renew zero only after a witnessed, supported, inhibited stop.
5. Load three signed 4,096-entry corrections, 24 KiB total. Cost the acquisition at 16 pairs of sweeps, 14 waits of 4 ms and four waits of 10 ms, 49,152 total readings per channel for scale and 16,384 for zero. With divider readings this totals **1.304 s**. Fixture changes, instrument startup, reference settling beyond these assumed waits, transport, fitting, heating and external validation are additional. No circuit for applying the reference current has been qualified.

## The separate divider earned its time in selection

The [frozen comparison](VOLTAGE-TEST.md) tried [144 procedures](../../reve/evidence/voltage-search.csv). On 18 simulated H devices at 25 °C, each with a constant and a variable capacitor, the joint time fit without a divider missed 18 of 252 current-level screens at 16 cycles, two counts of smoothing and one reference amplitude. The selected shared quadratic correction missed zero and used at most **68.4%** of the allowance. Independent quadratic corrections used 68.7%. The extra divider step cost 132.46 ms in the model.

The simple rising and averaged fits failed the consistency check on all 36 setups each under those same conditions. Their initial regressions assume nominal voltage endpoints while the source can miss either rail by up to 0.5%. That makes the timing slopes inconsistent. This comparison rejects these particular estimators. A separately characterized source could support a better single-sweep fit.

The selection screen uses expected observations under additive noise at 180 electrical angles. Check the worst angular error and the root sum of the first five harmonics at a 20 Hz electrical fundamental. It omits switching, timing and angular acceleration. See [winding feedback and adversarial tests](VOLTAGE.md) for independent checks.

## Sources and scope

[Exponential histogram testing by Michaeli and colleagues](https://www.imeko.info/publications/iwadc-2008/IMEKO-IWADC-2008-074.pdf), [Wu and colleagues](https://ietresearch.onlinelibrary.wiley.com/doi/10.1049/el.2020.0180), [Jin and colleagues on stimulus error](https://class.ece.iastate.edu/vlsi2/docs/Linked%20Publications/2005-06-LJ-ITOIAM.pdf) and [Analog Devices on histogram interpretation](https://www.analog.com/en/resources/technical-articles/histogram-testing-determines-dnl-and-inl-errors.html) inform the experiment. The transformed pair, fixture hypothesis, estimator and outcomes above are project calculations. See the [sources and coverage gaps](../../reve/evidence/voltage-sources.json).
