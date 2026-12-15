# The backup transmission changes which brake looks promising

**Compare a faster, lighter brake through a higher reduction. Keep load support on hold.** With 15° available, a 97 ms stroke and 3 ms before the coil switches off, the size 80 example at 20 to 1 needs up to 14.09° in the new calculation. A size 90 at 10 to 1 needs 29.21°. Neither covers the same case with an 11 ms delay. Gear mass, backlash, stiffness and strength could overturn the comparison.

## The earlier motion allowance did not establish the stiffness

The [coil response comparison](BRAKE-INTERFACE.md) allowed 0.33° for all relative motion between the joint and the backup. That calculation put a size 100 brake at 10 to 1 just inside the 15° example with 11 ms of external delay. Now allow 0.15° of gear play alone. Calculate the additional twist of the transmission and allow the brake rotor to turn faster than the output would suggest. The larger travel estimate removes the earlier apparent margin.

The [336 comparisons](../../revc/evidence/catch-path-grid.csv) keep the 17.28 N·m gravity load, 0.18 kg·m² output inertia, 12 to 1 primary gear, size 100 primary brake and 0.10 J of added energy. Give no braking credit to the primary. For the table use a backup stiffness of 4,000 N·m per radian and assume a mechanical response 20% slower than the published mean example.

| Backup size and reduction | Brake mass | Power while open | Parked load estimate | Travel at 3 ms | Travel at 11 ms |
|---|---:|---:|---:|---:|---:|
| 90 at 10 to 1 | 670 g | 8.0 W | 22.09 N·m | 29.21° | 37.47° |
| 100 at 10 to 1 | 810 g | 9.3 W | 26.03 N·m | 15.48° | 22.74° |
| 80 at 20 to 1 | 520 g | 6.7 W | 24.72 N·m | 14.09° | 18.95° |

Parked capacity uses the [preload calculation](LOAD-PATH.md) over the prior stiffness range, with ±5 percentage points of uncertainty. The size 80 example needs about 64% of the initial torque on the backup. The mass saving over size 90 is 150 g per joint before allowing for a different gearbox. Eight such changes would save 1.20 kg and 10.4 W at the coils. The reflected inertia of the backup rotor rises from 0.00360 to 0.01024 kg·m². With both brake rotors included, the estimated upward acceleration at 40 A falls from 73.0 to 71.0 rad/s².

- At 11 ms, none of 28 combinations with 4,000 N·m/rad established the 15° comparison even on the slower stroke. Raising stiffness to 12,000 N·m/rad left three. All three used size 100 and at least 16 to 1.
- On the 68 ms stroke with 11 ms delay, none of the 84 combinations across all three stiffnesses established 15°. With 3 ms and 12,000 N·m/rad, size 100 at 18 to 1 gave 14.48°.
- Across the full table, 28 cases lack a speed bound within the example's range and 48 lack enough assumed torque. A blank travel value is unresolved. A small calculated travel still requires a surviving structure and verified resisting torque.

## The bound covers more conditions than the moving example

The [two-body calculation](../../revc/evidence/catch-path-motion.csv) illustrates the difference. For size 100 at 10 to 1 with 11 ms of external delay, use the 97 ms stroke and 4,000 N·m/rad. The upper speed calculation permits 3,594 rpm, so the broad test allows the lower braking torque of that speed range. The specific moving trial never reached 700 rpm with that torque.

| Assumed resistance while slipping | Motion in 160 ms | Peak transmitted torque |
|---|---:|---:|
| 39.69 N·m, broad speed range | 17.33° | 47.9 N·m |
| 56.70 N·m, low speed | 13.77° | 64.5 N·m |
| 157.50 N·m, high force example | 10.29° | 134.9 N·m |

The 22.74° envelope covers more starting states, opposing motion and release of stored energy. The numerical example starts the joint and backup moving together toward the load, with the full gap to cross. It puts the available energy into their motion. A spring transmits torque after the gap closes. At each step the brake opposes motion up to its assumed rising torque and can stick. With no added damping the load can still oscillate. Check both minimum resistance for travel and maximum transmitted force for injury, gear and attachment risk.

The [manufacturer's Cobot instructions](datasheet-log.md#brake-torque-alone-does-not-establish-useful-support) give mass, inertia and a positive torque tolerance on page 15, speed ranges and event work on page 16 and timing on page 18. The moving envelope takes 70% of nominal torque, 90% transfer and then a speed factor of 1, 0.85 or 0.70. The separate impact trial uses 175% of nominal times the reduction. The manufacturer does not guarantee the assumed minimum in this installation. Rotor inertia must apply to the same moving surface for the speed argument to hold.

## Calculate the effect of twist without assuming the rotor follows the output

Use the [earlier energy bound](COAST-ROOM.md) for the maximum free motion d(t). Average it over the assumed linear torque rise to get D. Let E be the initial energy plus allowed extra work, T the upper gravity torque, K the lower stiffness and g the full lost motion. All angles in the calculation use radians. The mechanism must stay intact with a bounded gap. Elastic energy outside the gap must be at least half K times the square of the extra twist.

1. When each increment of brake torque begins, displacement of the brake relative to the load can include half the gap plus up to `√(2(E + T d(t))/K)` of twist. The square root of the average argument bounds the average square root. Include the other half gap at the observation time. Define `M = D + g + √(2(E + T D)/K)`.
2. At any observation with joint displacement magnitude x and remaining elastic twist magnitude z, the brake has dissipated at least `B max(0, x − M − z)`. B is full minimum resistance after the rise. Integrate each increment over the remaining rotor travel. Reversals only add distance. For an observation before full application, extend the endpoint at rest through the remaining rise.
3. The remaining twist stores at least `K z²/2`. Maximize `B z − K z²/2` over z. For B above T this gives `x ≤ (E + B M + B²/(2K))/(B − T)`.
4. Bound the rotor kinetic energy by maximizing `E + T x − B max(0,x − M − z) − K z²/2`. This peaks at `x = M + z` and `z = T/K`. Divide twice that energy by the brake inertia and take the square root for the speed test. Require enough resistance over the entire resulting range. Reject a range that exceeds the stated speed or lacks torque. For a linear spring of the specified stiffness the same energy balance bounds transmitted spring torque. A higher stiffness needs its own force check.

This assumes a bounded gravity potential change, opposing friction, a monotone lower torque ramp, no further energy from a powered motor and no second break. It gives no assurance that a path will survive shock or remain attached.

## Repeat the comparison on the same commanded motion

Run `python3 -B -m revc.hold_position` to restore matching motion files if absent, then `python3 -B -m revc.catch_path --local`. The [calculation](../../revc/catch_path.py) restores the four original peak energies within 10 nJ. It uses both sides at each 50 µs boundary and adds the kinetic energy of both brake rotors at their implied speeds. It does not rerun the powered trajectories with the increased inertia.

The [tests](../../revc/test/test_catch_path.py) recover the rigid no-gap limit within 0.000002° and check a free coast separately. All 24 illustrative stops stayed within the energy inequalities. Halving the step from 8 to 4 µs changed travel by less than 0.000002°, speed by less than 0.007 rpm and torque by less than 0.001 N·m. Maximum energy mismatch was below 0.7 µJ. See the [source hashes and regression limits](../../revc/evidence/catch-path.json).
