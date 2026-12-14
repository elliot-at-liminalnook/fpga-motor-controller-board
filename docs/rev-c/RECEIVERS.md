# Sensor conversion costs about 11 µs before control starts

**A controller with ideal feedback would miss this delay.** The proposed [receiver](../../revc/rtl/acquisition.sv) filters an 18 MHz one-bit current signal. Its effective sample is 192.5 bit periods old, or 10.694 µs. Capturing the previous bit adds another 0.056 µs. The simulated controller still has to stage the reading, run the calculation and change the switches. The total delay matters for the 16 µH heavy-joint example.

## An independent calculation reproduced the digital filter

Three 128-sample moving sums give a weighting equivalent to convolving three rectangular windows. Each window adds 63.5 periods of average age. The registers between stages add two more periods. The [test](../../revc/test/acquisition.cpp) independently computes all 382 coefficients by counting triples of indices that sum to the requested age. It checks every output against the full history, including reset and the first two stages of startup. See the [test record](../../revc/evidence/acquisition.json).

| Check | Result and limit |
|---|---|
| Random bit sequence | All 30,000 sums agree exactly. All valid signed readings agree, including 1,472 half-way cases rounded to even. |
| Seven constant densities | Zero, both signs of 30 A and 78 A, and saturation at both signs of 80 A. The provisional design rejects magnitude 32,768 on either side. |
| Power-up | Ignore 9,000 bits after reset. Require 384 more bits to fill the filter. This gives 521.33 µs at 18 MHz. A delayed sensor supply still requires an external health check. |
| Invalid stream | A run of 96 equal bits latches a fault. Four tests cover both polarities of missing and clipped streams. A wrong but plausible stream can still pass. The threshold needs testing with real modulator patterns. |
| Rotation | Counted 12,288 transitions each way. Four tests detected illegal jumps and bad index behavior. The trial assumes 1,024 lines, seven pole pairs, known zero and one index pulse exactly one count wide. An unchanging encoder and a stationary shaft can look identical. |

The [pin and scale review](BOUNDARY.md) explains the current sign. With a 500 µΩ shunt, divide the difference between midscale and the filtered count by 20 to get a signed controller word. This ideal conversion excludes offset, current crowding, drift and analog delay. A valid signed word does not certify the current limit.

The receiver is new simulation logic. Verilator executed it. No circuit fabrication, FPGA placement, timing, signal margin or physical encoder qualification follows from these checks. The actual startup position, sensor protocol and calibration are open.
