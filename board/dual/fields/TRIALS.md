# Choosing the phase copper

**Engineering trials only.** These boards preceded the final routing
run. Each row refers to the first twelve hexadecimal digits of the board
SHA-256. The review archive's studies/geometry directory contains the
corresponding extracted metal, revision, checks and mesh tables. The same
[solver](README.md) was run on each, with signal tracks held fixed.
Operating current and temperature limits require separate qualification.

## Where heat was being generated

Drive 60 A between the channel 1 phase B high-side source pad and the
shunt, at 100 °C copper. Use the 0.05 mm mesh. Loss includes all layers
and via walls on this net. The smaller number in the last column is the
loss during the separate test from the low-side drain to the same shunt.

| Trial | Board | Geometry change | High side | Low side |
|---|---|---|---:|---:|
| J | 29b138622a2d | Original copper after fixing the battery tongue | 5.24 W | 3.51 W |
| L | fbb163a2196a | Reshape return vias along the low-side source | 5.01 W | 3.27 W |
| K | 8209d7892f3c | L with parallel copper on inner layer 2 | 3.98 W | 2.29 W |
| M | 9b2fb968f06e | K with nine high-side source vias, rejected for 51 clearance violations | 3.57 W | 2.29 W |
| N | d24d4904ece6 | K with six vias clear of the signal crossing | 3.62 W | 2.29 W |

On J, the back-layer cuts gave 0.558 mΩ from Y 21.3 to 32 mm.
The solver gave 0.683 mΩ within that interval at 60 A, 22% above
the cut model. The complete path was 1.457 mΩ. On K only 39.1 A on
average went through the back layer in that region. Comparing back-only
cut resistance with the total path after adding a parallel layer would
give a misleading result. The separate wire side of the shunt still
needs to be included for thermal calculations.

## Current sharing and cost of the change

Two simultaneous 60 A regeneration paths are an intentionally severe
snapshot. On J the front-to-ground-plane segment nearest the low-side
pad took 11.28 A, compared with 3.00 A for equal division among 20.
On K the maximum fell to 5.76 A, using 22 vias per phase. The model
assigns the entire source pad one potential. At the 0.225 and 0.175 mm
meshes the maxima on K were 5.15 and 5.76 A. That local estimate still
moves appreciably with grid spacing even though the corresponding return
resistances changed only 0.32%. Verify current sharing and pad temperature
physically. The positive rail's total loss in this stress case rose from
16.91 W on J to 17.25 W on N. The new inner copper displaces some
battery copper and puts switching voltage under the gate crossing.

N was chosen for a fresh routing trial. The trade is 48 extra drilled
vias on the board, a smaller supply plane and possible added coupling
in exchange for lower source and phase losses. No additional layer,
assembly operation or change to the outline. Recheck both motors, the
supply rails and the switch loops on the regenerated review board.
