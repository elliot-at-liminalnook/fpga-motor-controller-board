# A voltage warning caught frozen wheels and wrongly stopped stationary ones

**Reject the warning as an automatic permission check.** The signal helped identify shared motion faults. A real stationary load can generate the same warning. Losing the signal together with the primary position readings bypassed the warning in all 24 attempts.

[Prior failure](WHEEL-CLOSED.md) · [Fixed comparison](MOVEMENT-TEST.md) · [Selection](../../reve/evidence/wheel_check_selection-ranking.csv) · [Confirmation](../../reve/evidence/wheel_check_confirmation-cases.csv.gz) · [Firmware routine](../../reve/controller/rolling.h)

## Hot windings can look like wheel motion

When a motor turns, its magnets generate voltage. The observer estimates this voltage by subtracting estimated resistive and inductive drops from estimated applied voltage. Wiring, winding temperature, switching edges and current conversion all matter. A stationary motor drawing 2.7 A through an extra 0.192 Ω needs 0.518 V more. Misread as generated voltage on the [BW wheel](MOTORS.md), that suggests 0.82 rad/s at the shaft. At 15 pole pairs this gives 0.00061 electrical radians in one 50 µs frame, four times the selected per-frame allowance. That calculation assumes ideal torque alignment and a torque constant of 0.951 N m/A.

The [test program](../../reve/lab/movement.py) uses the actual controller's voltage-derived angle increment. It accumulates excess above 0.00015 radians per sample in each direction separately. Each new count resets the sums. The first sum past 0.14 rad requests removal at the next frame. Among 252 candidates on 128 selection cases this version had no early warnings and led the first 90° error by at least 33.95 ms in all 64 shared freezes. The longest alert latency was 28.2 ms.

## Count the false trips as failures

The follow-up fed the fixed choice back into the running controller and compared every recorded sample before cutoff with the run without the new veto. All 416 prefixes matched exactly.

| Confirmation case | Attempts | Result |
|---|---:|---|
| Free balancing, healthy | 120 | 118 completed. Two hot runs withdrew at 5.85 and 6.30 ms |
| Fixed shaft, 2.7 A request after 10 ms | 32 | 12 of 16 ordinary and all 16 with 28% added resistance falsely withdrew |
| One failed path | 48 | All stopped. The added warning led 23 of 24 counter faults. Primary checks caught all Hall-only faults |
| Both switching position inputs held, voltage observer still working | 192 | 190 warnings after onset and before the 90° error. The two other hot runs had already withdrawn |
| Also zero the increment into the warning | 24 | All 24 reached wrong-sign torque past 90°. The separate tilt limit intervened later |

The two false starts recur in the corresponding hot fault runs. This accounts for 32 premature alarms across 416 attempts. The 26 uncredited hazardous attempts include the two early withdrawals. In slow movement one useful warning took 522.55 ms. The fast late-onset cases still gave at least 20.20 ms before the right-angle error. Counted wrong-direction frames require more than 1 A commanded and over 0.1 N m opposed. The combined missing-signal cases accumulated 92,609 such frames. These observations are serially correlated. A cutoff can still cause a fall.

The fixed-shaft test forces the electrical rotor to stay still with no mechanical work. An unused pendulum model limits its record to 165–208 ms. There is no fault to inject or balance to score there. The first evaluation attempted to access a later fault time on those shorter records. The repaired evaluator counts them as healthy, preserves the actual cutoff and produced byte-identical selection tables.

In the moving tests, the [generated test fixture](../../reve/lab/hall_integrated.py) holds the count on both the 2 kHz balance path and 20 kHz switching path during a counter freeze. Both time stamps still advance. In the last row only the warning's copy of the voltage increment is also lost.

Use a separately sensed motion check on the next experiment. Verify common freezes and independent power loss. A tap on the original cable can catch a stale program while remaining blind to a frozen signal at its source. [ODrive lists](https://shop.odriverobotics.com/products/botwheels) the wheel's Hall and 3,200-count channels on a feedback harness. Their electrical independence is unresolved.

Rebuild under the shared queue with `python3 -Bm reve.lab.movement selection --workers 4` followed by `python3 -Bm reve.lab.movement confirmation --workers 4`. The [tests](../../reve/tests/test_movement.py) check the cumulative discrepancy against explicit prefix extrema, counter wrap, time loss, sign, invalid readings and the original misses.
