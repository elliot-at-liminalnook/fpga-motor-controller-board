# Forty kilohertz is a useful starting point for the heavy joint

**Retain a faster option for low-inductance motors.** In the two-axis simulation at 33.6 V, a 60 A command tripped the nominal phase protection at 20 kHz. At 40 kHz the winding peaked at 62.0 A and both motors kept turning. At 100 kHz ripple fell further, but the bridge ran less efficiently and produced a larger oscillation at six times the electrical rotation rate. These are comparison results. They do not qualify an operating envelope.

## A wider command range exposed an arithmetic defect

The [controller arithmetic](ARITHMETIC.md) now preserves a full phase-current difference. With the old limit still in place, the controller received a 60 A command and delivered 30 A to the current regulator. The motor produced a mean of 30.002 A. The two internal readings are available separately in the [test results](../../revc/evidence/sweep.csv).

Only in generated C experiments, raise the regulator request ceiling to 60 A. Leave every phase protection threshold and the independent stop unchanged. In all nine scenarios with the original narrow subtraction, the pair stopped. The nominal rotating case reached 63.72 A and tripped after 5.15 ms. The corrected version averaged 60.005 A and −60.005 A in the two directions. It also passed the identical stationary test. The digital transform change alone fixed this case.

| Separate challenge, corrected controller | Outcome at 40 kHz |
|---|---|
| 60 A rotating, earliest cutoff | Both stop. A peaks at 56.40 A |
| 55 A rotating, earliest cutoff | Both stop. A peaks at 56.38 A |
| 50 A rotating, earliest cutoff | Continues. A peaks at 51.94 A |
| 60 A held at zero electrical angle, earliest cutoff | Continues. A peaks at 52.79 A |
| 60 A held at 90° electrical, earliest cutoff | Both stop. A peaks at 56.79 A |
| Same 90° hold, nominal cutoff | Continues. A peaks at 60.96 A |
| 60 A rotating, 50.4 V, 8.8 µH, nominal cutoff | Both stop. A peaks at 63.98 A. At 100 kHz it peaks at 61.84 A and continues |
| 60 A rotating, feedback 120 µs late | No stop. A averages 59.82 A and B averages −59.80 A. The fault remains undetected |

The stationary torque test depends on rotor angle because one winding can carry the full requested amplitude. The estimated [trip spread](PLANT.md) can cut off before the desired peak even with a perfect controller. Reducing that spread and ensuring a bounded shutdown delay have priority over any change to a nominal threshold. This experiment does not authorize raising a hardware trip.

## Faster switching reduces one disturbance and increases another

The following cases use the same 48 V source and 30 A demand. The two motors turn in opposite directions at about 12 rad/s at the joint. These numbers show axis A. The sixth harmonic is the amplitude of the 642 Hz component in the current that produces torque. It arises six times per electrical turn as the current changes sign in successive phases. A mechanical resonance near that frequency could make a small component important. Only a mechanical response test can establish the effect on an actual limb.

| Bridge | kHz | Current swing per 50 µs, A | Sixth harmonic, mA | Bridge W | Extra winding W |
|---|---:|---:|---:|---:|---:|
| EPC2361 | 20 | 7.79 | 28 | 2.49 | 0.320 |
| EPC2361 | 40 | 3.93 | 53 | 3.34 | 0.083 |
| EPC2361 | 100 | 1.64 | 139 | 5.91 | 0.027 |
| LMG2100R044 | 40 | 4.00 | 55 | 10.09 | 0.089 |
| Single silicon CSD19532Q5B | 40 | 4.01 | 182 | 14.24 | 0.125 |
| Paired silicon CSD19532Q5B | 20 | 7.85 | 89 | 9.12 | 0.333 |
| Paired silicon CSD19532Q5B | 40 | 3.96 | 179 | 13.48 | 0.111 |

