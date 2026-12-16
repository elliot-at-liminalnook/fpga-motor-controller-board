# The support has to resist an off-centre grip

**Reject two small compression springs on their own as a guide.** Moving a 4 N contact 3 mm to one side unloaded one spring. The calculated tilt reached 25.7°. A wider ring of contact points is promising. It adds mass and the highest load may compress the backing enough to change its stiffness.

## A centred force test misses a tipping mode

The suspended contact plate from [the strip study](PLATE.md) has a 4 mm radius. I tried eight longer strips with 6.6 mm free length and a pair of [3 mm diameter steel springs](SOURCES.md) at ±1.78 mm. The springs engage after 0.4 mm. Each nominally adds 1.905 N/mm. With a 3 mm offset the line of action of the applied force falls outside that pair. The strips must carry the remaining moment. Repeating the [equilibrium calculation](../../../revc/force/evidence/seating.csv) with a second suspension 4 mm away reduced tipping but left large errors.

| Support | Equilibria found out of 36 | Locally stable, seat covered and short of solid compression |
|---|---:|---:|
| Two springs and one strip suspension | 21 | 17 |
| Two springs and two spaced suspensions | 27 | 21 |
| Add an ideal lateral and tilt restraint | 36 | 36 |

I varied load across 1 gf, 4 N and 10.5 N, spring orientation, offset and sideways force. The last calculation added 60 N/mm laterally and 1 newton metre per radian against tilt with zero added vertical force. It kept tilt below 2°. It is a target. A failed numerical solve leaves the equilibrium unknown. A successful solution with a large tilt can still be unusable. Only axial spring forces act in this model. No buckling of the coil, friction against its pocket or clearance for its ends is established.

## A folded guide helps strong presses and hinders gentle ones

The [folded blade calculation](../../../revc/force/evidence/fold_leaf.csv) estimates the trade. I placed two banks 10 mm apart, each with two 15 × 3.5 × 0.14 mm leaves. A mirrored pair of banks in series cancels the leading change of lateral position. Eight leaves weigh 465 mg in the model. The guide adds 1.05 N/mm. The centred 10.5 N load moves it 2.47 mm, leaving 1.92 mm before the assumed worst-case solid height of the coils. A presumed lateral load of half the squeeze plus a 3 mm contact offset gives 8.72 N end thrust on one bank. The ideal fixed-guided buckling estimate is 13.0 N. The largest bending stress in the nonlinear calculation is 473 MPa. The boundary conditions, clamp stresses, assembly envelope, unequal spring rates, stability in the other plane and fatigue remain open.

I used 80 mg for the spring pair. For a first estimate, a shear modulus of 78.5 GPa, wire diameter of 0.35 mm and mean coil diameter of 2.65 mm imply about four effective turns. Adding two end turns per spring and using 7.8 mg/mm³ gives about 77 mg total. The [spring price](SOURCES.md) alone adds $16.08 per finger for five fingers or $3.06 per finger for 100 springs. A folded guide also needs mounts and alignment.

The free end has an additional effective moving mass of 288 mg including the assumed 85 mg carrier. Each blade's speed interpolates between end speeds with a clamped cubic shape. The cross term in its kinetic energy matters because **both ends move**. The [test](../../../revc/force/tests/test_cushion.py) integrates the mass independently and checks momentum through the force sensor. The [contact comparison](CUSHION.md) includes a lighter stage ahead of this guide. The guide supports the inner assembly. It cannot by itself stop an outer disk tipping.

## Put the contact points farther apart

I screened the [vented face](CUSHION.md) by dividing its suspension into radial sectors and the backing into independently compressed columns. The first angular mode of a tensioned annulus supplies a correction to the stiffness against tilt. The flat face is rigid and can move vertically or tip. The backing covers a disk of radius 3 mm.

The [central backing](../../../revc/force/evidence/rim.csv) left the range of the small-angle model even at 4 N and a 1 mm offset. Treat estimates above 5° or outside 1.6 mm of edge motion as warnings. Applying an ideal rotational restraint of 1 newton metre per radian kept all 24 cases below 2°. Here the distinction between a rigid face and a skin that conforms locally is important. A patch of skin can follow an object even when a rigid disk would tip.

I moved the backing to eight pads on [a wider radius](../../../revc/force/evidence/rim_spread.csv). These figures take the worst case across two support orientations and both film moduli with a 3 mm contact offset. The extra moment from shear reaches 50% of the normal load times 2.2 mm. There is no lateral slip model in this calculation.

| Support radius | Worst tilt at 4 N | Worst tilt at 10.5 N | Highest nominal post compression | Estimated moving mass before fasteners |
|---|---:|---:|---:|---:|
| 6 mm | over 5° | over 5° | 48% | 102 mg |
| 7.5 mm | 2.54° | over 5° | 39% | 122 mg |
| 9 mm | 1.65° | 4.33° | 35% | 142 mg |
| 10.5 mm | 1.23° | 3.23° | 33% | 163 mg |

The largest option spreads load over a diameter exceeding 21 mm. Eight 1.4 × 0.45 mm ribs connect the 3.5 mm radius centre to the supports. For an assumed modulus of 70 GPa and density 2,700 kg/m³, ideal cantilever bending gives 110 MPa peak root stress. The 0.25 mm lid and ribs total 121 mg. The 4 mm support columns require 28.4 mm² total cross-section at an assumed 2 MPa effective modulus. I assigned a third of that 125 mg to face motion, equivalent to a linear speed distribution above a stationary base. The material can harden, buckle or creep at this compression. A 1 gf off-centre load can already reach a support with the softer film. A calibration that only measures vertical motion at the centre cannot settle either concern.
