# Share the weight before losing the drive

**An indispensable hinge needs a mechanical path that bypasses the failed shaft.** Even with two closed brakes, the remaining path can slip if it was carrying too little. An example with larger brakes survived the *parked load calculation*. It adds 960 g to a heavy joint before accounting for the second transmission. If the robot needs zero movement or a safe catch at speed, the study has no qualified solution.

## A backup can be closed and still miss the load

A horizontal joint carries 17.28 N·m. In this example, the motor and primary drive lose all torque. A spring in the surviving connection twists 1 radian per 4,000 N·m. Suppose the brake behind it can resist 38.88 N·m at the output. Ignore additional energy from the break for this first comparison.

| State of the surviving path | Peak demand | Travel if it holds | Result |
|---|---:|---:|---|
| Already carries all the load | 17.28 N·m | 0° | No torque change |
| Carries half | 25.92 N·m | 0.248° | Within assumed capacity |
| Carries none, touching | 34.56 N·m | 0.495° | Within assumed capacity |
| Carries none, 0.05° free movement | 37.76 N·m | 0.591° | Little margin |
| Carries none, 0.15° free movement | 42.98 N·m | 0.766° | May slip. Travel unresolved |

The [1,008 comparison cases](../../revc/evidence/path-catch.csv) include shock energy at the joint. Travel calculated after exceeding the brake limit is only the deflection a stronger, locked path would need. An engagement switch cannot establish whether the path carries torque.

## The preferred split changes with stiffness

Take two Mayr Cobot size 80 brakes with separate 12 to 1 paths. The first is on the motor. The second reaches the load through a different transmission and attachment. Each has an assumed capacity of 4 × 12 × 0.9 × 0.9 = 38.88 N·m, including the thermal example and a separate 10% allowance on a geared path. The [manufacturer data](datasheet-log.md#brake-torque-alone-does-not-establish-useful-support) do not guarantee that minimum.

Check loss of either path while both are already carrying the load. Let the failed spring give all of its stored energy to the load. Allow a five percentage point error in the share carried by the backup. Keep the [one-degree travel example](SUPPORT.md) and the separate 1.30 × 1.25 static test comparison.

| Primary and backup stiffness in N·m/rad | Target on backup | Largest load in the model | With a nominal equal split |
|---|---:|---:|---:|
| Both 21,762 | 50.0% | 21.87 N·m | 21.87 N·m |
| 21,762 and 4,000 | 28.0% | 21.16 N·m | 16.23 N·m |
| 21,762 and any 4,000–21,762 | 34.4% | 19.45 N·m | 16.23 N·m |
| Both independently 4,000–21,762 | 50.0% | 16.23 N·m | 16.23 N·m |

The more flexible path stores more energy at the same torque. Loading it heavily makes its loss harder on the other brake. The [fixed stiffness](../../revc/evidence/path-holding.csv) and [range comparisons](../../revc/evidence/path-sharing.csv) show that balancing the load by count is insufficient. At matched high stiffness a single count of relative displacement on a 16-bit encoder corresponds to about 1.04 N·m. Five percent of the load is only 0.864 N·m. See the [angle comparison](../../revc/evidence/path-tolerance.csv). Require a separate check of the load on each support.

## The stronger pair costs more than a second brake

These [alternatives](../../revc/evidence/path-alternate.csv) allow both stiffnesses to vary and reduce braking torque to 70% before the transmission allowance. Use 1,000–5,441 N·m/rad for the arm. Each role has its own preload target. Keep 1° of trial travel, 5 percentage points of uncertainty and full positive transfer of failed spring energy.

| Trial | Primary and separate support | Target on support | Calculated parked limit | Extra brake mass | Extra power to stay open | Extra release power |
|---|---|---:|---:|---:|---:|---:|
| Heavy, 17.28 N·m | Size 100 at 12 to 1 and size 90 at 10 to 1 | 77.0% | 22.09 N·m | 960 g | 10.6 W | 94.4 W |
| Arm, 3.20 N·m | Size 70 at 8 to 1 and size 60 at 8 to 1 | 79.9% | 4.31 N·m | 430 g | 5.9 W | 53.4 W |

With eight of each, the brake bodies add **11.12 kg** over the earlier motor-only cases. The coils add 132 W while open and up to 1,182 W if all release pulses coincide. Both sets of coils together would require 2,008 W at the devices during that illustrative pulse. Count wiring, converters, shafts, bearings, extra gearing, drag, sensors, structural loads, assembly and service separately. A 10 to 1 backup weighs more than the brake body alone. The choices illustrate a cost of the support assumption. They are not a parts selection.

Identify the joints that really need independent holding. Prefer a structural resting position or a separate passive support where the mechanism already provides one. Verify capacity, force, travel, release and the surviving path after any credible common mounting failure. Each powered release needs independent permission. A shared control fault must not open both paths. Test handoff in both directions. The [executed release experiment](TRANSFER.md) tested one support and cannot establish two independent preloads.

## A moving stop remains a different failure

The [216 motion cases](../../revc/evidence/path-moving.csv) start after loss of the primary path. With the second size 90 brake initially released, its assumed 10 to 1 transmission intact and the 70% case, the rigid calculation gives **3.03° from rest and 71.6° at 12 rad/s**. It assumes constant gravity, mean fast closing times and no play. Real links can collide long before the estimated stop. The brake examples are holding devices with limited emergency use. Do not count them as routine motion brakes.

Two attractive shortcuts have specific restrictions. The [Kendrion size 11](datasheet-log.md#a-holding-brake-can-be-unsuitable-for-independent-protection) weighs 1.4 kg and lists 40 N·m static. Its manual excludes safety-brake service. The RINGSPANN IR lock excludes an output that can run ahead of the input, as in a descending joint. Neither receives independent protection credit.

## Check the transfer calculation

The [model](../../revc/load_path.py) conserves energy through the first downward excursion. It ignores damping and treats the external torque T as constant. A path of stiffness K initially carries torque F. Let g be one-way slack in radians, zero for a loaded path. Let E be energy delivered at failure. At the turn, the spring extension x satisfies `F x + K x²/2 = T (g+x) + E`. Peak torque is therefore `T + sqrt((T−F)² + 2K (Tg+E))`. The total travel is g+x.

For two preloaded paths the calculation uses the fraction lost times T, squared and divided by twice the failed path stiffness, as the available elastic energy. It does not include an external impact, driven fault or another moving link. As surviving stiffness increases, peak torque rises and travel falls. Both worsen when the failed spring gets softer. Checking the four endpoints covers those parameter intervals. Each admissible load changes monotonically with the support fraction for a given break. The search balances the two limits subject to retaining some preload on each side.

Run `python3 -B -m revc.load_path --local`. The [checks](../../revc/test/test_load_path.py) independently integrate motion to the first stop, search split fractions, test interior stiffnesses and reconcile mass and coil power. The [run record](../../revc/evidence/load-path.json) identifies all sources. Brake torque, stiffness, preload retention, actual attachment, displacement after rebound and fault independence still need physical evidence.
