# A drop of water can hide half the squeeze

**A single force reading cannot tell how hard wet solids press together.** In our simulated 0.10 gram-force (gf) touch, a small water bridge pulled with 0.082 gf. The controller kept the net force near 0.10 gf. The solid surfaces pushed with about 0.18 gf. These results describe a fixed target and assumed wetting. They do not predict damage to a particular object.

Imagine a spring pushing a part away while a thin liquid neck pulls it back. The sensor behind both feels their difference. So does the object as a whole. A small region under the solid contact carries a larger compressive load. Local stress also depends on contact area.

## A good net force hid too much compression

The [354 trials](../../../revc/force/evidence/wet.csv) start with the [mirrored optical pair](FEATHER.md) and 36 new virtual tools. The control program receives no signal about water. It sees only the ordinary sensors. All 30 gradual contacts passed the previous 0.10 gf test with and without the two main water bridges. All six abrupt contacts failed that test with both bridges and when dry.

| Gradual contact | Median net force | Median solid force | Pass both force tests and fully separate |
|---|---:|---:|---:|
| Dry | 0.102 gf | 0.102 gf | 30/30 |
| 2 mm radius, 8 nanolitres of water, 20° | 0.102 gf | 0.184 gf | 0/30 |
| Same water with a second force equation | 0.102 gf | 0.190 gf | 0/30 |
| 4 mm radius, 256 nanolitres, 50° | 0.102 gf | 0.203 gf | 0/30 |
| 0.4 mm radius, 0.064 nanolitres, 20° | 0.102 gf | 0.119 gf | 28/30 |

Each median uses the final 20 ms before retraction. The added solid force test checks all 50 µs averages in the final 80 ms within 25% of target and no instantaneous compression over 0.15 gf during the trial. A smaller radius and volume reduce the liquid force in this example. Reducing contact area can raise pressure and risks puncture. We did not hold volume or area fixed in that comparison.

## Open farther and verify travel

With the 4 mm radius wet contact, the liquid bridge stretched to an estimated 927 µm. Moving the tool to −0.75 mm gave 784–909 µm of actual clearance. **All 36 had zero solid pressure and remained connected.** Every final 20 ms reading averaged within 0.020 gf of zero in magnitude. The liquid still pulled with 0.0060–0.0076 gf in the final 30 ms.

Changing the retraction target to −1.35 mm gave 1,387–1,510 µm of clearance. All 36 bridges broke, 28.9–30.7 ms after the opening request. Requiring at least 1.20 mm measured travel away from the last hold and the same low force reading rejected all 36 false releases and accepted all 36 deeper releases. The travel check is specific to these volumes, a fixed object and this stage. A light object can follow the gripper. Keep separate object support and release confirmation for a hand.

Slower withdrawal is a trade. With an approximate liquid resistance term, changing the withdrawal command from 35 to 8 mm/s reduced the worst tension from 0.123 to 0.115 gf. Median pulling impulse increased from 8.93 to 32.55 micronewton seconds. It took longer to break the bridge. Changing the model's minimum film gap from 2 to 0.5 µm gave up to 0.136 gf. Treat those peaks as sensitivity to the film model.

## The effect survives two calculations, with limits

The [model](../../../revc/force/wet.py) assumes equal local spherical radii. A liquid bridge forms on first solid contact. Its shape follows the [Bagheri, Roy and Pöschel fit](SOURCES.md#moisture-changes-the-force-at-a-touch) to an equilibrium surface calculation. It keeps the zero-gap attraction during solid compression. With separation, attraction decreases until rupture. A second, simpler capillary equation from Lievano and colleagues changes the force prediction without changing the conclusion. We tested a viscous contribution during separation only, with a finite low-gap cutoff. The simplified corners exclude real roughness, chemical residue, contact angle changes, fluid redistribution, moving contact points and snap-off dynamics. The water does not pre-wet the gap before solid touch.

The equations use 72.74 millinewtons per metre surface tension and 1.0016 millipascal seconds viscosity at 20 °C. A modified Bond number below 0.01 screens for small gravity effects on the drop. The alternative liquid models share the same lumped solid contact law. The proposed capillary force is an added force, separate from that contact law. We kept the same wall stiffness to isolate the effect of liquid.

The native calculation retains contact work, fluid dissipation and both force components at each substep. Integrating the static pull over a whole rupture with independent numerical quadrature predicts 41.57 nanojoules for the smaller main bridge and 246.4 nanojoules for the larger. Every completed separation differed by under 0.023 nanojoules in the **liquid work term**. The original dry test matches exactly. [Summary and comparisons](../../../revc/force/evidence/wet_summary.csv).
