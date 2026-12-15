# A one-count calibration error can imitate a whole small command

**Keep the full sum when learning zero.** With the published x1 or n1 conversion scale, a single reading one count low among 256 can make a stationary zero look like −53.71 mA. Keeping the fraction reduces this example to −0.21 mA. The heavy joint trial asks for changes of 50 mA. A purchased drive deserves the same zero test as a custom one.

## One low reading changes the stored reference

The [published code](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L1087-L1113) collects [256 readings](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L57). It divides each [unsigned sum](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L1455-L1457) by 256 to store a whole converter count. It subtracts that value from [each new reading](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/bldc_servo.cc#L1018-L1029). This is an audit of the December 4 source snapshot. No vendor firmware ran here.

Suppose the first phase reads 2,048 every time except once, when it reads 2,047. The other two phases always read 2,048. The first mean is 2,047.99609375. The stored integer is 2,047. Later, all three read 2,048 at true zero. The first phase now reports one count. At 90° electrical angle and positive output sign, the [torque-producing current](https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/fw/foc.h#L78-L90) is (−2A + B + C) / 3 for phase currents A, B and C. A one-count error on A contributes minus two thirds of a count.

| Stationary trial | mA per count | Integer reference | Fractional reference | Requested change |
|---|---:|---:|---:|---:|
| c1, default gain 20 | 20.14 | −13.43 mA | −0.052 mA | 5 mA |
| x1 or n1, default gain 20 | 80.57 | −53.71 mA | −0.210 mA | 50 mA |
| Custom finger, 3 mΩ | 5.37 | −3.58 mA | −0.014 mA | 5 mA |
| Custom heavy, 0.5 mΩ and 0.66 scaling | 48.83 | −32.55 mA | −0.127 mA | 50 mA |

Both columns use the same 256 samples. The [custom calculation](../../revc/m4/step.c) already supports a fractional reference through its [startup fixture](ZERO.md). The integer column there is a deliberate alternative. The purchased-drive fractional column is a proposed change. The [48 examples](../../revc/evidence/zero-codes-example.csv) also include gain 40 and both signs. Each channel can lose up to 255/256 of a count from truncation alone. Equal losses on all three channels cancel. The largest possible extra projected error is two thirds of 255/256 of one count.

## A reference error persists through averaging

A second test assigns the same synthetic noise law to every reader. Each conversion adds two independent draws, each uniform within ±0.5 count. Their sum has a triangular distribution. At a centered zero the converter returns one count low, correct or one count high with probabilities 1/8, 3/4 and 1/8. Three phases and successive readings are independent in this experiment.

The [calculation](../../revc/zero_codes.py) combines those distributions over all 256 readings, then over the three phases. The middle columns give the root mean square error of the long-run mean across different calibrations. The last column gives the standard deviation from new readings alone over 50 ms at the same true zero. The reference stays fixed during those 50 ms.

| 90° at centered zero | Samples per phase in 50 ms | Integer error | Fractional error | New-reading variation |
|---|---:|---:|---:|---:|
| c1, 30 kHz | 1,500 | 8.21 mA | 0.51 mA | 0.21 mA |
| n1, 20 kHz | 1,000 | 32.85 mA | 2.06 mA | 1.04 mA |
| x1, 15 kHz | 750 | 32.85 mA | 2.06 mA | 1.20 mA |
| Custom finger, seven groups per 50 µs | 7,000 | 2.19 mA | 0.14 mA | 0.026 mA |
| Custom heavy, six groups per 50 µs | 6,000 | 19.91 mA | 1.25 mA | 0.257 mA |

At the default commercial gains, **74.81%** of the calibration distribution exceeds the proposed 2 or 20 mA zero error in this specific example. There is an independent check. Each phase rounds downward by one count with probability about 0.475 when the sum falls below its center. At 90° any unequal choices leave at least one third of a count. For probability p of a low reference, the chance of unequal choices is 1 − p³ − (1 − p)³. This is a property of the synthetic input. Actual noise, common interference, starting offset, temperature and repeated calibrations could give very different results.

## Retaining fractions still needs a measurable signal

With no noise and centered codes, a 5 mA change on the c1 can leave every reading unchanged. Even at gain 40 half a step is 5.035 mA. Repeating the same number cannot reveal the change. The [1,152 cases](../../revc/evidence/zero-codes-trials.csv) include both signs, zero, two angles, four starting offsets, three noise levels and both reference rules. The [interface study](BUYER-INTERFACE.md) gives the cost in voltage and current range of increasing gain.

Use a supported, independently verified zero. Keep the sum of raw readings and subtract it before scaling the new current. For 256 twelve-bit readings, the difference of the new reading times 256 and the sum fits comfortably in a signed 32-bit value. Preserve fault checks and separate hard current limits. Check the effect of reference drift and common errors independently.

This experiment prescribes true balanced currents at rest. It omits switching, finite amplifier response, closed-loop corrections, magnetic bias and mechanical friction. The [feedback test](STILL.md) includes the custom loop. Neither test establishes output force. The [source manifest](../../revc/evidence/zero-codes.json) records the upstream authors, license, hashes and inputs. Run `python3 -B -m revc.zero_codes --local` with the [published sources](../../revc/reference/mjbots/README.md).
