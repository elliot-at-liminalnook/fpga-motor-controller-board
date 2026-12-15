# A longer view of slow motion catches a frozen position sooner

**Keep a short motion history alongside an independently calibrated reference.** At 0.4 radians per second (rad/s) a frozen sensor can look like a real change in speed over 50 microseconds (µs). Comparing the distance traveled in two successive 150 µs intervals makes that change easier to distinguish from rounding. A shared calibration error at startup still defeats both checks.

## Limit the change of speed using a physical envelope

Each electrical turn has 65,536 counts. This trial assumes seven electrical turns for every motor turn and eight motor turns per joint turn. The [existing checks](POSITION-GUARD.md) look for bad data, missing frames, large changes of position, changes of more than 64 counts in one interval's travel and disagreement with a second sensor. The [new code](../../revc/m4/curvature.h) leaves those checks and their fault latch in place.

Let D be the unsigned magnitude of the latest change in electrical counts. Compare positions with wraparound so crossing zero at a steady speed has no special effect. In addition to the existing checks, reject either condition.

1. The difference between the last two signed changes exceeds 20 + floor(D / 32) in magnitude.
2. D is at most 64 and the distances traveled in the latest and previous three intervals differ by more than 26 counts. Use signed distance so reversal counts too. This needs seven positions.

These bounds apply to the proposed model. They assume a joint speed up to 50 rad/s, acceleration up to 600 rad/s² and a 50 µs update. The model adds a sinusoidal position error of at most 0.0003 mechanical radians at 16 periods per rotor turn. A fixed angular offset cancels from each comparison. It can still send the motor in the wrong direction.

The [bound calculation](../../revc/curve_bound.py) uses a smooth position including that sinusoid. Its maximum speed is below 1,490 counts per interval and its maximum acceleration is below 3.4 counts per interval squared. Roundoff contributes up to four counts per reading. A 16-bit shaft count can contribute 3.5 electrical counts and a further integer conversion can add half a count. The fixture converts ±0.3 µs of timing error to position with the instantaneous speed at each scheduled observation. After accounting for the sinusoid's slope, the combined position uncertainty is at most 4 + 0.0061 v counts at local maximum speed v.

The difference of the two displacements has coefficients 1, −2 and 1. For spans of m intervals and acceleration bound a, its magnitude is at most m² a + 4 (4 + 0.0061 v). Use the last measured change D to bound v over the 2m intervals. The last true mean speed in magnitude can exceed D by at most twice the per-reading uncertainty. Acceleration adds at most 2m a to reach any speed in the history. Rearranging gives v ≤ (D + 8 + 2m a) / (1 − 0.0122).

For a three-interval comparison and D ≤ 64, first use 3.4 for a. This bounds joint speed over that history to 3.22 rad/s. The sinusoid then contributes less acceleration. Recompute with a bound of 0.95. The [integer sweep](../../revc/evidence/curve-bound.csv) checks all 1,537 accepted magnitudes with exact fractions. The closest single-interval result was 0.469 count below the first rejected integer. Extra interpolation error, impacts, different gearing or a different sensor can invalidate that margin.

## Stopping earlier reduced the unwanted current

The [replay](../../revc/evidence/curve-replay.csv) predicts the first position veto on the original observations. The [processor experiment](../../revc/evidence/curve-guard.csv) runs a new compiled position check and the same compiled current controller. A separate calculation checks every frame. The table uses both sensors, a 48 V supply and a zero effort command during the imposed reversal. At a freeze, the primary alone or both sensors simultaneously reported their last angle. The reverse fault changed the sign of subsequent motion without jumping at the point of failure.

| Disturbance | Original time | New time | Original current | New current |
|---|---:|---:|---:|---:|
| Single freeze at 0.4 rad/s | 900 µs | 100 µs | 922 mA | 42 mA |
| Both freeze at 0.4 rad/s | Missed | 100 µs | 922 mA | 42 mA |
| Reverse at 0.4 rad/s | 500 µs | 50 µs | 1,917 mA | 19 mA |
| Persistent 64-count step | Missed | 50 µs | 1,459 mA | 39 mA |

Time counts 50 µs periods through the decision that disables the next pulse. The current column is the largest magnitude of torque-producing current averaged over one period in the first 5 ms. The simulated shaft keeps moving even when the logic requests a stop. The comparison excludes actual switching delays during shutdown, physical load support and mechanical braking. No torque was measured.

The failure with both sensors half an electrical turn wrong at startup remains. Both readings are consistent. The controller can then send current in the opposite direction to the request. A separate startup polarity check against an independent physical reference remains necessary. Calibration records alone can contain the same mistake on both paths.

## The faster response needs accurate timing

The comparison reruns all 112 enforced trials. Of 56 deliberate failures, the processor caught 47 and missed nine across the different policies. The earlier check caught 42. Only two misses used both checks. Both had a shared initial error. For the half-turn error the mean final current was −14.999 A for a +15 A command. This is half an *electrical* turn, about 25.7° at the motor shaft with seven pole pairs.

Among 56 other trials, 43 completed and 13 stopped. These include intentionally excessive sensor timing and calibration errors. The new check introduced one additional stop at 6 rad/s when the sample time alternated by ±2 µs. It also advanced four other stops in these trials. The rate is specific to the injected cases.

With six groups of current readings, the smallest modeled processor reserve was 1,152 clocks with a 16 µs encoder transfer, 387 clocks with 24 µs and a deficit of 957 clocks with 32 µs. With seven groups the reserves became 612, −45 and −1,389 clocks. The previous seven-group 24 µs case had 31 clocks left. These calculations assume concurrent acquisition, 168 MHz operation and the [earlier contention costs](POSITION-GUARD.md). A real serial decoder adds work. A stop from software still depends on a functioning processor.

## Reproduce the bound and the controller comparison

Run the [original position tests](POSITION-GUARD.md) first. They regenerate the trace whose hash the replay checks. Run the following commands serially from the project root.

```sh
python3 -B -m revc.native curvature
python3 -B -m revc.curve_bound
python3 -B -m revc.curve_guard
```

The [native calculation](../../revc/evidence/curvature-test.json) exercises 1,507,342 frames. The [isolated build](../../revc/curve_guard.py) replaces only the guard call and state in temporary copies. It checks all 358,400 emulated frames against the independent history calculation, tests latch retention and checks the compiled current controller hash against the preceding experiment.
