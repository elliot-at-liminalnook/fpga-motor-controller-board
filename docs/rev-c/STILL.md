# A joint can reproduce small changes while holding the wrong force

**Keep the shunt as the stationary reference for both current ranges.** A heated magnetic sensor model missed the heavy drive's mean target in 54 of 72 stationary trials. It still reproduced each 50 mA increment to within 3%. A precise change can sit on top of an unwanted constant effort. The [motion comparison](MAGNETIC.md) concealed much of that offset.

## The shaft angle determines how strongly one drifting sensor affects torque

Fix the rotor successively at 0°, 30°, 60°, 90°, 120° and 150° electrical angle. Apply zero and both signs of the small demand. Score the last 50 ms after 13 ms for settling. The [216 trials](../../revc/evidence/still.csv) use the same noise sequence at each angle for both directions so the difference isolates a command change. Each row below combines two groups of 18 cases. The magnetic versions use the [two separately fitted responses](MAGNETIC.md) with seven or twenty samples per update.

| Job and primary measurement | Largest mean error after trim | Largest mean error with modeled heat | Heated misses of 18 | Largest 20–100 Hz fluctuation in either group |
|---|---:|---:|---:|---:|
| Finger, shunt, seven | 0.16 mA | 1.20 mA | 0 | 0.68 mA |
| Heavy, shunt, six | 1.02 mA | 7.88 mA | 0 | 4.82 mA |
| Heavy, magnetic frequency fit, seven | 1.71 mA | 38.96 mA | 15 | 7.21 mA |
| Heavy, magnetic step fit, seven | 2.17 mA | 38.40 mA | 15 | 9.75 mA |
| Heavy, magnetic frequency fit, twenty | 1.19 mA | 40.15 mA | 12 | 4.38 mA |
| Heavy, magnetic step fit, twenty | 1.39 mA | 40.68 mA | 12 | 6.14 mA |

A single phase U error b in the three balanced measurements contributes `−2 b sin(angle) / 3` to the indicated torque-producing current. Near 90° a +60 mA offset therefore makes a drive regulating to zero apply about **+40 mA**. Under motion this error changes sign each half electrical revolution. The largest modeled zero error on the heavy magnetic version was 40.52 mA. The heavy shunt's +12 mA offset predicts roughly +8 mA at the same angle. A zero in a status register alone is weak evidence.

The heated cases use a 60 K change. The [TI sources](datasheet-log.md#a-fast-current-change-can-imitate-extra-winding-current) motivate the offset scenarios. The magnetic trial adds 25 µV/K on U at 25 mV/A and +0.3% gain on all three main channels. The shunt trial uses 100 nV/K on U with 3 mΩ for P or 0.5 mΩ for H, plus a backup offset in the opposite direction. The scenarios do not include worst-case drift on all channels, actual heating, correlated magnetic interference or gain drift of every resistor. No shunt transfer inductance is added here.

The [summary](../../revc/evidence/still-groups.csv) also reports the standard deviation of 50 µs averages. It reaches 45.18 mA in the heavy trials. The 20–100 Hz numbers are root mean square values in five discrete frequency bins with the mean removed. They exclude slower motion and switching ripple. The analysis uses physical model current throughout. A measured load signal is still necessary to infer force through a real gearbox.

## Reject silent zero learning under load

Measure offset change separately from actual winding current. Keep [the supported-zero conditions](ZERO.md), independent sensing and tracking of sensor temperature. This evidence gives a reason to test a slower shunt correction for a moving magnetic drive. A change of feedback source under load could create a torque step. Require matched phase, gain, freshness and a smooth transition before considering it. No such transition is credited here.

Run `python3 -B -m revc.still`. The [record](../../revc/evidence/still.json) identifies the two compiled paths and per-batch output hashes. The tests independently verify sample count, mean and variance, frequency-bin boundaries and conservation of signal energy.
