# Require both current margin and voltage for the requested motion

**The 60 kHz test met the historical 72 A comparison with a 60 A request. It still lost up to 12 A of average effort at low supply voltage.** Ask for a winding model, speed, available bus voltage, duration and return path before offering an operating range. Keep a separate physical shutdown. These are driven simulations under an external motion fixture.

## The earlier independent calculation holds in the exercised case

[Revision C](../rev-c/WINDING-CYCLE.md) predicted a peak of 63.24 A at 60 kHz and 73.20 A at 15 kHz. Use the same synthetic eight-to-one H winding at 42 V, 8.8 µH, 39 mΩ winding plus 5 mΩ path, 24 rad/s joint and 60 A command. [The compiled controller](../../reve/lab/push_axis.hpp) computes three switching periods from each 50 µs update. It uses recovered rotor position and 12 current observations per period. The maximum over silicon S, discrete gallium nitride G and integrated I in the [original grid](../../reve/evidence/push-fixtures.csv) was 63.26 A. The stages use [transition models](EDGE.md). This compares two numerical methods at one rate. It gives no measured switching loss or proof against overvoltage.

All 54 H combinations of three speeds, two inductances, three stages and three durations completed. At 24 rad/s, 8.8 µH, S and 200 ms, the winding used 210.5 W, close to 1.5 × 0.039 × 60² = 210.6 W. Reversing to −30 A for 30 ms returned 12.01 J to the ideal supply. Standing still cost 211.1 W during the high command. Stationary heating can concentrate in one phase. Averaging all three would conceal that risk. The two +50 mA windows across the grid produced +41.2 to +57.4 mA over their final 20 ms.

## The largest difference is the motor

The table uses nominal commercial variants at 24 rad/s, eight-to-one, 60 A. Each row covers four synthetic devices with two stages. Equivalent output uses 90% reduction efficiency. Actual efficiency, saturation and temperature are unknown. None of these requests grants permission to use the motor at that current.

| [Motor](MOTORS.md) | Equivalent output, N·m | Largest phase current, A | Mean winding heat, W |
|---|---:|---:|---:|
| D50 | 12.67–13.90 | 61.40 | 210.7–211.4 |
| D63 | 22.48–24.67 | 61.16 | 210.7–211.4 |
| M83 | 33.89–37.23 | 62.90 | 129.8–130.3 |

M83 comes closest to the original 34.56 N·m estimate. The largest current in the full experiment was 66.66 A with reduced inductance. A stationary rotor can hold a fixed phase below 60 A despite a 60 A rotating-vector request. A torque observer must also handle the measured variation with angle. [Actual motion](LAND.md) introduces another cost from rotor inertia.

## A limit check exposed two different refusals

Of [486 tests](../../reve/evidence/push-groups.csv), 470 completed inside the peak screen. The remaining 16 all rejected a request before applying it. Eight reserved no headroom for 20% torque shaping and eight requested exactly 50 A. Dividing 60 by the controller's single-precision representation of 1.2 yields 49.999996 A. The [setup routine](../../reve/controller/grants.py) limits a whole-milliamp request to 49.999 A when shaping under this ceiling. All eight replacements completed. It never raises the authorized current or retries live motion.

A second problem can pass that check. Lowering H to 25.2 V during the heavy pulse at 24 rad/s gave 47.99–53.29 A. The voltage saturated in 10,220–11,998 of 12,000 switching periods. At 33.6 V H retained 59.85–59.96 A. The controller sees supply changes one cycle later. Changing assumed inductance to 8.8 µH removed one clipped period at 42 V but raised the worst peak from 63.30 to 64.74 A. Ramping by 10 A/ms removed the clipping without that increase.

## Check what the fixture includes

[The protocol](PUSH-TEST.md), [runner](../../reve/lab/push_trials.py) and [receipt](../../reve/evidence/push.json) preserve 3,982,800 control periods. The segment file records current, work, delivered effort and stops. The waveform file samples selected runs and retains every tick near the large transitions. Energy closes to 10 nJ per segment within the terminal model. A second run reproduced the recorded files. An ideal speed source can supply or extract arbitrary mechanical work. Winding, lead and magnetic power do not include all controller losses. The imposed voltage suppresses rises from braking. Check the [passive return path](WITHDRAWAL.md) separately.
