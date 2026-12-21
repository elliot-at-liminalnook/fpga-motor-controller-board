# A low supply can simplify motor identification

**Try supported service at 12 V where the whole drive and its protection can run there.** Subtracting the programmed switching gap from the applied pulse identified the initial circuit within 5% on 576 of 594 new simulated cases. It refused 18 more. A dedicated timing sensor gave exactly the same counts. At the normal application voltage the sensor recovered 69 additional cases. This could justify three timing inputs on a high-performance drive. Avoid making them mandatory for motor identification alone.

**Keep motion disabled by default.** Both procedures accepted large errors in current or supply scale. A mild saturation example passed the small-signal check yet could overestimate incremental inductance at the test ceiling by at least 24%. A diagnostic proposal cannot authorize current, identify the coupled mechanism or validate the cutoff.

## A low voltage buys more time to measure

At a given current and inductance, a lower voltage can allow a longer pulse. A few tens of nanoseconds of lost voltage then matter less. On an M8325s example, the longest of three pulse commands grew from 1.85 µs at the 37.8 V study voltage to 6.58 µs at 12 V. Voltages, locked test limits and minimum inductances here are explicit experimental assumptions. An unknown motor with no independent limits must remain unpowered.

| Setup | Accepted within 5% | Accepted wrong | Refused a good fit | Refused a bad fit | No fit to assess | Worst among accepted |
|---|---:|---:|---:|---:|---:|---:|
| Normal, use commanded pulse | 456 | 64 | 14 | 6 | 54 | 13.10% |
| Normal, subtract programmed gap | 456 | 0 | 84 | 0 | 54 | 3.89% |
| Normal, subtract two pulse responses | 516 | 7 | 15 | 2 | 54 | 6.26% |
| Normal, also capture fall times | 525 | 0 | 15 | 0 | 54 | 3.03% |
| 12 V, use commanded pulse | 558 | 1 | 18 | 17 | 0 | 5.54% |
| 12 V, subtract programmed gap | 576 | 0 | 18 | 0 | 0 | 3.35% |
| 12 V, subtract two pulse responses | 576 | 0 | 18 | 0 | 0 | 3.85% |
| 12 V, also capture fall times | 576 | 0 | 18 | 0 | 0 | 3.01% |

These are [held-out trials](../../reve/evidence/decay-check.csv). Each row contains 18 new devices crossed with 11 motor profiles and three switching hypotheses. Different rows and profiles reuse the same devices for a fair comparison. They do not measure a real success rate. The 54 early refusals at normal voltage were all the short-inductance MAD hypothesis. Its shortest pulse left insufficient switching time. All seven wrong two-pulse proposals at normal voltage combined M83 with the slower silicon hypothesis. The 18 good fits refused at 12 V were 15 GBM and three MJ cases. Those profiles rely on modeling data with important [catalog uncertainty](MOTORS.md).

At 12 V the programmed gap correction used a median of 8.63 s and at most 19.36 s of modeled test and quiet time. That excludes installation, fixture handling, sensor calibration, processing and verifying a real supported stop. In nominal-comparison cases that ran, the largest simulated phase current was 6.55 A, the largest reaction 0.776 N·m at the motor, and the largest aggregate winding-path input 0.264 J. These maxima came from different cases. Neither restraint through a gearbox nor a supply suitable for taking returned energy is included. At the last observation of a single pulse, current could still be 0.984 A. The next initial condition assumes full decay and a witnessed quiet state, with a separate time allowance.

## The information comes from current after the pulse

Locking a motor holds its inductance axes still. The currents of the three wires add to zero, leaving two independent coordinates. A matrix lets those two directions behave differently. In that plane use total path resistance \(R\), the local inductance matrix \(L\), and decay rate \(G=L^{-1}R\). A current vector evolves under \(L\dot i=v-R i\).

Test a shorter and longer pulse that share their start, normalized by their individual bus observations. After both end, subtract the short response from the long one at the same time since the start. In the ideal model the initial voltage history cancels. For effective end times \(a,b\), comparing after \(t>b\), the remaining current per volt is

\[
 \Delta i(t)=G^{-1}\big[\exp(-G(t-b))-\exp(-G(t-a))\big]L^{-1}v_1.
\]

Here \(v_1\) is the excitation direction per volt. The actual trailing interval depends on the current available to move switch charge. The gap-only variant instead uses one long response to determine absolute scale, with an assumed start after the programmed delay. All methods estimate the decay rate from pulse differences, so even the single-pulse scale methods require several observations.

1. Fit the propagation matrix from consecutive windows. Recover the continuous rate with the two-dimensional matrix logarithm. Average eight consecutive time bins before fitting. Compute the forward response over **every original bin**. A large window represented by its center would add bias. The inner four-sample average is approximated at its center.
2. Propagate each of the three independent excitation experiments back to the first observed bin. The three directions span a plane. Fit the inverse inductance on that plane, then recover resistance with \(R=LG\). Reject nonpassive, poorly excited, nondecaying and conflicting fits.
3. Hold back the intermediate pulse and complementary switching combinations. Compare their predictions to their own sensor records. [The fitter](../../reve/controller/decay.py) checks residuals, current balance, phase order and symmetry. [The independent assessment](../../reve/lab/learn.py) compares each symmetric matrix to the original linearization along **every** direction. Both relative errors must be ≤5%. Where a fit exists retain even refused estimates.
4. In [a separate integration test](../../reve/tests/test_decay.py), the resistance and inductance axes are deliberately misaligned. The estimator recovered both matrices within one part in ten billion in the noiseless case. Deliberately scaling all currents by 0.9 changed both estimates by 1/0.9 with no consistency warning. See also [model convergence](PULSE-MODEL.md).

