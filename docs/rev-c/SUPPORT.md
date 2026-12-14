# Hold the load before the motor loses torque

**A brake at the motor helps an intact joint. It loses the load if the shaft between them breaks.** Keep a separate mechanical support path at the load for indispensable joints. It must already carry the load when zero travel matters. A motor drive, stored electrical charge or a brake that is still closing cannot meet that condition alone. [SAF3](../../REQUIREMENTS.md) stays open on every candidate.

Compare normal stops, stationary support and an unexpected interruption during movement separately. No one-degree safety limit, payload or mechanism is established. All motion below is simulated.

## A brake that closes after power loss lets the joint move

The [heavy trial](TRIALS.md) applies a constant 17.28 N·m at the horizontal position, equivalent to the original 30 A joint torque estimate. Gravity falls with the cosine of angle in the two-body simulation. The table gives the largest departure from the initial position, including rebound. Each motor brake drives through the named reduction. The two direct brakes stay attached to the load after separation.

| Support and state | From rest | Already supporting at rest | At 12 rad/s toward gravity | Installed brake mass | Power to keep it open |
|---|---:|---:|---:|---:|---:|
| Cobot 80, 8 to 1 | 1.88° | 0° | 74.85° | 520 g | 6.7 W |
| Cobot 80, 12 to 1 | 1.40° | 0° | 52.81° | 520 g | 6.7 W |
| Motor brake with broken shaft | 98.53° **and moving** at 200 ms | Same | Unscored | Same | Same |
| Classic 120 directly on separated load | 29.41° | 0° | 115.77° | 2,660 g | 32.4 W |
| Classic 140 directly on separated load | 19.60° | 0° | 93.98° | 4,370 g | 43 W |

Zero here requires an ideal intact load path, sufficient friction and no further slack. The motor-side case starts with the teeth loaded in the supporting direction. Starting instead at the center of 0.33° of play with the brake locked gave 0.75° on the 12 to 1 joint. Taking up play, twisting the gear and bouncing all contributed. Large angles omit hard stops, neighboring links and collisions. A falling joint may hit something much earlier.

The 12 to 1 Cobot 80 moving case put 29.94 J into the brake and reached 63.35 N·m across the connection. With the high torque tolerance and 20% faster timing, travel fell to 26.70° while the connection saw 123.54 N·m. Check the teeth, shaft, mounting and nearby structure for the **largest** torque too. The data sheet's single-event energy comparison cannot establish those limits.

## Stationary support and moving stops need different tests

1. **Planned rest.** Compare a load-side parking latch, counterbalance with a redundant rest, and a directly coupled support. Transfer load before removing motor torque. Require independent evidence of engagement and capacity. A coil signal or switch position alone cannot prove capacity. Check both directions after a change of payload.
2. **Unexpected loss while holding.** A tested passive path must already resist the load to promise no movement. An ordinary delayed brake can only limit travel. Consider a normally engaged support with an independent second load path where one failure would drop the robot. Distinguish support that depends on the gearbox from support that survives its loss.
3. **Movement.** Keep a separate energy absorber or other independent support available. Limit approach speed near obstacles using the credible catch distance. Preserve the immediate electrical veto on dangerous drive faults even if controlled braking would have been preferable. A controlled stop with power available is a separate case.
4. **Restart.** Keep the command expired. Require the manual restart and startup tests. Confirm the load is supported and commanded torque can take it before any permitted release. A voltage recovery or return of traffic cannot release the support on its own.

The [reaction bounds](../../revc/evidence/catch.csv) show why a stationary goal does not give a useful moving limit. A separated 0.18 kg·m² output at 12 rad/s contains 12.96 J. At the assumed constant load, a catch must absorb that plus 17.28 N·m times the total excursion in radians. Divide by the angle remaining after delay and free play for the minimum constant resisting torque. A linear spring starting unloaded takes twice that peak torque and may return the energy.

| Allowed travel | Contact delay | Play after delay | Minimum constant torque under the fixed load |
|---|---:|---:|---:|
| 1° | 0 | 0° | 760 N·m |
| 1° | 1 ms | 0° | 2,453 N·m |
| 1° | 1 ms | 0.33° | Travel already exceeded |
| 5° | 0 | 0° | 166 N·m |
| 15° | 0 | 0° | 67 N·m |

These bounds assume the fixed load acts throughout, with no motor or joint friction credit. The cosine model uses less gravity work when the joint moves far. The mechanism's force, travel, independent failure paths and available space determine the actual speed limit.

## A spring can help or throw the unloaded joint backward

The [spring search](../../revc/evidence/balance.csv) balances the largest positive and negative excursions of a rigid joint. One endpoint carries the full load. At the other the gravity torque is zero. Let the spring share the gravity angle profile. With equal inertia and no tolerance, half the full load gives 8.64 N·m in either direction.

