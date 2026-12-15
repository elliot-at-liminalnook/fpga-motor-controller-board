# The placement result holds across six electrical conditions

**Keep the controllers near the shoulder on the four-finger arm. Treat the fast move as a stress test.** In every comparison the nearby drives used 44.5–45.1% less energy than motor-mounted drives for the 97 ms lift and return. Every 68 ms lift with controllers on the motors stopped the shoulder. The other placements completed that faster move with no remaining allowance for extra shaft disagreement.

## Compare the same motion at the drive terminals

The [replay](../../revc/operating_audit.py) uses the existing [24-drive wiring and mechanical inventory](ROUTED-ARM.md). It repeats the ordinary and fast lifts across three voltages and two fixed values of shoulder winding inductance. Each electrical condition uses the same arm, load and control code at all three placements.

| Drive supply | Shoulder inductance | Nearby | Cabinet | On motors | Saving near shoulder |
|---|---:|---:|---:|---:|---:|
| 24.795 V | 8.8 µH | 7.90 J | 8.90 J | 14.33 J | 44.87% |
| 24.795 V | 16 µH | 7.92 J | 8.92 J | 14.35 J | 44.80% |
| 26.1 V | 8.8 µH | 7.91 J | 8.90 J | 14.41 J | 45.11% |
| 26.1 V | 16 µH | 7.90 J | 8.95 J | 14.38 J | 45.03% |
| 37.8 V | 8.8 µH | 8.02 J | 9.02 J | 14.53 J | 44.82% |
| 37.8 V | 16 µH | 8.02 J | 9.04 J | 14.45 J | 44.51% |

Energy covers both motors and their electrical drive paths over 279 ms including holding and returning. The nearby arm’s maximum position error was 1.326–1.347 mm. The motor-mounted arm had slightly smaller error at 1.289–1.315 mm. These are example trajectories. A different payload or a different number of finger drives changes the comparison.

The lowest voltage represents a 5% drop from 26.1 V. The highest is an example fully charged source. Inductance controls how quickly winding current can change. The smaller value tests a 45% reduction from 16 µH. The supply is stiff and can absorb returning energy. The test does not model a real battery, a rail transient, continuously varying magnetic saturation or the separate [hot switch timing](HOT-PATH.md).

## The faster lift leaves no position margin

At the base and in the cabinet, the peak discrepancy reached exactly the 2,548-count allowance on every ordinary-step fast move. With electronics at the motors, the shoulder requested shutdown during the update ending at 26.60 ms in all six. The final hand error was 133.36–133.68 mm. Comparing the energy of unfinished moves would reward a drive for stopping. The [group results](../../revc/evidence/operating-audit-groups.csv) leave those savings blank.

The faster runs used a 60 A current request ceiling. The largest shoulder winding peak was 61.46 A across the three locations. Substituting the [earliest modeled current cutoff](ARM-TRIP.md) for the latest one changed no completion outcome. Neither threshold proves protection at 60 A. At 24.795 V and 16 µH the interrupted motor-mounted move returned as much as 20.00 A averaged over one 50 µs frame. That is the combined drive current. The model assumes the supply can accept it.

## The audit retains all 66 runs

Run `python3 -B -m revc.operating_audit` and `python3 -B -m unittest revc.test.test_operating_audit`. The [manifest](../../revc/evidence/operating-audit.json) records 1,278,240 emulated processor calls in 36 comparisons, 18 early trigger checks and 12 smaller-step replays. The first export attempt lacked the force column required by the shared program. The corrected runs populate it and a regression checks the interface.

The [individual runs](../../revc/evidence/operating-audit-results.csv) recompute arm reach by rotating both links and integrate signed supply current on every frame. The limits for consistency are 0.0001 mm and 0.00001 J. At the nearby placement, halving the integration step changed peak error by at most 0.023 mm and energy by at most 0.041 J. The prior comparison thresholds are 0.10 mm and 0.15 J, with unchanged stop times. This checks numerical sensitivity in the arm model. It leaves force accuracy, actual gear stiffness and heating open.
