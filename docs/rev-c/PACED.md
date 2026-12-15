# Planned timing changes must reach the encoder reader

**Keep the exact interval check and send the reader the scheduled period in advance.** All 12 tests using the fixed interval stopped a healthy drive when the network first adjusted its clock. The revised reader accepted all 288 undamaged trials. It stopped on all 60 injected timing faults. Fine current control remains unresolved.

## One timing correction can resemble a missing sensor reading

The [clock scheduler](SYNCHRONY.md) can change a 50 µs update by four clocks, or 23.81 ns at 168 MHz. The original [encoder reader](TIMERS.md) divided motion into intervals of exactly 8,400 clocks. That changes which edge belongs to which measurement. A wrong boundary can lose a position change even if subsequent readings look plausible.

The [trial](../../revc/paced.py) changes both the queue boundary and the time check. A prior order selects 8,396, 8,400 or 8,404 clocks through a [code word](../../revc/m4/pacing.h). At least 16 bits separate any two valid words. The emulated processor compares the expected period to the interval between successive encoder reads. It rejects even a one-clock difference. It also checks the order and direction of each position change. Matching corruption of both the prior order and the timer can still escape. Independent timing supervision remains necessary.

The [clock fixture](../../revc/m4/clock_drive.hpp) changes the final switching cycle and the readings preceding the next frame. The first two cycles retain their duration. The test advances electrical and mechanical time, encoder edges, current sampling, the comparison sensor and a separate 77.5 MHz monitor clock. It retains the spacing of the six or seven readings within each control calculation. The scheduled command index advances once per frame. The sensor strobe, physical wiring, counter snapshots and transfer hardware remain modeled. The test checks the received [signed request](REQUEST-REPORT.md). It does not yet compare the measured pulse widths.

## The revised check caught five different timing errors

The [360 runs](../../revc/evidence/paced.csv) cover 302,400 motor updates. Python separately reconstructs the intended network corrections, marker times and command interpolation. Host arithmetic checks the executed Arm instructions. Each of the 48 fixed-period controls reproduced its earlier mean plateau currents, peak and message count at the saved precision. The other healthy trials exercise maximum positive, negative and alternating corrections plus two simulated clocks drifting in opposite directions with varying marker delays.

| Trial | Runs | First error in the reader | First disabled frame |
|---|---:|---:|---:|
| Healthy with revised reader | 288 | None | None |
| Old 8,400-clock expectation | 12 | 3 | 4 |
| One changed bit or missing word | 24 | 245 | 246 |
| Another valid interval | 12 | 245 | 246 |
| One-clock timestamp slip | 12 | 245 | 246 |
| Timer ignored the planned interval | 12 | 245 | 246 |

Frames start at zero. The old test changed interval 2. The ignored order affected interval 244. Both queues stopped accepting new commands after inhibition. The [example rows](../../revc/evidence/paced-example.csv) show the error latch and output state. The smallest motor calculation reserve was 199 clocks with an extra 64 clocks of assumed contention. Scheduling code and peripheral timing remain unmeasured.

## Small commands still show material current error

Two steady windows of 70 updates per run compare the simulated torque-producing current with its signed target. Root mean square error includes bias. The last two columns show the worst small-command error and the largest **increase** against the matching fixed clock across all current levels. The model prescribes shaft speed. The results do not measure torque or contact force.

| Drive | Small request | Worst error | Largest increase |
|---|---:|---:|---:|
| Precision | 5 mA | 2.49 mA | 0.225 mA |
| Arm | 25 mA | 11.93 mA | 1.61 mA |
| Heavy, six shunt samples | 50 mA | 50.66 mA | 6.57 mA |
| Heavy, seven magnetic samples | 50 mA | 47.55 mA | 4.81 mA |

Compare finer pulse resolution next. The monitor's 32-period estimate ranged from 123,948 to 124,052 ticks even at a fixed oscillator ratio. Recheck the width tolerance before relying on that estimate.

Run `python3 -B -m revc.paced` after the request tests. [Provenance](../../revc/evidence/paced.json) includes original and transformed sources, compiled code and input and output hashes. All engineering holds remain.
