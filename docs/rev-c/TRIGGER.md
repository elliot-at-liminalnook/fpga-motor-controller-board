# A 24 ns shift changes whether the heavy joint meets its target

**Test the 60 kHz drive with six synchronized current readings.** At a nominal delay of 190 ns, the largest small-command mean error was 5.44 mA across the new motion cases. A 24 ns earlier reading raised it to 27.11 mA. A realistic choice requires the tolerance of the entire sensing path, including the shunt. The 100 kHz option reduced winding peaks but left less computational time.

## A fixed rule chooses the delay before the challenge

Each switching cycle uses a rising and falling timer count. An extremum is the instant that count changes direction. The trial samples each of the five current inputs together twice per cycle, at an equal delay from each extremum. The analog-to-digital converter clock is 42 MHz. Each tick lasts 23.81 ns. The [modeled hold](INLINE.md) makes a well-spaced set of seven samples unreliable at 12 rad/s.

The [224 selection trials](../../revc/evidence/phase-training.csv) use one starting angle of 38 electrical degrees, two positive speeds near 12 and 24 rad/s and requests of zero, ±50 mA and 30 A. For each frequency the [selection rule](../../revc/phase.py) minimizes misses, then worst absolute error at small commands, then at 30 A, then delay. Across [14 timings](../../revc/evidence/phase-choice.csv) it picked 8 ticks after each extremum at 60 kHz and 9 ticks at 100 kHz. A miss is a stop, an out-of-range sensor or a mean error above 20 mA plus 0.5% of request. These are proposed screening criteria.

The [558 challenges](../../revc/evidence/phase-test.csv) change starting angle and velocity. Each row of the main comparison covers the same four requests at rest and near +7.5, −12, +18, −24 and +30 rad/s. The first 200 control updates allow settling. Each moving mean covers one subsequent electrical revolution. The test executes the processor current calculation and a switching plant. The data streams and the independent threshold for a hard trip remain idealized.

| Change from selected timing or input | Misses of 24 at 60 kHz | Worst small-command error | Misses of 24 at 100 kHz | Worst small-command error |
|---|---:|---:|---:|---:|
| Nominal | 0 | 5.44 mA | 0 | 12.53 mA |
| One tick early | 3 | 27.11 mA | 0 | 15.44 mA |
| One tick late | 0 | 16.02 mA | 3 | 26.53 mA |
| Amplifier time constant 20% lower | 1 | 21.39 mA | 6 | 33.17 mA |
| Amplifier time constant 20% higher | 5 | 30.91 mA | 1 | 20.35 mA |
| Held internal state | 0 | 5.44 mA | 0 | 9.95 mA |
| [Noise and magnetic backup](NOISE.md), zero offsets | 0 | 9.83 mA | 0 | 17.59 mA |
| 0.5 nH transfer, no filter | 20 | 476.36 mA | 20 | 652.96 mA |
| 0.5 nH, mathematically matched filter | 0 | 5.44 mA | 0 | 12.53 mA |
| 0.5 nH, filter time constant 20% low | 16 | 142.46 mA | 15 | 123.00 mA |

The [challenge table](../../revc/evidence/phase-challenge.csv) counts cases that stopped as misses. It reports error only where the drive ran within range. With no filter six stopped at 60 kHz and four at 100 kHz. With a 20% filter mismatch, four and three small commands respectively produced current in the wrong direction without a stop. Exact cancellation demonstrates the mathematical model. No component or assembled board has demonstrated that match.

## Evaluate the peak independently from the mean

A further 15 cases per frequency use a 70° start, speeds through 39 rad/s and up to 60 A demand. All 30 means met the screen. Phase peaks reached 63.67 A at 60 kHz and 62.72 A at 100 kHz. Both exceed the provisional 62 A nuisance-trip boundary in the [overload screen](CURRENT.md). The [integration refinement](../../revc/evidence/phase-steps.csv) on 24 pairs held the grades fixed. The largest differences were 3.71 mA in the mean and 0.122 A in peak winding current. A comparator responds to the complete waveform, including the duration above threshold.

The time between the final conversion and next update is about 2,716 processor clocks for six groups or 2,432 for ten, after 13 converter clocks. The [earlier encoder trial](SERVICE.md) used seven groups. These time budgets alone cannot show that the full application meets its deadline.

Run `python3 -B -m revc.phase` to repeat selection and challenge in that order. The [manifest](../../revc/evidence/phase.json) includes the code and raw response hashes. Keep the missed cases when evaluating other sensors.

The [combined processor test](JOINED.md) now executes both paths with those timings. At high speed the held readings affect the 100 kHz case more strongly.
