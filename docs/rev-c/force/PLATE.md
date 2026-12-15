# Let a backing carry the squeeze and measure the whole finger

**A model that reads one displacement at the centre of a floating plate can mistake a 4 N squeeze for 0.93 N.** Moving the contact 3 mm off centre caused that error even without sideways force, electronic noise or drift. Put the force measurement behind every load path. A three-point or moment-sensitive reading could help check where the object touches.

## A second support lets thin strips handle the first touch

The [first impact tests](LAYER.md) favored a light, compliant outer face. We tried an 8 mm round plate suspended by eight strips radiating to a frame. Each strip spans 3.3 mm. Together they are 18 mm wide and 90 µm thick. The strips have to fit around the 25.1 mm perimeter. They add an estimated 6.15 mg before clamps. The outer diameter reaches 14.6 mm before adding a frame.

Pull on the centre. The strips start nearly horizontal. Their vertical reaction starts small. As the plate moves, tension and the fraction of tension acting vertically both rise. A straight strip of span *L* displaced by *x* stretches to √(L² + x²). Our [fast calculation](../../../revc/force/bench/face.hpp) adds linear bending stiffness to that geometry. At the nominal 40 MPa and total pre-tension of 30 mN, the initial slope is 23.7 N/m. The first nonlinear term is about 902 million N/m³ times displacement cubed. Actual stiffness, damping, creep, pre-tension and fatigue life are unknown. [Material evidence](SOURCES.md#film-suspension) explains why film grade and temperature matter.

A [separate rod calculation](../../../revc/force/spokes.py) divides each strip into 512 intervals. It balances axial tension, bending and end reactions while holding the end slopes horizontal. At 4 N the mean axial strain is 12.9%. The calculated strain near the clamp reaches **43.9%**. This large result questions both the design and the elastic law. It cannot predict a cycle life or a breaking load.

We gave the plate a separate compressible backing on the same side of the force sensor. It begins carrying force after 260 µm and progressively engages over another 350 µm. At full engagement the assumed combined stiffness is 24,000 N/m. Equal increments of area engage after equal increments of travel. Halfway in, only half of the support contributes stiffness. This gives a smooth increase in force.

| Centred force | Travel on strips alone | Travel with support | Force carried by support | Highest calculated strip strain with support |
|---|---:|---:|---:|---:|
| 1 gram-force (gf) | 167 µm | 167 µm | 0% | 0.79% |
| 0.12 N | 469 µm | 308 µm | 66% | 2.02% |
| 1 N | 1,019 µm | 423 µm | 91% | 3.47% |
| 4 N | 1,707 µm | 592 µm | 94% | 6.33% |

These numbers come from [the loaded rods](../../../revc/force/evidence/spokes.csv) and an [equal-displacement force split](../../../revc/force/evidence/support_path.csv). The calculated support needs an effective compression modulus of 1.40 MPa over a 3.3 mm radius and 2 mm depth. The most compressed area reaches 16.6% strain at 4 N. This is a target response for testing. A continuous bonded rubber sheet or a set of short posts may show lateral coupling, changing stiffness, buckling, hysteresis or adhesion. The model treats elements as independent.

## Moving the object changes what the sensor sees

We allowed sideways motion and rotation in the [static plate](../../../revc/force/plate.py). We pulled a fixed point on the surface, 0.6 mm above the plate, along the original finger axis. The table uses a **3 mm offset and zero tangential force**. The estimate converts centre displacement to force using the perfectly known axial curve in this model.

| Applied | Centre displacement | Estimate from centre alone | Plate rotation |
|---|---:|---:|---:|
| 1 gf | 160 µm | 0.77 gf | 1.88° |
| 0.12 N | 253 µm | 0.020 N | 4.87° |
| 1 N | 265 µm | 0.024 N | 9.09° |
| 4 N | 418 µm | 0.93 N | 15.57° |

Some areas touch the backing while others remain free. Sideways load changes which areas touch. At 4 N plus 2 N of shear, the predicted maximum strip extension reached 20.8%. The corresponding average stretch under centred load was under 2%. Rocking can push the support reaction above the applied normal load when a strip on the opposite side pulls in the other direction. Treat the largest deformations as challenges to the assumptions. The static model omits cross-coupling in the backing, plate bending, time-dependent relaxation and the end-clamp rotation of individual strips.

**An extra guide solves only part of this.** In the [guide comparison](../../../revc/force/evidence/plate_guide.csv), split the same total strip area into two layers 3 mm apart, at the original diameter. At 1 gf this limited rotation to about 0.10° across the three shear cases. At 4 N it still allowed 14.4° and raised local axial stretch over 31%. The added carrier mass and package depth are unpriced here. A sensor spanning the whole load, a moment check and a way to recenter the grip deserve priority over inferring pressure from one deflection. A sensor itself can have sensitivity to load location. Verify it with an independent force and moment reference.

## Numerical checks and limits

- With [512 versus 2,048 intervals](../../../revc/force/evidence/spoke_mesh.csv), travel changed by under 0.008% and maximum strain by under 0.25% relative across six rod cases. The small-deflection result reproduces the fixed-guided bending slope. The work derivative matches force. This tests numerical consistency. The elastic strip law is a hypothesis.
- [The tilted model](../../../revc/force/evidence/plate.csv) resolves independent backing cells by area and angle. A second calculation checks the derivative of total potential energy. In [eight comparisons](../../../revc/force/evidence/plate_mesh.csv), doubling from 48 × 96 to 96 × 192 cells changed travel by at most 0.116 µm and the inferred error by under 0.030 gf. The `model_ok` flag checks only local stiffness and whether loaded cells fit under the plate.
- The fast grip simulator uses the axial model. Its predictions do not extend automatically to rolling contact. Test angular location, tangential forces, backing contact order, failure of one strip, real temperature history and repeated grip cycles before using this arrangement.