Extra winding loss subtracts the copper loss from the mean currents along and across the rotor magnet. With three balanced phases at 30 A and 39 mΩ, the basic copper loss is already 52.65 W. At 60 A it reaches 210.6 W, even at standstill. Motor heating deserves a separate limit. Switching faster from 40 to 100 kHz adds 2.57 W in the EPC2361 bridge while saving 0.056 W in winding loss here. These numbers omit frequency-dependent winding resistance, magnets, core loss, bearing friction and cooling. The waveforms and spectrum may matter more than the small calculated copper benefit.

The [component loss model](STAGES.md) gave 3.35, 10.09 and 13.72 W at 40 kHz for EPC2361, the integrated device and parallel silicon. This trial gives 3.34, 10.09 and 13.48 W. It integrates switch resistance, reverse flow and capacitance from winding trajectories. It adds estimated overlap from current at the turn-on edge and the same gate and recovery assumptions. The models share device data. This is a consistency check, with no independent physical loss measurement.

## Keeping fractional pulse widths improves smoothness

The [carrier logic](../../revc/rtl/frame_pwm.sv) retains the 36 MHz clock, 900-count command and [20 kHz current update](ROTATION.md). One, two or five pulse cycles fit into the 50 µs control interval. Faster switching reduces the number of distinct pulse widths in each cycle. The logic saves the remainder when dividing the command and adds it to the next cycle. At 100 kHz and 33.6 V the scatter of 50 µs means at zero demand fell from 195 to 21 mA compared with rounding each pulse independently. The 50 mA command produced 49.2 mA mean with a 21 mA standard deviation. The winding still swung by 1.25 A within a control interval.

At 40 kHz and the same voltage, the two 50 mA requests gave +49.10 and −49.29 mA. The positive direction had 24.6 mA scatter. Introducing 100 mA of phase offset and 20 mA simulated noise raised that scatter to 71.2 mA with little effect on the mean over complete turns. A satisfactory mean can conceal poor short-time behavior.

## The test keeps control and component assumptions separate

Run `python3 -B -m revc.frames` to test all 901 demand words on seven carrier configurations. Run `python3 -B -m revc.sweep` for 148 axis cases. See the [inputs and hashes](../../revc/evidence/sweep.json), [controller adaptation](../../revc/drive.py), [feedback loop](../../revc/tools/drive.cpp) and [scoring](../../revc/sweep.py).

- Keep the [pin and sensor fixture](BOUNDARY.md), [wired permission model](PERMISSION.md) and phase comparator from the reference. Retain the full-period filter and motor-angle timing. Calculate gains once per known plant using the [response study](RESPONSE.md). Replace the switching stage in simulation. This does not establish a physical C interface.
- Use a 16 µH, 39 mΩ phase with 1 mΩ of wiring, a 0.5 mΩ shunt, a 7-pole-pair motor and an 8 to 1 gearbox unless stated otherwise. Impose velocity with an ideal dynamometer. Ramp speed in 1.5 ms from 0.5 ms. Start the current ramp after 2 ms and reach the final command in 2.5 ms except for the step case. The artificial acceleration produces a 14.2 A phase peak in the 40 kHz zero-current example. Evaluate motion and reaction to externally forced acceleration separately.
- Analyze the last two full electrical turns after 20 ms, or an equal duration at standstill. A tripped case has no steady score. The model preserves the earliest trip time and maximum phase magnitude over the whole experiment. Quartering the electrical time step changed the 33.6 V, 30 A mean by 0.19 mA and swing by about 7 mA on A. It cannot resolve unmapped transistor parasitics.
- Model matched command delays of 14, 35 or 200 ns for discrete GaN, integrated GaN or silicon. Impose 2, 2 or 7 blank 36 MHz intervals between opposite commands. The modeled gate path rejects conflicts, bypasses the held slow filter and assumes charged, available supplies. The digital carrier reserves roughly 8% at either rail. Startup, mode selection, driver delay mismatch, interference, shoot-through, a stuck input, gate supply refresh and repeated voltage stress still require verification.
- Use this as an experiment in control timing with real digital arithmetic. Simulated supervision, sensors, current, temperature parameters and motor load are not physical evidence. No processor, logic device, board design or switching frequency is committed.
