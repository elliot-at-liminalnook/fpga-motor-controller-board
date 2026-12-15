# Correcting for rotor motion helps the heavy joint but leaves stationary errors

**Keep the short voltage correction for a feedback trial.** It reduced missed mean-current targets from 58 to zero in 108 moving heavy examples with whole timer counts. The same correction did nothing at rest. On the custom drive a stationary 50 mA prescription still collapsed to zero. The test supplies ideal voltages to a linear winding without closing the control loop.

## Pulse rounding can dominate a gentle request

The [whole-interval test](SAMPLE-WINDOW.md) exposed two errors. A reader can misinterpret current. Independently, a voltage held still during rotation can produce the wrong current. This experiment addresses the second error. Ask for +50 mA on the 12 to 1, 16 µH example at 37.8 V. Average over all starting electrical angles. Use the same heavy winding and harness for the two commercial timing cases.

| Timing model | Motion | Uncorrected, continuous widths | Corrected, continuous widths | Timer alone | Correction with timer |
|---|---|---:|---:|---:|---:|
| x1 | 12 rad/s | 27.50 mA | 50.00 mA | 28.67 mA | 51.14 mA |
| n1 | 12 rad/s | 37.34 mA | 50.00 mA | 35.72 mA | 50.36 mA |
| Custom | 12 rad/s | 35.09 mA | 50.00 mA | 20.57 mA | 33.80 mA |
| x1 | At rest | 50 mA | 50 mA | 96.49 mA | 96.49 mA |
| n1 | At rest | 50 mA | 50 mA | 128.64 mA | 128.64 mA |
| Custom | At rest | 50 mA | 50 mA | 0 mA | 0 mA |

At rest the c1 and custom finger examples also produced zero for a +5 mA prescription. The commanded pulse difference was below one timer count. An integer timer truncating at an even midpoint can instead give an extra step. On the n1 scale the two counts on either side of the midpoint produce a rotating mean voltage of 2/π times one step, even as the command approaches zero. A fixed shaft only experiences its own angle. The table averages many fixed positions for the stationary rows.

The [published clock](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/moteus.cc#L75-L82) and [timer division](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L515-L524) imply 5,666 counts per half cycle on x1, 4,250 on n1 and 2,833 on c1. Use [truncation](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L1287-L1302) for those trials. Use 1,400 counts and the [custom rounding rule](../../revc/m4/step.c) for 60 kHz on a 168 MHz timer. The calculation uses the resulting rates, including 15,001.765 Hz on the x1 example. The models omit floating-point implementation error and loaded settings. The published products have their own feedback loops. No test here establishes their output.

## A short calculation adjusts each pulse using speed

Let θ be electrical rotation per command in radians. Let M be the number of identical switching cycles per command. Set k = θ/(2M). Define sinc(x) as sin(x)/x with value one at zero. For one leg, d is the fraction of each period occupied by the centered pulse. In the custom example this is the low interval and its voltage has the opposite sign. Repeated pulses contribute a rotating voltage proportional to

```text
A(d) = sinc(θ/2) / sinc(k) × sin(kd) / k
```

Only the differences between legs affect a three-wire motor. The [exact inverse](../../revc/turn_voltage.py) adds the same value to all three desired voltages and then inverts the sine. It keeps the longest and shortest widths centered around half a period. A less expensive second-order correction starts with the original centered widths d. Let x = d − 0.5 and r be the largest x of the three phases.

```text
corrected width = d + k²/6 × ((M² − 1)x + d³ − 0.125 − 1.5r²)
```

This rule needs the voltage request and the rotation estimate. It adds no dependence on measured current or magnet strength. The initial voltage prescription in this test still uses the ideal motor parameters. Enforce the allowed width range after correction and rounding. The exact inverse reduces the voltage span by at most 24.77 mV over the [280 operating points](../../revc/evidence/turn-voltage-sweep.csv). All retained more than 1.74 V of room at the chosen supply. That result cannot establish room at minimum battery voltage.

The [grouped comparison](../../revc/evidence/turn-voltage-groups.csv) includes both heavy reductions, two inductances, the finger job, positive and negative small requests, zero, sustained and peak commands. With continuous widths the largest absolute error of the short correction was 0.155 mA. A 5% speed error raised it to 23.07 mA. For whole counts, the 108 small moving heavy comparisons include both directions at 12 rad/s and forward at 24 rad/s. Their worst corrected error was 17.45 mA. The light joint missed nine of 18 moving small-command targets with or without correction.

## Count the timer transitions before using an angular sweep

An initial 1,458-angle grid changed 11 error classifications across the 560 timer cases. Its worst mean differed from the more accurate calculation by 23.59 mA. The [sweep](../../revc/evidence/turn-voltage-sweep.csv) preserves this comparison. The final timer result integrates the actual jumps between counts.

1. Align one phase with the requested voltage vector. Split the turn into intervals where this phase is largest, smallest or between the others. In each interval the correction is a monotone cubic of the initial centered width.
2. Solve for every timer threshold with three Newton steps. Reject a root error over 2 × 10⁻¹⁴ in duty. Between thresholds the width is constant. Integrate its voltage times the cosine of angle using the sine at each endpoint.
3. Cross-check with an [independent angle sum](../../revc/evidence/turn-voltage-mesh.csv) of the pulse voltages. At 524,880 midpoints per half-turn all ten selected results agreed within 0.020 mA. The check allows 0.05 mA, one fortieth of the smaller proposed zero tolerance.

The [tests](../../revc/test/test_turn_voltage.py) cover the zero crossing, both directions, short voltage supply and a guard failure after compensation. They leave the effect of repeated real command sequences, current feedback, gate delays, changing speed and physical transfer open. Reproduce the [calculation](../../revc/evidence/turn-voltage.json) with `python3 -B -m revc.turn_voltage --local` and the [pinned sources](../../revc/reference/mjbots/README.md).
