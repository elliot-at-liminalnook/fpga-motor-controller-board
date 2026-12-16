# A sideways pull changes the squeeze reading

**Use a separate measurement of sideways force even when all you want is the squeeze.** During a 10.5 N hold, pulling sideways by 6.3 N shifted a virtual scale by as much as 1.47 gram-force (gf). The first calculation missed almost the whole error. Accounting for the direction and strength of the pull in calibration brought the 95th percentile below 0.14 gf across 128 simulated instruments. A reference misalignment of just 0.05° erased much of that benefit.

These results isolate one source of error. They assume the object pushes along the defined closing axis. A tilted contact surface, [load history](WEIGHTS.md), [motion](MOTION.md) and [deformation of the fingertip](GRADED.md) need their own error budgets. A true diagonal contact force cannot be decomposed into pressure and shear without knowing the local surface direction.

## The sensor changes shape as it takes the load

Imagine two thin strips joining a fixed end and a moving end. Press down and the ends also move slightly closer together. A sideways pull that tries to separate the ends then opposes the squeeze. A sideways push that helps the ends approach has the opposite effect. If the calculation holds the original geometry fixed, it misses this change in mechanical advantage.

I [modelled two parallel beams](../../../revc/force/beam.py) using published outer dimensions and voltage ranges. The smaller one uses a 7.65 N rating, like the 3132_0. The larger uses the 14.71 N TAL221 scale. The central slot, gauge length, wiring and attachment points are proposals. I adjusted one thickness in each simplified beam to match nominal voltage in an elastic energy calculation. Other thicknesses, hole shapes and strain gauge positions can give the same voltage. These calculations cannot qualify either part.

| Calculation | Smaller beam | Larger beam |
|---|---:|---:|
| Inferred narrowest thickness | 0.529 mm | 1.252 mm |
| Stiffness by beam energy | 297 N/mm | 218 N/mm |
| Stiffness by plane stress | 274 N/mm | 205 N/mm |
| Full-scale output by beam energy, fitted | 0.800 mV/V | 1.000 mV/V |
| Full-scale output by plane stress | 0.798 mV/V | 0.980 mV/V |

The [independent finite element model](../../../revc/force/section.py) used a two-dimensional section, four-node elements, two by two integration points per element, free side surfaces and rigid mounting blocks. It reads extension under four 1.4 mm grids. A [second solver](../../../revc/force/corotate.py) includes finite rotation, the changing moment arm and a strain measure unaffected by rigid rotation. Both use the same assumed material. They cannot test deformation across the width or real clamping.

The larger beam bends 51.13 µm and shortens horizontally by 0.0535 µm at 10.5 N. For quadratic shortening, the incremental slope is twice that shortening divided by the bend. Multiplying by 6.3 N gives **1.34 gf** of expected influence. The [nonlinear calculation](../../../revc/force/evidence/bend_mesh.csv) finds −1.387 and +1.471 gf after centring at that load. The fixed-geometry calculation gives just 0.004 gf worst error. Repeating at 14,336 and 27,104 elements changed the positive result by 0.0014 gf. The smaller beam at 4 N shows up to 0.416 gf from 2.4 N lateral load.

An initial iterative solution lost convergence as the mesh grew finer. The rotating boundary was imposing a spurious radial constraint in the correction step. Including the current end rotation restored convergence. [Tests](../../../revc/force/tests/test_bending.py) check virtual work, rigid rotation, constant strain, applied forces and direct matrix solutions.

## The sideways sensor can be much less precise than the squeeze sensor

For each of 128 sets of gauge positions and gains, I supplied four reference loads at 10%, 36%, 64% and 83% of range. At each load the training set used centred contact, ±2 mm positions and centred pulls in either direction at 40% of squeeze. The test used contact positions 0 and ±3 mm combined with lateral loads of 0%, ±20% and ±60%, applied 7 mm above the reference. I scored the worst error across the 15 test locations and loads for each instrument.

