# Blind repeat: smallest joint error two magnetic sensors can detect

Written 2026-12-23 from outside sources and hand arithmetic only. No project page was opened. Nothing here was simulated or measured by us.

## Answer

**Best value: 50 mrad (2.9 degrees) at the joint is the smallest error that is always caught**, for a gear at the loose end (35 mrad play) with the joint sensor calibrated in place. The matching alarm line is about **±25 mrad** from the middle of the play.

- For a tight gear (10 mrad play) the same method gives 25 mrad, with a line at ±13 mrad.
- Likely range over the whole question: **25 to 85 mrad**. The top end is an uncalibrated joint sensor on a loose gear.
- The floor is the play itself. A perfect pair of sensors still needs 10 to 35 mrad.
- Confidence: **high** in the rule, **medium** in 50 mrad (roughly 40 to 60), **low** in any exact false-alarm rate. The weakest inputs are sensor drift with temperature and the gear's own error.

50 mrad is 20 mm at a hand 0.4 m out, and 50 x 15 = 750 mrad (43 degrees) at the motor.

## The rule

Compare the two sensors with one number: `r = joint angle - motor angle / 15 - fixed offset`.

*Play* (backlash) is the free movement of the output while the motor is still. A healthy joint can sit anywhere in its play, so `r` wanders over the full play `B`. I read "10 to 35 mrad" as the total, edge to edge.

Let `E` be all other healthy errors, each side.

- Alarm line that avoids false alarms: `T = B/2 + E`.
- Error that is always caught: `S = B + 2E`. The joint may start at one edge and slip towards the other, crossing the whole play first.
- A slip that starts at the near edge can trip much sooner. That is luck, not a guarantee.

If "35 mrad" means ±35 mrad, `B` is 70 and the answer becomes about 85 mrad.

## Error budget

1 degree = 17.45 mrad. Motor-side errors shrink by 15 at the joint. The joint sensor's do not, so **the joint sensor dominates**.

| Source, each side, at the joint | Uncalibrated | Calibrated (best value) | Basis |
|---|---:|---:|---|
| Joint sensor angle error | 20.9 mrad | 5.2 mrad | F1; 0.3 degrees is my estimate from F1 to F3 |
| Motor sensor angle error / 15 | 1.4 | 1.4 | 20.9 / 15, F1 |
| Gear twist under load | 1.3 | 1.3 | F5, twice the 17.3 N.m load |
| Gear ratio ripple | 1.0 | 1.0 | assumption, F6 |
| Reading the sensors at different times | 1.0 | 1.0 | assumption: 5 rad/s x 0.2 ms |
| Root-sum-square of the above | 21.1 | 5.7 | independent errors |
| Noise allowance | 1.9 | 1.9 | F4 |
| **E** | **23** | **7.6** | |

Working, calibrated: 27.0 + 2.0 + 1.7 + 1.0 + 1.0 = 32.7; square root 5.7; plus 1.9 gives 7.6 mrad.

Adding every error in a straight line is the cautious case. It gives E = 27.5 uncalibrated and 11.8 calibrated.

| Always-caught error S | 10 mrad play | 35 mrad play |
|---|---:|---:|
| Perfect sensors | 10 | 35 |
| Precision ring sensor at the joint (E about 3) | 16 | 41 |
| **Calibrated chip sensor (E = 7.6)** | **25** | **50** |
| Calibrated, straight-line sum (E = 11.8) | 34 | 59 |
| Uncalibrated chip sensor (E = 23) | 56 | 81 |
| Uncalibrated, straight-line sum (E = 27.5) | 65 | 90 |

The ring case replaces 5.2 with 0.44 mrad (F3) and averages noise to about 0.5: root of (0.2 + 2.0 + 1.7 + 1.0 + 1.0) = 2.4, plus 0.5.

## Findings