## Which details the bench actually includes

- [The first protocol](PULSE-TEST.md) required a separate boundary on every measurement. [The numerical budget](../../reve/controller/service.py) presumes a witnessed stationary rotor, independent veto, 2.5 N·m restraint rating, 12 J of excitation, 25 s, 0.35 mrad travel, a 6% supply allowance, per-motor torque and current assumptions and a lower inductance of 55% of the smaller catalog or assumed axis. They are test hypotheses. A short, underestimated saturation or loss of support violates those premises.
- The [input table](../../reve/lab/learn.py) assigns the six ODrive windings, [three model hypotheses](MAGNETICS.md), and two synthetic windings to 24, 37.8 or 42 V, or a separate 12 V service rail. The paired stages are proxies for [EPC2361, CSD19532Q5B and LMG2100R044](../rev-c/STAGES.md). Model 60, 180 and 60 ns gaps. Vary resistance, switching timing, reverse conduction, charge, magnet orientation, copper and harness. Do not infer a verified 12 V startup or driver rating from the voltage comparison.
- Use separate gains from [the 25 °C station](VOLTAGE.md), converter data on the [three different constructions](SHAPE.md), current-path dynamics, quantization and independent noise. The model samples three phases together at 1.5 million groups per second. Start after the longest pulse, release allowance and another 14 µs. Use 64 bins of four readings and a separately measured supply per pulse. Each of six directions uses three widths and up to 32 repetitions. This keeps full records. No real sensor, actuator, station or end-to-end shutdown time has been measured.
- Model a threshold crossing at half the rail, a 2.5 ns delay, ±1 ns static spread, 1 ns random standard deviation and capture at 168 MHz with unknown clock phase. [TI TLV3601 §6.5](https://www.ti.com/lit/ds/symlink/tlv3601.pdf#page=7) motivates the timing hypothesis with a 2.5 ns typical figure at 50 mV overdrive and 4.5 ns listed maximum across temperature. [TLV3501](https://www.ti.com/lit/ds/symlink/tlv3501.pdf#page=6) and [LTC6752](https://www.analog.com/media/en/technical-documentation/data-sheets/6752fc.pdf#page=1) supply alternatives. None may take the raw bridge voltage. A divider, input capacitance, filtering, protection, hysteresis, reference, false edges and return shift need their own timing test. A captured midpoint is an approximation to volt-seconds.
- A [selection grid](../../reve/evidence/decay-search.csv) on devices 1820–1831 at 12 V gave only 7 good timed proposals out of 192 with four repeats and no additional grouping. Averaging eight bins gave 125. Allowing up to 32 repeats gave 188. Preserve [the selection rules](DECAY-TEST.md) and [challenge conditions](DECAY-HOLDOUT.md). The shared current station calibration is fixed for each device and class.

## Retain these reasons to refuse or seek independent evidence

Each [fault comparison](../../reve/evidence/decay-fault.csv) uses 40 fresh device and motor combinations at the lower voltage. Numerical agreement on the original winding is distinct from permission to use it. The following counts refer to captured timing.

| Disturbance | Outcome |
|---|---|
| A phase map swap, stale timing, missing timing, incomplete capture or a single gain 8% low | The fitter issued no proposals on any of those five sets. A timing-free profile has no way to test a missing timing input. |
| All current readings 9% low | 37 proposals. Every one was wrong. The observed current scale directly sets the apparent impedance. |
| All bus readings 8% low | 37 proposals. Every one was wrong. The voltage source needs a check independent of these readings. |
| Inductance only 21% of the smaller nominal scale on each axis | The separate numerical current stop fired on all 40. Peak at the first modeled stop could reach 12.34 A on a 12 A case. The calculation places no real bound on delivered fault current. |
| Shaft moving at 12 rad/s | All 40 exceeded the travel assumption. Eighteen also exceeded the current ceiling. No proposal survived. |
| Strong saturation | All 40 estimates exceeded the matrix error criterion. All 40 were refused. |
| Milder saturation | 37 proposals were accurate at small signal. At the assumed maximum test current the fitted small-signal q-axis value exceeded the differential value by **at least 24.6%** in every accepted case. This uses the lower bound supplied by the measured matrix error and the independently specified nonlinear law. |
| Inconsistent turn-on shift of 70 ns on long pulses only | 36 proposals remained within 5%, though the 95th percentile rose to 4.65%. |

Refining the [integration on 20 challenges](../../reve/evidence/decay-refine.csv) changed no numerical decision. The maximum change in directional error was under 0.003 percentage point. The idealized interlock ends each response independently. Later trials represent separate resets in the simulated bank. It does not verify the delay, braking or freewheeling after a real trip.

**Use independent current and rail references.** Check low-current response before increasing the test stimulus. Preserve the separate overcurrent and motion veto. Require a physical upper bound on inductance variation before extrapolating gains to high torque. A fit alone cannot distinguish winding resistance from wire, shunt or switch resistance.

[By motor](../../reve/evidence/decay-motors.csv) · [By stage](../../reve/evidence/decay-stages.csv) · [All challenge rows](../../reve/evidence/decay-check-trials.csv.gz) · [Fault data](../../reve/evidence/decay-fault-trials.csv.gz) · [Tests](../../reve/tests/test_identification.py) · [Reproduce](../../reve/README.md).