If removing the load halves the output inertia, the same spring can drive the lighter joint too fast. With 10% spring uncertainty, 20% slower brake application and 3 ms added delay, the 12 to 1 Cobot 80 model needs about 6.88 N·m for equal excursions. That cuts worst travel from 1.41° to 1.05° in the rigid trial. The compliant model at 4,000 N·m/rad with 0.1° total play gave 1.24° downward and 1.23° upward. All 18 late trials exceeded one degree. Twelve of 18 with the mean timing stayed inside it. These are a designed grid, never probabilities.

Recheck the limits with the actual unloaded links, gravity and inertia across robot postures. A fixed spring, a gas spring, a cam and a counterweight have different force curves and added inertia. No spring here survives its own failure. A joint whose load changes sign needs support in both directions.

## Support hardware can dominate a robot's mass and power

Eight heavy Cobot 80 brakes and eight arm Cobot 60 brakes would add 6.24 kg and use 91.2 W while open. Simultaneous initial release at 24 V would draw about 826 W with 91.7 J over the specified initial intervals. Interleave releases where mechanically permitted and include the converter, sequencing, local protection and independent monitoring. Do not count on the pack providing regulated 24 V. The low eight-cell trial starts at 23.2 V before wiring loss.

Eight Classic 120 brakes **alone** weigh 21.28 kg and use 259 W open. This makes a lighter load-side mechanism or a second structural support worth investigating. These are catalog comparisons. Suppliers have not validated direct mounting, service life, dynamic behavior, coil control or price. Keep support cost separate in installed comparisons and count only axes that require it.

## Check braking assumptions against the published limits

The [manufacturer documents and hashes](datasheet-log.md#brake-torque-alone-does-not-establish-useful-support) support the input table. Cobot uses 24 V to open and 8 V to remain open. The assumed torque equals 90% of nominal for above 60 to 80 °C. Test 70% for above 100 to 120 °C and 175% of nominal as a separate structural load. Speed bands and event energy apply independently. Mayr expressly leaves friction-dependent minimum torque uncertain. No routine cyclic stops or guaranteed life follow from a favorable row.

As one diagnostic comparison, use the upper example test factor 1.30 and another factor of 1.25 between test and available minimum torque. This would require more than 28.08 N·m at the heavy joint. The 12 to 1 Cobot 80 gives 43.2 N·m in the estimate. The direct Classic 120 gives 27 N·m at that temperature and misses this particular test allowance. The manufacturer's example rotation allowance during a brake test includes 5° at the brake plus compliance and play. It does not specify acceptable joint travel during failure.

Mayr reports times to 10% and 90% torque. Fit a straight line through them and extend it to zero and full torque. Both manuals refer to a warm brake in the explanation and a cold brake near the table. Their typical ±20% and test speed of 1 m/s do not guarantee low-speed response. The quick DC-side measurement uses a coil voltage limiter below 1,200 V. A different clamp changes timing. No 24 V board driver or transient tolerance follows from that test. For the 12 to 1 Cobot 80 the slower published switching case raised simulated movement from 1.40° to 19.44° from rest.

## Reproduce the two independent calculations

- Run `python3 -B -m revc.support` for [1,119 rigid cases](../../revc/evidence/support.csv), 120 spring optimizations and 1,350 reaction bounds. [The closed form](../../revc/support.py) integrates constant gravity through delay, a torque ramp and constant friction. It rejects absent capacity and marks missing speed coverage. A smaller brake may start sooner. The static and energy columns cannot replace the travel check.
- Run `python3 -B -m revc.fall` for [119 time histories](../../revc/evidence/fall.csv) with [selected 1 ms traces](../../revc/evidence/support-motion.csv). [The two-inertia model](../../revc/plant/link.hpp) integrates dry friction, gravity, backlash and damping separately. The motor and output start with 10% and 90% of the baseline inertia. Reflect the motor and brake inertia through the actual gear. Sweep stiffness 500, 4,000 and 20,000 N·m/rad, damping ratio 0.1 and total play 0°, 0.1° and 0.33°. These are sensitivity inputs.
- The 20, 10 and 5 µs runs used identical conditions. From 10 to 5 µs, maximum peak-travel change was 0.000201° and maximum peak link torque change was 0.00357 N·m, both rounded up. Maximum energy imbalance stayed below 0.46 µJ. Four disconnected, direct-brake, constant-load cases matched the closed form within 0.000002°. Run `python3 -B -m unittest revc.test.test_support` for independent work, ramp, direction, infeasible and inertia checks.

Numerical convergence tests the model implementation. Unknown break energy, structural shocks, wear, load motion, response distribution and manufacturing tolerances still prevent a safety conclusion. The free motor trial remains a separate test. No real support is connected to the controller.