**F1. An uncalibrated chip sensor can be wrong by over a degree.** AS5047P: ±0.8 degrees at 25 C with the magnet well placed, ±1.0 over temperature, ±1.2 (20.9 mrad) with 0.5 mm offset in x and y. Source: [AS5047P datasheet v2-00](https://www.infineon.com/row/public/documents/24/49/infineon-as5047p-datasheet-en.pdf), datasheet page 7. Maker's specification. Confidence high.

**F2. Calibrating at one temperature does not remove drift.** MA732: 0.7 degrees error at 25 C, 1.1 over -40 to 125 C, and 0.5 degrees (8.7 mrad) of change from 25 to 85 C. Source: [MA732 datasheet Rev 1.0](https://www.farnell.com/datasheets/3437340.pdf), page 5. Maker's specification, read from a distributor's copy; the maker's own page did not load. The drift row is guaranteed by a characteristic test, not a test of every part. Confidence medium. This is why I allow 0.3 degrees, not the 0.03 degrees seen in a laboratory.

**F3. Calibration can cut the error about tenfold in good conditions.**
- A TI on-axis reference design measured 0.28 degrees peak to peak before, and ±0.032 degrees (0.56 mrad) after. Conditions: 0.8 mm gap, 30 rpm; 25 C is stated for the design's tests. Source: [TIDUF97, section 4.3.3](https://ti.com/document-viewer/lit/html/TIDUF97/GUID-567963B0-A755-490C-8819-8DB69397A114). Measured. Confidence high for that board, low for a joint.
- An AksIM-2 ring sensor is typically ±0.025 degrees (0.44 mrad) after self-calibration, and needs 180 to 360 degrees of rotation to do it. Source: [RLS MBD01, issue 07](https://www.rls.si/media/wysiwyg/RLS/datasheet/MBD01_02.pdf), PDF pages 22 to 25. Maker's specification. Confidence high. **Many robot joints cannot turn 180 degrees**, so calibrate before assembly.

**F4. Noise is not the limit.** AS5047P noise is 0.068 degrees rms (1.19 mrad), same page as F1. Averaging 16 independent readings gives 1.19 / 4 = 0.30 mrad. Allowing 6.5 times that gives 1.9 mrad. If a joint sat exactly at its worst edge, 24 joints checked 1,000 times a second would give 8.64 x 10^7 checks an hour x 4 x 10^-11 = 0.0035 false alarms an hour. Requiring several alarms in a row lowers it further. This assumes bell-curve noise, so real interference is not covered. Confidence medium.

**F5. Gear twist is small for a stiff gear.** Neugart-type PLE080, two-stage (includes 15:1): 7.9 to 10.4 N.m per arcmin, backlash under 9 arcmin (2.6 mrad). Source: [Beckhoff PLE080 data](https://infosys.beckhoff.com/content/1033/ag2250_ba/8411886091.html). Maker's specification. Then 17.3 / 7.9 = 2.2 arcmin = 0.64 mrad, or 1.3 mrad at twice the load. A gear with 10 to 35 mrad play is 4 to 13 times looser than this one and may also be softer. Confidence medium.

**F6. No measured ratio ripple was found for a cheap 15:1 planetary gear.** Two searches were made. The nearest numbers are for precision RV reducers at 121:1: 41 to 83 arcsec peak to peak (0.2 to 0.4 mrad). Source: [Applied Sciences 15(2) 943](https://www.mdpi.com/2076-3417/15/2/943). Measured, unloaded. My 1 mrad is an assumption. Confidence low.

**F7. Two encoders do measure play of this size.** A laboratory rig with 20-bit encoders on both sides found 19.05 mrad of play. Source: [arXiv 1802.06246](https://arxiv.org/pdf/1802.06246), section 4.2.3. Measured. It estimates play; it does not test fault alarms. Confidence high.

**F8. Industry uses the same idea but publishes no angle for this case.** SEW's slip monitor needs an absolute window for slack, noise and spring, plus a window that grows with travel. Source: [SEW-Eurodrive manual](https://download.sew-eurodrive.com/download/html/31970060/en-EN/49395399435.html). A manipulator patent sets its limits above the differences seen in normal running: [US 10945799](https://patents.google.com/patent/US10945799B2/en) (first part read). Four searches found no published smallest detectable slip for a robot joint with this much play. Confidence medium.

## What could change the answer

- **Learn each joint's play.** The fixed line for 35 mrad play is wasteful on a 10 mrad joint. Measuring `B` per joint gives `S = B + 15`. Wear then raises `B`, so the line needs a wear margin or a recheck.
- **Use the load direction.** If gravity holds the gear against one side, play is not crossed. The limit falls towards `2E`, about 15 mrad. It fails whenever the load reverses, so it suits a warning, not a stop.
- **Watch slow growth.** A coupling that creeps can be tracked against an average over time. That may find smaller drift, but temperature drift looks the same.
- **Power-up blind spot.** One motor turn is 2 x 3.1416 / 15 = 419 mrad at the joint. If the motor sensor only knows its angle within a turn, a slip of whole motor turns while power is off looks like zero. The joint sensor alone must be compared with a stored position.
- **Shared faults.** A loose joint magnet looks like gear slip. A slip beyond both sensors is not seen at all.

## Experiment cards

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

**Card 1: healthy spread.** Question: how far does `r` wander on a sound joint? Why: it replaces most of the budget above. Method: log both sensors over full travel, both directions, both load signs, cold and warm. Expected: play + 15 mrad. Would change our minds: more than play + 24 mrad, or less than play + 6. Load: hardware. Priority: high.

**Card 2: planted slip.** Question: is a 50 mrad error always caught? Method: add a known offset to recorded data at every point of travel, from both edges of the play, in steps of 5 mrad. Expected: none missed at 50, some missed below 40, with 35 mrad play. Would change our minds: any miss at 50, or any alarm at zero offset. Load: light once Card 1 data exists. Priority: high.

**Card 3: temperature.** Question: how much does a calibrated joint sensor move from 25 to 60 C? Expected: 0.3 degrees (5 mrad). Would change our minds: over 0.6 degrees. Load: hardware. Priority: medium.

## Project file affected

Not checked, because this is a blind repeat. It bears on any page that sets a joint-versus-motor mismatch limit.
