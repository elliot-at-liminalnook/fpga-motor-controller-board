# Give each drive its own current target and reserve battery power for the actual job

**The nine-group robot can budget for two simultaneous 40 A demands or one 60 A demand in the moving example.** With the other joints holding instead of moving, the same supply can budget for two moving heavy motors at 60 A. Maintain the 30 A continuous and 60 A peak controller objectives. Define what the rest of the robot must be doing at the time. Neither the current detector nor the thermal path has qualified this peak.

## Speed changes the answer even at the same holding current

Use 24 joints with nearby cards and the [unequal motor distances](ROUTE-BUDGET.md) at 70 cm from cabinet to limb. The two higher requests each go to a heavy motor at 12 rad/s joint speed and 12 to 1 gearing. The remaining motors follow the task in the first column. Each released brake and each controller still consumes power when idle. The supply example allows 142.5 A after reserving 5% of 150 A. The 26.1 V source is a low operating point. Reserve enough for as little as 24.795 V at the drive.

| Remaining task, heavy phase amplitude | Higher demand | No higher requests | One request | Two requests | Most allowed by this budget |
|---|---:|---:|---:|---:|---:|
| Moving, 20 A | 40 A | 113.5 A | 126.125 A | 138.75 A | 2 |
| Moving, 20 A | 60 A | 113.5 A | 141 A | 168.5 A | 1 |
| Moving, 30 A | 60 A | 161.5 A | 183 A | 204.5 A | Baseline already over |
| Stationary, 30 A | 60 A | 42.5 A | 78 A | 113.5 A | 2 |
| Active idle, 0 A | 60 A | 16.5 A | 54.5 A | 92.5 A | 3 |

The current columns give upstream **reservations**. At two requests of 60 A with other heavy motors moving at 20 A, solving the voltage drop at each drive gives an estimated draw of 161.50 A. Even without conservative rounding it exceeds 142.5 A. At the same mechanical speeds, ten groups and a 29 V floor bring the reservation to 152 A and the modeled draw to 145.44 A. The higher supply alone cannot fund both requests at this floor. A higher loaded voltage or reduced demand elsewhere would warrant a new budget.

At 60 A and 12 rad/s, a heavy motor with the example constants delivers 691.2 W at its rotor before the gearbox and loses 210.6 W in its windings. At zero speed the mechanical term vanishes. The copper term remains. Joint speed, winding heat and battery power require separate supervision.

## Preserving the 30 A goal changes the cable estimate

Use the [existing wire screen](WIRING.md), with one motor conductor able to sustain full phase amplitude at a stationary angle. Moving from the 20 A task to a 30 A design case increases the heavy phase lead from 2.5 to 6 mm². Resize both supply conductors for the resulting loads. The [nine feasible examples](../../revc/evidence/full-output-hardware.csv) check the voltage loss at coincident maximum current. This is an extreme conductor design test, independent of the smaller supply allowance for operation.

| 24 motors, 9 groups | Extra power cable | Extra budget | Revised drive system | Two 40 A requests, remainder moving at 20 A |
|---|---:|---:|---:|---:|
| Central | 878 g | $34.94 | $10,133 and 13.81 kg | 141.50 A |
| Nearby | 584 g | $21.87 | $9,913 and 11.50 kg | 138.75 A |
| Motor-mounted | 565 g | $21.25 | $9,967 and 11.35 kg | 138.75 A |

These totals keep the same connector, mounting and cooling allowances. Confirm actual termination sizes, available space, bend radius, cooling, overload duration, fuse selectivity, arc interruption and installation cost. The controller target alone does not require every robot to install cable for simultaneous output on all axes.

At 48 axes all three single-source nine-group examples exceed the steady heating screen for the largest conductor in the comparison. The nearby example asks the screen to cover 319.71 A against 285 A of available demand after reserve. The [three omissions](../../revc/evidence/full-output.json) remain explicit. Ten groups allow a calculation but the 30 A moving baseline still requires a 290.625 A reservation. Evaluate separate power sections, verified current limits and actual duty before specifying the trunk.

## Check the source, then check the branch independently

The [525 cases](../../revc/evidence/full-output-loads.csv) use the [existing switching loss data](RAIL-POWER.md) through 60 A, without extrapolating current. Use the same motion, losses and auxiliary services in two calculations. First sum conservative individual maxima over the terminal voltage interval and round each upward. Separately solve the coupled network at the source floor. Reject an accounting result if the modeled draw exceeds the unrounded demand bound. Check sums of powers to 10 µW and the bound on every feeder. Reproduce the former 20 and 40 A solver cases on the same wires.

Run `python3 -B -m revc.full_output` and the [unit checks](../../revc/test/test_full_output.py). The admissible field covers only the example current reservation and voltage demand. Keep the [two-sided trip](TRIP-PAIR.md), [switch temperatures](CONTACT-HEAT.md), [braking path](FEED-STOP.md), motor heating, gearbox, release and independent cutoff as separate gates.
