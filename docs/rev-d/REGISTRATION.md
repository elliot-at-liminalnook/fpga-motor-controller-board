# A turn identifies wiring order, but it cannot identify left

**Propose two motion sensors for four fingers on one stiff rail, with an independent physical mark at one end.** A deliberate movement can check their order after the six static readings. A mirrored harness can still look perfect to itself. An asymmetric physical reference has to break that symmetry.

[Motion results](ORIENTATION.md) · [Commissioning simulation](../../revd/registration.py) · [Initial check](../../revd/evidence/registration.json) · [Fresh comparison](../../revd/evidence/indexed.json) · [Tests](../../revd/tests/test_registration.py)

## Use the existing sensors to identify their own locations

Each stationary face of the calibration already provides one acceleration vector and four apparent weights. Learn how each end sensor predicts all four weights. At rest, both ends measure the same gravity regardless of location. During a turn, one end accelerates more than the other. Estimate how far each pad lies between the two from its force changes. The fitted fraction is the correlation sum of the pad signal relative to the first prediction with the difference of the two predictions, divided by the squared difference summed over time. Subtract each series' mean first so an offset alone cannot establish direction.

Check the nominal and reversed orders separately. Require at least 0.28 gram-force (gf) root mean square separation at both ends, less than 0.24 gf worst channel residual and less than 62% of the alternative's joint error. A trial that saturates, lacks motion or gives an ambiguous result stays held. Even a confident reverse diagnosis is a request to check assembly. It cannot authorize automatic remapping.

In 1,200 simulated four-axis groups at seed 179165413 the initial comparison identified 1,199 reversed endpoint pairs and held one. It still passed **48** groups with interchanged middle channels and **1,199** with all labels mirrored. Two specific changes were then frozen. Require separation on every channel and all four fitted positions within 14% of the 66 mm span, less than half the finger spacing. Also check which bridge sees the existing 100 g verification weight through an independently indexed first station. Require 90–110 gf there and absolute readings under 3 gf elsewhere.

## Confirm on separate assemblies

Seed 21561931, 1,200 starts per row with the usual motion. The same physical devices receive each mapping. The columns count groups that would get clearance from these checks alone.

| Wiring | End comparison | Also fit locations | Also check one physical end |
|---|---:|---:|---:|
| Correct | 1,200 | 1,200 | 1,199 |
| Swap end sensors | 0 | 0 | 0 |
| Swap middle finger signals | 67 | 0 | 0 |
| Mirror both sets of labels | 1,200 | 1,200 | 0 |
| Duplicate an end reading | 0 | 0 | 0 |

The 95th percentile largest location error for correctly wired groups was 2.71 mm. This identifies order, far short of the [optical displacement precision](OPTICS.md). Deliberately reverse the weight fixture as well and **1,199 mirrored units pass**. A mark extracted from the same reversed wiring cannot safely select the station. The preferred concept is a physically asymmetric seat with a loaded feature possible at one end only. A missing or mirrored weight check stays a fault. This does not prove motor direction, force span or installation under load.

## An unsuccessful gesture must remain inconclusive

Model 0.6–1 radian turns taking 0.25–0.36 s around a varied axis near the normal to the fingertip row and closing direction. Include common translation, individual 0.6 mm placement variation, 0.106 gf force noise, 1.8 milli-g motion noise, residual 26 Hz vibration of 6 µm and 0.6 ms timing scatter. Use 143 readings over 0.46 s, or 0.81 s for the slow case. A local linearization of the unloaded sensor predicts weight. The setup assumes 3 gf standard deviation for the indexed force and 0.25 gf readout scatter. These are proposed scenarios. The time, feasibility and cost of implementing the index in the existing fixture are open.

Only 776 correct groups cleared with unrestricted rotation axes, 205 when taking twice as long and none with pure translation. An added 0.1 mm vibration or 1.5 gf stray contact held every group in the test. Changing the mass on one finger by 25% still cleared 410. Keep the independent requirement to recalibrate after changing a tip. Measure gesture rejection and novice setup time before using any of these numbers to update assembly yield.
