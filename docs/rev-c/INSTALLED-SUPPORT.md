# A second brake uses most of the current left for other loads

**Keep the nine-cell, 12 to 1 combination in the comparison.** At the lowest allowed supply voltage, the 24-motor regional example leaves 3.25 A of unallocated current for two urgent joint commands with the stronger [parked supports](LOAD-PATH.md). A ten-cell, 8 to 1 alternative leaves just 0.25 A. The actual wiring, robot accessories, converters and mechanical load could decide between them.

## Budget for holding the brakes open during motion

The example robot has eight light, eight arm and eight heavy motors. Each arm and heavy joint starts with one motor brake. The alternatives add an independent geared brake and enlarge the primary on either the eight heavy joints or all 16 weight-bearing joints. Which joints need that support depends on the robot. Neither the second attachment nor the brakes are qualified.

| Regional, nine cells and 12 to 1 on heavy axes | Motor brakes | Second on heavy | Second on both |
|---|---:|---:|---:|
| Number of brakes | 16 | 24 | 32 |
| Brake bodies | 6.24 kg | 13.92 kg | 17.36 kg |
| Watts at open coils | 91.2 | 176 | 223.2 |
| Source in ordinary motion | 2,656 W | 2,754 W | 2,808 W |
| Reserved for two urgent requests | 133.25 A | 137.25 A | 139.25 A |
| Stationary release all, calculated | 54.70 A | 87.63 A | 106.43 A |

The same 1,791 W of modeled joint output uses 151 W more at the source with all the second supports. Efficiency drops from 67.44% to 63.80%. The coils take 132 W more and their assumed 90% efficient supplies add another 14.7 W. Most of the rest heats the distribution path. Resizing the existing wires adds only 7 g. **Missing from this estimate** are dedicated coil cables, converters, extra mechanical drag, transmissions, attachment mass and changes to the torques needed to move heavier limbs.

At the same load the commercial example uses 2,802 W with both sets of second supports. This 5 W difference between drives is small compared with uncertainty in the load model. During the full-voltage braking example the regional drive still returns 1.25 kW. A shared energy sink must allow for loss of coil power. No credit for a guaranteed sink follows from these calculations.

## Releasing in groups cuts current more than voltage loss

Model all motors holding the stationary pose. Each brake either draws the power needed to stay open or draws its full pull-in power. Count the two brakes at a joint together. Each group size bounds simultaneous electrical demand. It cannot establish when a mechanical transfer is safe or how long it takes.

| Joints drawing initial release at once | One example at 26.1 V | Reserved across all such selections | At least this much above 24 V before the converter |
|---:|---:|---:|---:|
| 1 | 34.64 A | 38.63 A | 1.73 V |
| 2 | 40.62 A | 44.75 A | 1.65 V |
| 4 | 52.55 A | 57.00 A | 1.58 V |
| 8 | 76.45 A | 81.50 A | 1.56 V |
| 16 | 106.43 A | 111.50 A | 1.54 V |

Releasing two joints together saves 66.75 A of reservation compared with all 16. It gains just 0.12 V of converter allowance. At 23.2 V even the eight-cell source is below the initial coil voltage before cable loss. This case requires a higher minimum voltage, a supply that can raise voltage or a different brake. A voltage drop below 5% cannot guarantee adequate release. Check driver voltage loss and contact timing at the actual source and temperature extremes.

## Compare the alternatives on the same robot

| Regional with both sets of second supports | Eight cells, 8 to 1 | Nine cells, 12 to 1 | Ten cells, 8 to 1 |
|---|---:|---:|---:|
| Low source voltage | 23.2 V | 26.1 V | 29 V |
| Reserved for two urgent requests | 177.88 A | 139.25 A | 142.25 A |
| First adequate voltage with 142.5 A | 28.77 V | 26.10 V | 29.00 V |
| Heavy joint parked capacity in the transfer model | 17.36 N·m | 22.09 N·m | 17.36 N·m |
| Extra voltage for all releases | −1.28 V | 1.54 V | 4.46 V |

The 8 to 1 primary has just 0.08 N·m above the 17.28 N·m parked example. It misses the 20% heavier load. A shift to 12 to 1 comes with [greater sensitivity to play](GEARBOX.md) and [voltage from forced motion](CUTOFF-ROOM.md). Keep the hold after power loss unresolved. These numbers cannot justify operating a loaded robot.

## How to check the comparison

Run `python3 -B -m revc.installed_support`. The [calculation](../../revc/installed_support.py) reproduces 24 [supply baselines](RAIL-CHOICE.md) before comparing [72 installations](../../revc/evidence/installed-support-motion.csv) and [360 release groups](../../revc/evidence/installed-support-release.csv). The [record](../../revc/evidence/installed-support.json) identifies the input versions. In the tables, `none` means no **second** path.

Use the same loaded supply floor, 5% wiring allowance and [branch protection](DISTRIBUTION.md) for every state. Keep 5% of the illustrative 150 A source in reserve. Double the source for the 48-motor comparison. Use the same working torques and two higher demands as in [the supply study](RAIL-CHOICE.md). Do not combine those moving demands with a stationary release.

For each cable take the upper limits of the holding currents and add the largest increases for up to the requested number of joints downstream. Each cable may have a different worst group. Sum their voltage losses along each path. Use these limits only when the drops stay inside the voltage interval used to compute the current bounds. For current permissions round each load upward to 0.125 A before choosing the largest increases. The [tests](../../revc/test/test_installed_support.py) independently solve all 120 two-joint combinations on the nine-cell regional example, check each cable and reject an artificial violation of the drop assumption. The model excludes startup current into capacitance, converter transients, coil-inductance dynamics and qualification of wiring or protection at the peak.