| Signals used | 4 N error | 10.5 N error | 10.5 N within 0.25 gf |
|---|---:|---:|---:|
| Conventional bridge, central calibration | 0.295 gf | 1.707 gf | 0/128 |
| Also measure the sum of the two bridge outputs | 0.194 gf | 1.218 gf | 0/128 |
| Conventional bridge and separate shear | 0.049 gf | 0.139 gf | 128/128 |
| Both outputs and shear | 0.033 gf | 0.078 gf | 128/128 |
| Same fit, shear signal lost to zero | 0.242 gf | 1.534 gf | 0/128 |
| Same fit, shear sign reversed | 0.455 gf | 2.947 gf | 0/128 |

These are 95th percentiles in the [mixed cases](../../../revc/force/evidence/bend.csv), using eight elements through each strip. The fixture has up to 35 parts per million common load error plus ±0.007 gf per point. Gauge position varies ±0.12 mm and gain ±0.5%. I averaged 100 ms in training and 45 ms in the test. I used the earlier converter noise for the difference and 2 µV RMS noise plus up to 5 µV drift for the optional sum. The assumed wiring groups opposing gauges by end. Check the actual internal circuit before expecting this signal.

The simulated lateral reading has up to 0.5% gain error, 0.5% of normal force leaking into it, 5 mN zero error and 3 mN RMS noise before averaging. The scale and offset change independently between calibration and use. The [fit](../../../revc/force/bending.py) uses powers through cubic in the bridge reading, the lateral reading, its square and the product of the readings. **Moment alone cannot separate a changed point of contact from shear.** Losing or reversing the lateral signal must invalidate the correction.

At 10.5 N a 0.05° tilt between the reference and the applied axes can mislabel the load by 0.56 gf from the shear component alone. The shear-corrected 95th percentile rose to 0.689 gf. A fixture that sets the force magnitude accurately still needs to set its direction. As an experimental benchmark, [Fontana et al.](SOURCES.md#force-contact-position-and-unintended-loading) reported about 0.20 gf resolution but 1.02 gf hysteresis and 0.51 gf cross talk in their different ±5 N sensor.

## Beam flexibility barely changed centred grip

The [closed-loop model](../../../revc/force/bench/tendon.hpp) now places a moving mass between the bending beam and the soft face. It integrates four movements together, from the rotor to the object. The bridge reads spring strain. The simulator also tracks damping, acceleration of the intervening mass, actual contact force and work exchanged with the moving hand. The [momentum and energy checks](../../../revc/force/tests/test_instrument.py) use separate balance equations.

For [24 new fingers](../../../revc/force/evidence/trim_beam.csv), beam stiffness ranged from 65% to 145% of the nominal plane-stress estimates. Damping ranged from 0.3% to 2% of critical for the relative mode. The direct beam uses the 1.5 kg data sheet. The ideal 2:1 version uses the wider historical gain tolerance and reflects four times the small beam stiffness. Both include the [temperature and load history fit](WEIGHTS.md). Each count requires [all three pressure adjustments, both directions, absolute holds and release](ADJUSTMENT.md). The turning cases use the [balanced drive](RETURN.md). This comparison excludes lateral forces and keeps total moving mass fixed.

| Measurement path | 4 N still | 4 N turning | 10.5 N still | 10.5 N turning | Turning 10.5 N also within 8 mm |
|---|---:|---:|---:|---:|---:|
| Earlier nominal signal | 24 | 22 | 23 | 20 | 12 |
| Ideal divider | 24 | 17 | 24 | 16 | 8 |
| Direct 1.5 kg signal | 24 | 18 | 24 | 17 | 9 |

At the stronger grip, 16 of 24 stationary fingers with either beam also stayed inside 8 mm. The margin is sensitive to travel, motion and calibration. **An ideal divider is especially misleading.** A [mechanical comparison](DIVIDER.md) shows what a real divider would have to withstand.
