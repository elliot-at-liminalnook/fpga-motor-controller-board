# Time the current reading to the sensor

**The best simulated trigger depends on the sensing circuit.** On the processor model, learning the trigger from commanded motor pulses brought the 95th percentile error in current measurement down from 6.96 to 1.28 mA. At the nominal motor constant, 8 to 1 reduction and 35 mm radius, those errors correspond to **5.34 and 0.98 gram-force (gf)**. Both numbers describe motor effort. Friction, inertia and leverage separate that effort from the actual force on the object.

## Measuring at the centre of a pulse can still give the wrong current

The current climbs and falls even when the rotor is stationary. Read the current twice per 60 kHz cycle, with one reading near the centre of each switch state. The two readings are 8.33 microseconds (µs) apart. A transducer with a 0.8 µs response time retains some earlier current. The two errors do not generally cancel. [The continuous-time calculation](../../../revc/force/clock_phase.py) solves for the periodic current in a resistor and inductor and then for a separate one-pole filter. It neglects switching gaps and stored charge. A second calculation using 9,999 even Fourier harmonics agrees for 30 test combinations to within a nanoampere.

For a 1.2 A load, a 0.8 µs filter pole and the nominal drive, a useful first approximation is 0.77 µs after ideal pulse centre. The logic, driver and blanking add timing shifts. A 1.3 µs pole needs about 1.15 µs before those shifts. The [switched comparison](../../../revc/force/evidence/clock_phase.csv) uses three angles, four current levels and three response times. Triggering exactly one nominal filter time later lowered worst bias from 6.54 to 3.43 mA with processor code. Knowing the actual time constant lowered it to 0.90 mA. The next experiment asks how to learn that constant.

## The pattern in the requested voltage can reveal the delay

With the rotor held stationary, the current regulator changes its pulse widths until the indicated current matches its request. Moving the sampling instant changes which part of the ripple it sees. The regulator then asks for a little more or less voltage. We can use that pattern to estimate the sensor delay.

I gave the software only the trigger delays and the mean pulse requests of the three phases. The [fit](../../../revc/force/clock_calibrate.py) estimates delay, an unknown offset and an unknown scale. It solves for the first zero of the predicted error and rounds the resulting trigger to one clock. The processor uses 42 MHz trigger ticks and the FPGA 36 MHz. The search covers 0.15 to 1.75 µs. I decline fits close to either bound, with unexpected scale, or with residual error above 3% of the voltage pattern's standard deviation. Rejected fits use a fixed timing.

The test uses a simulated fixed shaft, 1.35 A and 90 electrical degrees. It repeats the same 15 trigger settings in reverse order. Each window starts afresh, discards 5 ms and uses the next 15 ms. The model assumes steady resistance within each window. This is a simulation of a proposed calibration, with no mechanical fixture, energized calibration or startup procedure approved.

A single sweep mistakes warming for a change in delay. For the FPGA case at 1.3 µs, a 1% resistance increase during the [forward sweep](../../../revc/force/evidence/clock_warm.csv) gave 1.750 µs and a residual of 62%. Averaging the forward and reverse measurements over the same total resistance change gave 1.305 µs and 0.61%. This cancels a linear trend. Rapid temperature changes, rotor movement and hysteresis need separate challenges.

## A shared error reversed the smallest motor command

The [new challenge](../../../revc/force/evidence/clock_timing.csv) varied resistance, inductance, driver timing, supply, pole capacitance, sensor response, gain, angle and offsets on 24 simulated drives. Each saw 1.3 mA, 0.5 A, 1.4 A and −1.4 A at a new angle. This gives 96 repeated observations per method. The sensor response spans 0.3 to 1.3 µs. The shared offset spans ±5 mA and the first phase has an additional ±0.5 mA error. All timing fits passed the proposed checks. The closest calibration sample was 0.936 µs from a switching edge.

| Method | 95th percentile absolute bias | Cases below the 1 gf equivalent | Wrong direction at 1.3 mA |
|---|---:|---:|---:|
| Processor, reversal | 6.96 mA | 28/96 | 0/24 |
| Processor, fixed delay | 3.14 mA | 71/96 | 0/24 |
| Processor, fitted delay | 1.28 mA | 91/96 | 0/24 |
| Original FPGA inputs, fitted delay | 4.54 mA | 41/96 | 7/24 |
| Centred currents and nearest angle, fitted delay | 1.35 mA | 90/96 | 0/24 |
| Same setting after 20% slower sensing | 2.01 mA | 76/96 | 0/24 |

Bias is the mean indicated torque-producing current minus the mean winding current over the last 20 ms. Wrong direction uses the sign of the actual mean winding current after a positive request. Current is neither a force reading nor proof of rotation. The imposed offset is a challenge near one converter count. Its distribution is unknown. The [clocked comparison](CLOCK.md) explains why the original transform retained a shared error. Keep the unadjusted signals for fault detection.

See the [raw input comparison](OFFSET.md) for separate tests of offset subtraction and angle rounding. The [physical scale and sensing model](RECEIVER.md) then puts those changes through a moving grip.

This model uses simultaneous point samples, a common first-order sensor and bounded random variation before ideal rounding. It omits the input sampling capacitor, separate channel responses, common-mode transients, transfer inductance, motor saliency and changing speed. A physical reference would have to resolve the time average independently. The [heavy-joint timing test](../TRIGGER.md) already showed how the sensing path can defeat a nominal trigger.
