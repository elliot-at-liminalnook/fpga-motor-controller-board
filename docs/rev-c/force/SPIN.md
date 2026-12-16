# Measure motor angle at the time the current flowed

**Keep the 8:1 test drive for the next comparison. Correct the angle timestamp during motion.** A lower switching rate helped near the voltage ceiling but increased current ripple. Neither change fixed the remaining fingertip errors. [A different motion correction](RINGING.md) looked far better on the free motor and became unstable in contact.

## The motor name is a poor speed guarantee

The [two CubeMars tables and conversion reference](SOURCES.md#magnetic-detents-and-angle-sensing) tell different stories. The older GL30 KV290 table lists 290 revolutions per minute per volt. The current page lists 255. Both list 3,060 rpm at 12 V without load. That quotient is 255. Shaft speed under load also depends on winding resistance, voltage use and losses.

The [eight interpretations](../../../revc/force/evidence/ratings.csv) all use balanced sine current. Here one ampere means the **peak** of a phase sine wave. A star winding with 1.53 Ω measured between two leads contributes 0.765 Ω per phase. The listed motor constant of 0.030721179 N·m per square root watt then implies 0.032909 N·m per peak ampere. The listed 0.038 N·m/A gives the same value to eight decimals if it is a six-step constant. Rotor inertia divided by the squared motor constant predicts 2.564 ms, very close to the listed 2.56 ms. These entries could all come from one calculation.

- Treating 0.038 as the sine peak constant instead would change an open-loop 10 N command by +158 grams-force (gf). Treating the listed 3.73 V per 1,000 rpm as the peak between two leads implies 0.03085 N·m/A and −64 gf. These are competing interpretations. They do not describe production spread.
- The chosen constant predicts 3,016 rpm without losses using the full linear modulation range. Even this is below the stated 3,060. A direct comparison needs the manufacturer's test waveform, winding temperature, current and voltage definitions and motor revision.
- At 0.08 N·m and 1,990 rpm the shaft delivers 16.67 W. The model needs 2.43 A peak, 6.78 W in the windings and at least 11.19 V peak between two leads. The entry “2.13 ADC” is ambiguous. If this meant current from a 12 V source it would leave 2.11 W for other losses. The modeled drive reserves 8% at **each** rail. The listed torque and speed together require more voltage than this reserve permits.

## More reduction trades heat for impact energy

At **10.5 N** and a **35 mm** lever the higher reductions save winding heat. They make the moving rotor resist a change of speed more strongly at the fingertip. Doubling reduction quadruples that apparent mass.

| Reduction | Peak phase current | Winding loss | Speed before clipping | Rotor felt at the tip |
|---|---:|---:|---:|---:|
| 4:1 | 2.79 A | 8.94 W | 1.42 m/s | 31.6 g |
| 6:1 | 1.86 A | 3.97 W | 1.15 m/s | 71.1 g |
| 8:1 | 1.40 A | 2.24 W | 0.94 m/s | 126.4 g |
| 10:1 | 1.12 A | 1.43 W | 0.78 m/s | 197.6 g |
| 12:1 | 0.93 A | 0.99 W | 0.67 m/s | 284.5 g |

The [speed and load sweep](../../../revc/force/evidence/envelope.csv) uses 12 V, 37 mΩ extra per phase, zero field weakening, lossless mechanics and a rigid transmission. The rotating phase voltage must fit inside 84% of bus voltage divided by √3. The two perpendicular terms are winding voltage plus induced voltage and the voltage to rotate current through 165 µH. The [calculation](../../../revc/force/ratings.py) solves their vector magnitude for speed. This excludes iron loss, driver delay, tolerances and load dynamics. The 6 A flag represents the software request cap only.

At 8:1, 11.4 V, 60 K higher copper temperature and an assumed 85% mechanical efficiency, the same endpoint needs 1.64 A and 3.82 W in the windings. The predicted limit drops to 0.78 m/s. None of these speeds is an approach recommendation. The [early contact experiment](RINGING.md#the-first-impact-arrives-with-stored-energy) shows why.

## The faster current channel defeated the calibration

**Use a part-specific timing estimate until an independent reading can check it.** The [previous timing fit](TIMING.md) used changes in commanded voltage while sweeping the sample time. On the faster receivers the waveform barely changes shape with the amplifier delay. Noise and small departures from the assumed waveform can dominate the fitted delay.

The [paired challenge](../../../revc/force/evidence/trigger.csv) uses 24 new simulated axes per receiver, four signed requests per axis and a fixed shaft. Count a pass below one gf of **equivalent motor torque error**. It takes 1.30 mA to produce one gf at the reference lever before losses. The controller uses average current across the winding cycle. The endpoint is mean error after settling. It excludes contact mechanics.

| Current channel | C fit / fixed | Clocked logic fit / fixed | C 95th percentile absolute error, fit / fixed |
|---|---:|---:|---:|
| 15 mΩ, 145 ns | 72 / 92 | 77 / 91 | 2.32 / 1.21 mA |
| 3 mΩ, 145 ns | 56 / 92 | 58 / 90 | 3.09 / 1.26 mA |
| 15 mΩ, unmatched input | 61 / 86 | 66 / 89 | 2.84 / 1.47 mA |
| Deliberately slow 700 ns | 94 / 32 | 94 / 30 | 1.06 / 4.90 mA |

Each column compares two choices out of 96. The fixed trigger always assumes the nominal fast channel. Its failure on the slow variant makes that assumption testable. For the fast matched channels the old confidence check accepted every fit. The [individual records](../../../revc/force/evidence/trigger_sweep.csv) retain actual and estimated pole times. The older fit searches 150–1,750 ns. Its acceptance range starts at 180 ns, above the nominal 145 ns.

In a [12-unit diagnosis](../../../revc/force/evidence/aperture.csv) the fast 15 mΩ channel had a median pole time of 155 ns. The fitted median was 348 ns. Removing the modeled output hold only brought it to 344 ns. Trying pole times from 50 to 250 ns moved the normalized residual by just 0.059 percentage points at the median. Even with no electronic noise or hold, rounding, switching and the fitting model left substantial errors. See the [individual residual curves](../../../revc/force/evidence/aperture_fit.csv). A low residual alone cannot distinguish these settings.

## Rotation and switching need separate fixes

The [moving test](../../../revc/force/spin.py) drives a virtual 100 kg load along a straight line. This deliberately huge inertia holds the speed nearly constant. A balancing external force opposes the nominal motor force. The test omits cogging, contact and dry friction. It retains switched phases, converter noise, dead time, the 15 mΩ channel and two current calculation paths. It measures each 50 µs interval's mean torque-producing current over the final 50 ms of a 60 ms run. Three electrical starting angles share each case.

At 0.9 m/s and 1.4 A the first C run reported current just 0.020 mA low while the motor averaged 16.44 mA low. A 10 kHz angle reading arrives 100 µs late. The six current samples centre 37.5 µs before the update. A new reading needs 62.5 µs of prediction. A repeated one needs 112.5 µs. The controller fits a line through six recent mechanical angles and evaluates it at the current time centre. A separate strobe check rejects missing or unexpected conversions, even with a motionless shaft. The original four-frame jump test also runs on the uncorrected angle.

| At 0.9 m/s and 1.4 A | Median current RMS error | Median electrical angle RMS error | Most held readings | Largest current swing per update |
|---|---:|---:|---:|---:|
| Latest angle, 60 kHz | 16.90 mA | 7.51° | 17.22% | 92 mA |
| Matched angle, 60 kHz | 7.17 mA | 0.031° | 15.82% | 90 mA |
| Matched, no sensor hold | 1.82 mA | 0.031° | 0 | 88 mA |
| Matched, 40 kHz | 1.85 mA | 0.031° | 0 | 130 mA |

RMS means root mean square. The 40 kHz option takes four samples per update. It buys time after a switching transition at the cost of more ripple. Its four-word input was tested only on the C path. The clocked six-word path went from 17.55 to 7.64 mA after matching angle. At 1 m/s all three C variants with physical holds reached the voltage limit. Their errors were 243, 193 and 180 mA respectively. These tests assume a 1 µs output hold after a qualifying transition. The [receiver study](RECEIVER.md) explains its uncertainty.

The [original speed sweep](../../../revc/force/evidence/spin.csv), [matched sweep](../../../revc/force/evidence/alignment.csv) and [reversals](../../../revc/force/evidence/spin_reverse.csv) retain counterexamples, including high angle noise and polarity errors on tiny commands. The angle fit runs outside both current calculators. A simulated delivery flag cannot establish physical freshness. An independently timestamped encoder and simultaneous phase-current record under load would test the timing argument.
