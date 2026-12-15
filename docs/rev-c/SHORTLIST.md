# Keep the processor in front and test the joint before choosing a chip

**One processor per motor is the better starting point for this robot.** The paired field-programmable gate array (FPGA) saves only 0.3 percentage points of tracking error on the loaded heavy joint. It adds about $40 per motor in the first 24-drive installation. Keep it in contention if the complete processor cannot meet all its deadlines. Both controllers need better evidence for fine touch.

[Compare the joint traces](decision.html#joint/H_preloaded) · [Try the fingertip command](decision.html#joint/P_small) · [Change the cost assumptions](decision.html#layout/region)

## The load changes the answer much more than the calculator

The [joint fixture](DYNO.md) asks each motor to push against a simulated test stand. The request varies smoothly 50 times a second around a steady turning effort. Each controller receives the same task. The simulated stand provides an independent reading of the torque that reaches the load.

The table scores the first motor. **Zero error** means the load follows the request exactly. **100% error** is what a joint would score by holding the exact steady effort and ignoring the changing part. A mistimed or distorted response can score worse. This is a comparison scale. It sets no acceptance limit.

| Test stand | Steady torque | Requested change | Processor error | FPGA error |
|---|---:|---:|---:|---:|
| Heavy, fixed stand, no gear friction | 8.64 N·m | ±3.456 N·m | 20.55% | 20.24% |
| Heavy, loaded gears and force correction | 8.64 N·m | ±3.456 N·m | 51.03% | 50.72% |
| Heavy, same correction against a spring | 8.64 N·m | ±3.456 N·m | 122.56% | 122.59% |
| Heavy, reversing across 0.33° of play | 0 N·m | ±3.456 N·m | 360.23% | 358.87% |
| Intermediate, loaded gears | 1.60 N·m | ±0.640 N·m | 78.18% | 78.30% |
| Finger, loaded gears | 0.14 N·m | ±0.056 N·m | 103.18% | 103.37% |
| Finger, tiny adjustment | 0.14 N·m | ±0.0007 N·m | 1,222.01% | 1,225.69% |

**Flexibility matters.** In the [spring example](decision.html#joint/H_spring) the stand has a natural frequency of 25 Hz. Changing this one condition raises processor error by 71.53 percentage points. The response is 39% of the requested amplitude and arrives almost a third of a cycle late on both paths. The reversal test also removes the steady load. Its peaks exceed 28 N·m. It cannot isolate the effect of clearance alone.

**The tiny request exposes two problems.** The processor misses the average fingertip torque by 0.00537 N·m. That is 7.7 times the requested change, or 3.8% of the steady load. Even if we remove that offset and all other frequencies, the 50 Hz error is 157% for the processor and 151% for the FPGA. The response lags by about 148°. Measuring fine force needs an independent, calibrated load reading and a realistic transmission model. Current resolution alone cannot establish it.

These tests use 24 V and 10-to-1 gearing on the finger, 36 V and 8-to-1 on the intermediate joint and 48 V and 8-to-1 on the heavy joint. The [moving arm](ROUTED-ARM.md) uses different gearing and supply conditions. The test stand results cannot predict fingertip accuracy on that arm.

## Neither controller has earned permission to operate

- The light frictionless test tripped both simulated FPGA axes at 63.75 ms. The gears twisted past the angle comparison limit. The processor's direct mode omitted this check. **Exclude that case from the tracking comparison** and retain the failure.
- Both supervisors missed an injected error that halved the reported shaft load and the supervisory current estimate together. The original inner current readings still worked. The [fault table](DYNO.md) also records the 4.95 ms lost when the FPGA never received its final disable write.
- The [force correction check](AUTHORITY.md), [independent command check](COMMAND-FIT.md) and [power interruption tests](REJECTION.md) are separate experiments. A new design needs to accept a legitimate local retreat and reject an unintended reversal without losing independent shutdown.
- Splitting control by motor reduces the number of axes sharing a control processor. A [shared gateway or power feed](CONTAINMENT.md) can still remove four drives together. Keep indispensable supports independent.

## A small per-motor cost can change the preferred design

**Only $434 separates the options at 57 robots.** That leaves $0.32 per motor after a hypothetical $100,000 extra development cost. Raising the custom bill by even $0.50 per motor moves the first qualifying order to 58 robots. Price the unresolved control and protection hardware explicitly on both candidates.

| Added custom cost per motor | First order recovering development, 24 motors | First order, two systems of 24 |
|---|---:|---:|
| $0 | 57 robots | 29 robots |
| $5 | 62 robots | 31 robots |
| $20 | 79 robots | 40 robots |
| $30 | 97 robots | 49 robots |
| $32 | None through 100 robots | 51 robots |

The [installation comparison](INSTALLED-CHOICE.md) prices nearby processors against purchased c1 and x1 drives on the motors. It includes an estimated adapter for the purchased drives. Its independent shutdown remains unproven. The engineering cost and additional hardware here are scenarios. Count only differences beyond the original estimate. The [paired FPGA premium](../../revc/evidence/shortlist-prices.csv) falls from $40.25 to $35.52 per motor between orders of one and 100 robots with 24 motors each. No supplier quoted these prices.

## Reproduce the comparison

Run `python3 -B -m revc.shortlist` after the [joint simulations](DYNO.md) and [installed cost calculation](INSTALLED-CHOICE.md). The [reader](../../revc/shortlist.py) checks the original digests and frame sequence. Its [source record](../../revc/evidence/shortlist.json) ties the tables to both runs. It uses the same underlying plant and a separate calculation of performance.

1. Read 217,600 frames across 17 cases, two motors and two control implementations. Verify the held request against the motor profile in each scoring window. The [34 paired rows](../../revc/evidence/shortlist-force.csv) retain the stopped cases and fault injections. The 22 comparable rows include both signs and a finer time step on the heavy fixed stand.
2. Compare the stand reaction over the final four cycles with the ideal sine at each 50 µs frame midpoint. Divide the root mean square error by the root mean square of the changing request alone. This penalizes offset, gain, timing and distortion. Project the response onto a 50 Hz sine and cosine to separate those effects. The [ten plotted cycles](../../revc/evidence/shortlist-cycles.csv) average like points across the four periods after subtracting the requested steady torque. The score uses every frame before this averaging.
3. Compare the published and reconstructed torque statistics within 0.000001 N·m, gain within 0.000001 and angle within 0.00001°. Check the squared error decomposition within 0.0000000002 (N·m)². These numerical tolerances allow rounding. They say nothing about sensor accuracy.
4. Subtract recurring costs at each of 100 order sizes for both robot sizes. Reconcile the order total within $0.11 for table rounding. Subtract the extra hardware from each motor and inspect [every threshold](../../revc/evidence/shortlist-thresholds.csv). The [tests](../../revc/test/test_shortlist.py) include an order that loses its price advantage at higher volume.
