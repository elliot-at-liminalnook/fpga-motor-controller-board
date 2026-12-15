# Both brakes can engage and the hand can still move several centimetres

**Carry the faster shoulder backup into the next comparison. Do not count on either arrangement to hold position through a power cut.** On the modeled four-finger arm, losing both drives while lowering moved the hand by 33.3 mm using the baseline brakes. Separating both main shafts increased the motion to 52.0 mm. Losing torque in an upper hold still allowed 5.2 mm. The physical transfer, contact loads, recovery and mounting remain unresolved.

## The direction of motion matters at the instant of the cut

These [paired results](../../revc/evidence/arm-loss-results.csv) use the same duty, control and arm geometry. Changing backup rotor inertia also changes the powered motion slightly.

| Event | Baseline maximum hand displacement | Alternate maximum | Baseline time to largest displacement |
|---|---:|---:|---:|
| Lifting | 17.4 mm upward | 16.7 mm upward | 34.9 ms |
| Upper dwell | 5.2 mm | 4.5 mm | 35.9 ms |
| Lowering | 33.3 mm | 28.3 mm | 42.8 ms |
| Lowering, both main transmissions separate | 52.0 mm | 40.3 mm, sensitive to simulation step | 69.0 ms |
| Lowering, coil interruption delayed to 11 ms | 43.2 mm | 37.0 mm | 51.7 ms |
| Lowering, both main transmissions separate and delay 11 ms | 65.3 mm | 53.4 mm | 80.0 ms |

With the original backup, making both main brakes ineffective during lowering allowed 48.7 mm. Separating just the shoulder path allowed 46.4 mm. Separating just the elbow path allowed 44.1 mm. Both brakes that share a failed shaft can be useless. Keep a second mechanical path where a broken drive would drop the load.

With no brakes, the hand had already moved 159.6 mm by the end of the lowering trial. The slow brake timing case reached 160.9 mm and was still moving. Even with both normal brakes and both shafts in place the joints moved up to 0.107° relative to their ending positions within the last 5 ms. Rotation of a brake shaft can stop before the arm stops oscillating. Extending the baseline lifting and lowering simulations to 200 ms did not increase their peak displacement.

## Remove both drives while all six coordinates are moving

The [integrated fixture](../../revc/arm_loss.py) starts from the [compliant arm](FLEX-ARM.md) with its two running processors, 26.1 V supply and joint speed feedback. At the selected 50 µs boundary, both drives immediately lose switching permission. The model continues to integrate winding currents and passive conduction. The supply still absorbs returned charge. The test emulates simultaneous loss of driving torque with the logic running for observation. It does not model an open battery branch, collapse of sensor power or overvoltage. Use the [disconnection study](REJECTION.md) separately.

The normal 97 ms stroke starts at 20 ms. Apply the cut at 20, 68.5, 130 or 190.5 ms. These represent near-horizontal hold, lifting, the upper dwell and lowering. Measure the greatest straight-line distance from the hand at the cut through the next 120 ms, with selected runs extended to 200 ms. The motion error relative to the original plan is a different quantity. Report the last 5 ms of motion separately. A quiet end to a short simulation cannot establish indefinite holding.

## A brake and its gear can fail separately

Each joint has a brake on its drive shaft and another brake on a second shaft. A brake failure removes that brake's friction but leaves its shaft coupled. Separating a transmission removes all torque through that path at once. The separated shaft can still spin or stop. This example dissipates its stored spring energy at separation. The earlier [load-sharing bounds](LOAD-PATH.md) include a more severe transfer of stored energy. Neither calculation describes a particular fracture.

| Joint | Main brake and ratio | Baseline backup | Alternate backup |
|---|---|---|---|
| Shoulder | Size 100 through 12 to 1 | Size 90 through 10 to 1 | Size 80 through 20 to 1 |
| Elbow | Size 70 through 8 to 1 | Size 60 through 8 to 1 | Same |

Use the [Mayr brake instructions](datasheet-log.md#brake-torque-alone-does-not-establish-useful-support), pages 3, 15–16 and 18–22, and the [numeric inputs](../../revc/reference/brakes.csv). Main and backup rotors turn separately. The housing, bearing load, gear strength and extra mass of the alternate transmission remain open. Assume 70% of nominal friction torque, 90% transfer and response times 20% longer than typical. This is a sensitivity case. The manufacturer does not guarantee a minimum in this installation. A low assumed torque can also understate the force on the support.

Unless stated, wait 3 ms before interrupting the coil. Scale both catalog time points, then draw a straight ramp through 10% and 90% torque. For example, the size 100 model reaches 10% at 27 ms and 90% at 39 ms. The implied ramp starts at 25.5 ms and ends at 40.5 ms. The slow comparison substitutes the second switching column from page 18 as a sensitivity test. Actual interruption voltage and demagnetization can change these times. The [component-level study](BRAKE-INTERFACE.md) explains the thermal and switching conditions.

## One sensitivity test failed twice

The [refinement record](../../revc/evidence/arm-loss-refinement.csv) compares integration steps of 27.8, 13.9 and 6.94 ns throughout the powered and stopping phases. The comparison threshold is 1 mm. For the alternate backup with both main shafts separated the three results were 40.31, 38.55 and 40.37 mm. Adjacent changes of 1.76 and 1.83 mm both fail. The initial state itself changes. Elbow velocity at the cut differed by 0.084 rad/s between the first two runs. Keep a test that restarts the mechanical calculation from exactly the same state to distinguish integration sensitivity from changes before the cut.

Run `python3 -B -m revc.arm_loss`. The [manifest](../../revc/evidence/arm-loss.json) records 58 runs, 1,367,920 emulated calls, [pre-cut coordinates](../../revc/evidence/arm-loss-states.csv) and [motion traces](../../revc/evidence/arm-loss-traces.csv). The [checks](../../revc/test/test_arm_loss.py) preserve the failed comparison and verify every coil timing point, brake failure and cutoff frame. Maximum mechanical energy imbalance was 23 µJ. No modeled brake exceeded 39% of the first speed band or 1.6% of the indicated event work. Peak spring loads still reached 75.7 N·m on the main shoulder path and 61.6 N·m on its backup. No physical support strength, shock load, coil delay or service life has been established.
