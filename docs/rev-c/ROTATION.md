# A full switching cycle restores the direction of a small torque request

**Use a complete switching cycle to estimate average current and keep a separate fast trip.** A short reading at the same instant each cycle made the controller report nearly zero while the simulated motor resisted the motion. At about 12 rad/s, even a +50 mA command produced braking. The new filter restored the requested sign on both motors. Large swings remain inside each cycle. Test their effect on heating and contact before treating the mean as a precision result.

## Sampling at the wrong time concealed the drag

The [motor experiment](../../revc/tools/rotation.cpp) turns two simulated shafts in opposite directions while their actual control logic regulates current. A dynamometer sets the joint speed. The motor and bridge model determines the current. All six signals travel through the [modeled measurement circuit](PLANT.md), simulated one-bit converters and implemented digital filters. The physical model sums current independently of the reported controller reading.

With the original receiver the average reported by the controller on A was zero. The motor averaged −358 mA at zero request and sent 2.22 W back to the ideal source. Moving only the sampling schedule changed the result to +1.064 A and 8.78 W drawn. This sign reversal is evidence that the measurement can confuse the repeating switching waveform with a sustained current. The motor has the same speed in both cases.

| Controller and timing | Mean at zero | Mean at +50 mA | Mean at +30 A | Mean along the magnet at +30 A |
|---|---:|---:|---:|---:|
| Short reading at original time | −357.60 mA | −309.04 mA | 30.032 A | −126 mA |
| Short reading later | +1064.42 mA | +1114.14 mA | 31.514 A | −179 mA |
| Full cycle at original time | −0.02 mA | +49.09 mA | 29.999 A | −476 mA |
| Full cycle later | +0.42 mA | +49.30 mA | 29.998 A | −485 mA |
| Full cycle later with matched rotor angle | +0.24 mA | +49.38 mA | 30.003 A | +70 mA |

The table uses [axis A](../../revc/evidence/rotation.csv), 33.6 V, 16 µH, 39 mΩ per phase plus paths and 1 mΩ of wiring. The shaft runs through an 8 to 1 gear. The motor has seven pole pairs and a torque constant of 0.08 N·m/A. An electrical revolution is one cycle of the magnetic field. This test uses exactly 187 switching cycles per electrical revolution, or 11.999972 rad/s at the joint. After 40 ms of startup it scores four revolutions for low current and three at 30 A. The [case record](../../revc/evidence/rotation.json) gives all conditions, software versions, hashes and flags.

On B the matched receiver gave −49.35 mA for −50 mA. Both requests encode as 48.83 mA in magnitude. The last column shows current that uses capacity and produces no ideal torque in this motor model. Matching the rotor angle to the center of the measured interval recovered most of that error. Current is a proxy for torque here. The drive has no independent load-cell reading.

## The late calculation recovers most of the extra measurement time

The [new receiver](../../revc/rtl/period.sv) uses two 32-sample running sums to reduce quantization noise. It adds 900 consecutive results over a complete switching period. The 18 MHz sample clock and 20 kHz switching frequency come from the same source. Every regularly repeated switching harmonic below the sample rate cancels in this average for a stationary waveform. Motion, switching changes, gain, offset and jitter still affect it. The earlier [short receiver](RECEIVERS.md) continues to check clipping and missing data. The independent phase trip is unchanged.

- A 36 MHz timer counts 1,800 ticks each cycle. In the matched version the controller records rotor angle at tick 667. It closes the current sum at tick 1,632 and stages the result at tick 1,656. Arithmetic begins at tick 1,680 and the next duty update is at tick 1,800.
- The filter weights span delays of 2 through 963 bit intervals. Their center is 482.5 intervals before closing, with one extra bit in transit. The effective current time is near tick 665. The counter already includes a short synchronization delay. The approximate interval from current center to duty update falls from 53.2 µs with full averaging at the original schedule to 31.5 µs at the later schedule. This excludes physical conversion, switching and gate propagation. The average voltage across the following period acts later.
- The [generated variants](../../revc/variants.py) change only software copies. They retain the original arithmetic, command limit, fast checks, interlocks and timing of the transistor pulses. The calculation time and current and angle capture differ. The earlier design stays frozen.
- [Independent convolution](../../revc/test/period.cpp) checks each raw sum and signed conversion using a separate weighted calculation. The [result](../../revc/evidence/period.json) covers 354 comparisons, nine fixed densities and seven failures. A test found an out-of-range reading could look like zero while disabled. The receiver now supplies a clipped diagnostic value and keeps control blocked. A short overload must clear and a complete clean window must pass before the reading becomes valid. A bad interval or a stuck bit remains latched. Recovered feedback alone cannot restart a stopped axis.

## A good mean can still hide substantial ripple

The [final revolutions](../../revc/evidence/rotation-trace.csv) show the largest excursions. At zero request A still averages about 6.03 A peak to peak within one switching period. At 50.4 V with the inductance reduced to 8.8 µH that increases to 12.22 A. These are changes in the torque-producing current, distinct from individual phase peaks. At 30 A and nominal voltage, a variation of 0.90 A amplitude repeats six times per electrical revolution, about 642 Hz. A single number for the mean hides both effects.

The matched receiver removes the bulk of the original mean error at 3, 6 and 12 rad/s and at higher winding resistance. A deliberate 100 mA offset and 0.5% gain error on the first phase of each motor, plus simulated noise on all six phases, leave a 93 mA first harmonic on A at zero request. A complete turn averages away this defect. Test at fixed positions, through both directions, against known current and with temperature variation.

The [score script](../../revc/rotation.py) records 70 axis results across 226 electrical revolutions. Refining the electrical step from two to four subdivisions shifts the mean on A by 0.015 mA in the reference case and 0.068 mA with alignment. The 3 mA numerical regression tolerance covers variations in pulse timing and quantized feedback. It cannot establish instrument accuracy. An ideal supply, rigid drive, modeled converter behavior and deterministic commands exclude real friction, noise, drift, field distortion and supply limits. The proposed 20 mA zero-region target still needs physical evidence and a separate test of low-frequency noise.
