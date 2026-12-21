# Angle resolution alone missed the important timing difference

**Treat the phase, conversion time and noise of the sensor as one choice.** Faster 12-bit data with a one-millisecond difference estimate passed all 896 fresh moving screens. A 14-bit read with 100 µs internal update passed 611. A fitted predictor recovered 234 of those cases on net. Using a more complicated predictor on the fast 12-bit profile lost six successes. Keep those counterexamples.

## Measure what the controller receives

An encoder can return a fresh message about an old measurement. The [automated test](TRACK-TEST.md) uses [commercial interfaces with simulated errors](ANGLE.md). A 20 kHz controller consumes real encoded bytes, local capture times and a [fitted calibration](COAST.md). It gets neither the underlying refresh time nor true motion. Synthetic sensors with slower internal updates repeat their measurement noise along with the position word. All nominal trials cross both the microsecond clock and message counter rollover.

The [C observer](../../reve/controller/track.h) uses a 256-entry, 512-byte correction table plus calibrated phase, direction and delay. It predicts position at the current measurement midpoint and estimates speed for the next pulse. A separate sign changes the order of the physical leads when needed. The [tests](../../reve/tests/test_moving.py) compare all four encoder and winding direction combinations with independent phase and shaft positions. This is still a model of the serial peripherals and caller timing.

We compared position differences over twenty 50 µs samples with two filters. One predicts position from the last position and speed. The other adds acceleration. At each new measurement both correct their predictions using the error. For decay parameter u, previous errors decay with a repeated pole at 1 − u. A larger u tracks abrupt changes faster but imports more noise. [Selection](../../reve/evidence/tracking-table.csv) covered 18,816 trials with eight device IDs, four readers, M83, MJ, GBM and BW, seven motions and 21 parameter choices. Rank by angle passes, availability, typical induced voltage error and worst-trace statistics. Actual injected voltage and torque need the next closed-loop comparison.

## Preserve the held-out losses

The [fresh comparison](../../reve/evidence/predict-summary.csv) added D50, D63, MAD and N34, for eight motors, 16 new IDs, seven movements and 896 traces per reader and method. Device errors remain paired across motors and methods. A 120 ms trace includes a 10 ms warm-up and 110 ms scored interval. At both the effective current angle and the predicted next interval center require ≤3° root mean square and ≤10° maximum electrical angle error. Reported startup peaks exclude the first 19 samples when the observer returns a warm-up code. A warm output does not authorize starting on a moving shaft.

| Simulated channel, reserved transport time | Simple difference | Selected observer and u | Selected successes | Median upcoming angle error | Worst upcoming angle error |
|---|---:|---|---:|---:|---:|
| AS5047-like core, 8 µs | 887 | acceleration 0.125 | 896 | 0.652° | 8.59° |
| OA-like extended, 35 µs | 896 | speed 0.2 | 896 | 0.611° | 9.15° |
| Polled 14 bit, 19 µs | 611 | acceleration 0.125 | 845 | 0.654° | 9.85° |
| Faster 12 bit, 19 µs | 896 | acceleration 0.09 | 890 | 0.437° | 11.22° |

The median is over trace-level root mean square errors. These profiles have different assumed latencies, noise, distortion and timing. The 14-bit predictor failed the root mean square test even with all its peak errors below 10°. [D50](../../reve/evidence/predict-motor.csv) alone accounts for 28 of the 51 misses. The idealized serial budget does not qualify any physical link.

Test speeds in rad/s were 144 for M83, 475 for D50, 320 for D63, 450 for MJ, 26 for GBM, 240 for N34, 11 for BW and 135 for MAD. The exercise includes rest, ±speed, an 11 Hz reversal, an imposed 85% slowdown with 0.75 ms time scale, 417 Hz vibration around 10% speed and 0.37 rad/s creep. These are imposed kinematics. Achievable acceleration depends on inertia, braking energy and winding torque. Repeated movement of a joint changes neither the independent direction nor the zero requirement.

## A valid frozen reply still looks like rest

The [3,584 M83 stress trials](../../reve/evidence/predict-fault.csv) preserve 14 variants per reader across four movements. Corrupt single bits, lost sequence numbers, wrong ports and replies after the reserved deadline stopped processing on that frame. Every repeated frozen input still looked valid. All 192 moving frozen traces missed the angle target, with errors approaching 180°. The remaining 64 frozen traces at rest cannot demonstrate freshness.

Shorting all data bits low tripped this sample, in part because the step to zero was large. A valid zero at or near rest still exists on the AS format. A 0.035 rad mechanical shift after the midpoint produced 256/256 bad traces without a rejection. Distinguish an integrity check, a motion consistency test and a physically independent witness. Require the latter for safety-critical support. No fault response in this observer alone establishes a safe stop.

[Reproduction](../../reve/README.md) · [Selection](../../reve/evidence/tracking.json) · [Independent motions](../../reve/evidence/predict-paths.csv) · [Fault summary](../../reve/evidence/predict-fault.csv)
