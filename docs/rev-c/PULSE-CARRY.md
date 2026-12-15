# Keep fractions between commands before asking for a faster timer

**Try one saved remainder per phase first.** That change removed 42 average-current misses on 90 ordered examples at 20 kHz. The processor still has to deliver only one width per phase every 50 µs. A second version changes the middle pulse of each group of three. It improved short-term precision on the heavy drive but requires more time-critical transfers and new pulse checks.

## Subtracting one small error on the next command is enough to restore the mean

The [rotation correction](TURN-VOLTAGE.md) asks for widths that seldom land on a whole timer count. For a desired 700.25 counts, independently rounding every command always applies 700. The [new C calculation](../../revc/m4/carry.h) holds onto the difference. Its first four outputs are 700, 701, 700 and 700. Their mean is 700.25.

Use three 60 kHz pulses in each update. For the simpler method repeat one count three times. For the finer method round the requested total for the three pulses. Put any one-count difference on the middle pulse. For example 2,101 counts become 700, 701 and 700. All three retain the 112 to 1,288 allowance out of 1,400. This preserves the 8% minimum width at each end.

| Worst absolute error over each set | Misses on 50 ms mean | 50 ms mean | Any 1 ms mean | Any 50 µs mean |
|---|---:|---:|---:|---:|
| Finger, independent rounding | 10 / 18 | 13.61 mA | 25.28 mA | 25.68 mA |
| Finger, saved remainder | 0 / 18 | 0.010 mA | 0.38 mA | 0.99 mA |
| Finger, vary middle pulse | 0 / 18 | 0.009 mA | 0.10 mA | 0.29 mA |
| Heavy, independent rounding | 32 / 72 | 50.00 mA | 168.14 mA | 225.62 mA |
| Heavy, saved remainder | 0 / 72 | 0.184 mA at rest, 0.506 mA moving | 17.01 mA | 111.97 mA |
| Heavy, vary middle pulse | 0 / 72 | 0.080 mA at rest, 0.290 mA moving | 6.36 mA | 41.37 mA |

Errors in the table refer to torque-producing winding current. Only the 50 ms mean uses the proposed [small-current criteria](TRIALS.md). The shorter windows reveal what that mean conceals. They do not measure the maximum inside a switching cycle. The [group results](../../revc/evidence/pulse-carry-groups.csv) include the time variation of the interval means and five frequency bins from 20 through 100 Hz.

## Test a sequence in time as well as many starting angles

Use the same 37.8 V, 10 to 1 light drive, both heavy reductions and both heavy inductances as the [previous test](SAMPLE-WINDOW.md). Test zero and both signs of 5 or 50 mA. Start at rest at 0°, 15° or 30° electrical angle. For motion, start at 17° and use −2, +2 or +4 rad/s on the finger and −12, +12 or +24 rad/s on the heavy drive. Run 1,600 ordered frames and score the last 1,000. This is a different question from averaging an ideal distribution of starting angles.

For example the [12 to 1, 16 µH heavy model](../../revc/evidence/pulse-carry-sweep.csv) at +12 rad/s and +50 mA gives 22.50 mA with independent rounding, 50.06 mA with the saved remainder and 49.98 mA with the variable middle pulse. The standard deviation of 50 µs averages fell from 54.04 to 13.45 and then 4.38 mA. No current sensor or feedback loop corrected the commands.

The [winding calculation](../../revc/pulse_carry.py) integrates each rectangular voltage analytically. It propagates current from one boundary to the next. In the rotating frame the mean current is the mean applied voltage less generated voltage and the inductive change across the interval, all divided by the complex impedance. At rest the code also uses the three phase voltages and the total change in current over 50 ms. It requires agreement to 1 nA. The [independent regression](../../revc/test/test_pulse_carry.py) splits arbitrary sequences at every physical edge and integrates the instantaneous current within each segment to check means and final current within 10 nA.

## Carrying fractions cannot preserve permission to operate

The [native checks](../../revc/m4/carry_test.c) run 8,192 starting-remainder cases, including both ends of the legal width range. Every reset, lost permission, invalid width, corrupt remainder outside range or unexpected mode clears all three remainders together. A zero return requires a separate gate inhibit. The cleared placeholder fields do not authorize an electrical output.

The fixed-point input has 4,096 steps per count. After any number of authorized requests the sum of requested widths differs from the delivered sum, expressed in average ticks per update, by at most half a count or one sixth for the finer method. This follows by summing the remainder updates. Independent prefix sums check every one of the 288,000 generated sequences. The bound is relative to the supplied fixed-point request. It does not bound peak current, missed writes or changes in rotor angle.

Reusing a changed middle pulse failed the test. Two consecutive identical words cannot reveal a stale transfer. Require independent timing and freshness evidence. The [existing clock monitor](REPEAT.md) and [pulse check](PULSE-CAPTURE.md) cannot receive credit for the new sequence without rechecking every timing path. The simpler method keeps the three writes equal. Both versions still need feedback, physical gate timing, sensor noise, processor execution budget and resets under load tested together.

Run `python3 -B -m revc.pulse_carry`. The [record](../../revc/evidence/pulse-carry.json) includes compiler options, source and trace hashes. The integer calculation runs as isolated native C. The voltage request, applied edges, motor parameters and motion are models. No device code or physical drive was run.
