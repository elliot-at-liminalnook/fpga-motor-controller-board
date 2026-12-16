# Place the light sensor near the centre of the fingertip

**One well placed sensor matched two on opposite edges in a 0.25 gram-force (gf) test.** The same sensor at one edge missed all 60 tries when contact moved. A thin pair of steel springs could supply the flexibility needed to measure the force. The lid, its attachment and the speed of contact are still limiting factors.

## A 1 gf touch moves the centre about 163 µm

Two parallel steel strips form a flexible guide. The fixed and moving ends clamp each strip. They run 9.5 mm horizontally and sit 4 mm apart vertically. Each strip is 1 mm wide and 50.8 µm thick. The face sits 3.5 mm above the middle of the moving clamp. [Sheet stock and mechanical references](SOURCES.md#thin-steel-can-carry-the-light-range) inform this proposal.

With length L, width b, thickness h and elastic modulus E, a straight strip has bending stiffness EI, where I = bh³/12. The pair resists small movements with spring rate 24EI/L³. For 301 steel at 197 GPa this gives 60.24 N/m. A 1 gf load of 9.807 mN divided by that rate gives 163 µm.

Thickness enters three times. The vendor's ±5% thickness alone gives 51.65–69.74 N/m. Stack that with estimates of ±5% modulus, ±50 µm width and ±100 µm free length and the range becomes 45.17–79.37 N/m. At 1.6 gf the corresponding travel spans 198–347 µm. Keep at least 375 µm of central travel in this model and calibrate the assembled spring. A tilted edge can run out of room earlier.

## The steel bends sideways as well

At 200 µm central compression the face shifts sideways about **2.58 µm** as the strips bend. An object gripping that face can resist this motion. A calibration using an unloaded side then misreads the force.

| Load at 3 mm offset, same central compression | Actual normal force | Difference from 1.229 gf centred calibration |
|---|---:|---:|
| No sideways load | 1.2287 gf | −0.00025 gf |
| Side force −60% of the normal force | 1.2101 gf | −0.0188 gf |
| Side force +60% of the normal force | 1.2477 gf | +0.0188 gf |
| Side stiffness 10 N/mm, no slip allowed | 1.2939 gf | +0.0650 gf |

The last row needs a static friction coefficient of 1.98. A less sticky interface would slide. The two 60% cases alone differ by **0.0376 gf**, enough to hide a small commanded step. The [147 equilibrium solutions](../../../revc/force/evidence/foil_cases.csv) include this effect. The moving trials below omit it.

[The nonlinear calculation](../../../revc/force/foil.py) solves both strips at once. It allows bending, length change, centre translation and rotation at the moving clamp. The 135 cases with specified side force cover 40–330 µm compression and the three tolerance stacks. They peak at 128.3 MPa nominal combined bending and axial stress. The largest compressive load is 23.1% of the pinned straight strip's ideal buckling load. These estimates omit residual stress, clamping damage, fatigue, accidental impact and instability in other directions. A high-strength grip must bypass this surface.

Across all cases, tightening the solver tolerance tenfold and starting with 41 instead of 21 nodes changed the result by at most 0.000000016 gf. A separate virtual work check compared stored energy with work of all applied forces and moments using ±10 nm perturbations. The largest residual expressed as force was 0.000028 gf. These checks test arithmetic and equilibrium. The attachment and finished dimensions still require measurement.

## The cap can tilt much more than the steel

The model predicts over 3.95 N·m/rad resistance to rotation in the plane of the strips. In the other direction, bending across the width and twisting the strips give about 0.094 N·m/rad. The attachment can be much softer. A thin 127 µm aluminium top and upright in series reduce an estimated total to **0.00398 N·m/rad**. This uses a 2 mm effective top width over 3 mm, a 4 mm wide upright over 5.5 mm and 70 GPa aluminium. Add a 0.004 N·m/rad joint in series and it drops to 0.0020 N·m/rad. This strip calculation approximates the load path through the plate. It cannot determine the effective width.

The [nominal mass estimate](../../../revc/force/evidence/foil_platform.csv) totals 52.94 mg. It includes the 4.25 mm radius lid, 0.20 mm covering, upright, optical flag, adhesive and the fraction of both strips moving with the tip. The unloaded axial mode is about 170 Hz with the carrier held still. The guide's own weight, real coating losses, alignment, cross-coupling between axes and how to fit the detectors remain open.

## The same 60 moving contacts separate sensor placement from price

Each row repeats 1 → 1.25 → 1 gf with a 4 mm/s approach, the [unloaded guide fit](GUIDE_FIT.md), the [moving-contact model](ROLLING.md) and the independent centre travel check. The support point crosses from 1.5–2.9 mm on one side to the other over 18–62 ms. We varied thickness, dimensions, moving mass, assembly stiffness, detectors and object. We count actual changes, absolute hold, peak, release and calibrated range. The table covers the 60 gradual surfaces in [516 trials](../../../revc/force/evidence/foil_stage_summary.csv). The change error is the 95th percentile of the worse of the two adjustments.

| Reader and condition | Passed | Protective stops | Change error |
|---|---:|---:|---:|
| One optical package 2.8–3.2 mm off centre | 0 | 0 | 0.386 gf |
| One within 0.20 mm of centre | 60 | 0 | 0.032 gf |
| Two opposite packages | 60 | 0 | 0.027 gf |
| Strain gauge behind both supports | 60 | 0 | 0.033 gf |
| Centre sensor with 35% of remaining guide stiffness | 56 | 1 | 0.060 gf |
| Centre sensor with a 3 ms crossing | 38 | 13 | 1.290 gf |

Every failed single-edge trial looked successful by the internal hold and change estimates. The 60 centre successes include five assemblies rejected by the original single-conversion free-space rule. The revised check uses filtered readings and means. An optical package provides [two brightness readings](SHADOW.md) at one location. The independent stop uses a separate path. The combined model assigns the total angular rate above to the moving face, subtracting the two springs' own angular rate from the added guide. It keeps the surface rigid and captures a single tilt axis.

**Only 1 of the 12 abrupt surfaces passed with the centre sensor.** Peak force reached 11.66 gf. Slowing to 0.4 mm/s from a known 0.075 mm gap brought all 12 below 1.34 gf. That shorter gap gives the tool a different task. It requires prior knowledge of distance. [Rebuild the cases](../../../revc/force/README.md#test-a-thin-guide-and-place-the-sensor).
