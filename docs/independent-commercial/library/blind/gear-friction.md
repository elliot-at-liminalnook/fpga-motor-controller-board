# Blind repeat: friction torque of a 15:1 two-stage planetary gearbox

Written 2026-12-23 from outside sources and hand arithmetic only. No project page was opened, so this value can be compared with the project's own. Nothing here was measured by this project.

## Answer

**Best value: 2.0 N.m of friction at the output, while turning slowly with 17 N.m of load.** That is about 12 % of the load.

| Quantity at the output | Value |
|---|---|
| Best value | 2.0 N.m |
| Likely range (judged at about 4 chances in 5) | 1.0 to 3.5 N.m |
| Possible extremes | 0.5 N.m (free-running, warm) to 8 N.m (sealed servo unit at 3000 rpm input, 20 °C) |
| Simple split for a model | 1.1 N.m constant + 5 % of the load |

Confidence is **medium** for the best value and **low** for any one gearbox. Three independent bench tests land near 2 N.m or below, but none tested a steel 15:1 unit rated 40 to 60 N.m. Makers' figures for similar units spread by about ten to one.

The split gives 1.1 + 0.05 x 17 = 1.95 N.m.

**What to take away:** treat this as a range to sweep. Friction helps a brake stop a falling arm, so a cautious stopping calculation should use a low value, such as 0.5 to 1.0 N.m. Friction opposes the motor when it lifts, so a lifting or heating calculation should use a high value, such as 3.5 N.m.

## Terms

- **Friction torque at the output:** the torque lost inside the gearbox, expressed at the slow shaft.
- **Efficiency:** useful power out divided by power in. At steady speed, lost torque = output torque x (1 / efficiency - 1).
- **No-load torque:** the torque needed just to turn the gearbox with nothing attached. Seals, grease and bearings cause it.
- **Back-driving torque:** the torque at the output shaft that makes an unloaded gearbox start to turn the motor side.
- **Reflected to the output:** a torque at the input shaft multiplied by the gear ratio.

## Evidence that was measured

### 1. Two-stage planetary, about 19.6:1, on a torque bench: 1.8 to 2.8 N.m

This is the strongest single source. The test varied load, speed and oil temperature. The efficiencies below were read by eye from Figure 3, to about ±0.005.

Ideal output torque is input torque x 19.6. Lost torque is that figure x (1 - efficiency).

| Input torque | Ideal output | Efficiency, 750 rpm, 35 °C | Lost torque at the output |
|---|---|---|---|
| 0.53 N.m | 10.4 N.m | 0.845 | 1.61 N.m |
| 1.06 N.m | 20.8 N.m | 0.895 | 2.18 N.m |
| 1.59 N.m | 31.2 N.m | 0.912 | 2.74 N.m |
| 2.12 N.m | 41.6 N.m | 0.924 | 3.16 N.m |

A straight line through the end points has a slope of (3.16 - 1.61) / (41.6 - 10.4) = 0.050. Its constant part is 1.61 - 0.050 x 10.4 = 1.09 N.m. This is the source of the split above.

Interpolating to 17 N.m of useful output gives these losses:

| Condition | Lost torque |
|---|---|
| 750 rpm input, 75 °C | 1.8 N.m |
| 750 rpm input, 35 °C | 2.1 N.m |
| 1500 rpm input, 75 °C | 2.4 N.m |
| 1500 rpm input, 35 °C | 2.8 N.m |

Limits: the gearbox used oil, not grease. Its nominal input was 5 N.m, or about 98 N.m at the output, so it is larger than the target. The lowest output speed was 750 / 19.6 = 38 rpm. Only the motor-drives-load direction was tested.

Evidence: measured. Confidence: medium, because the values come from a small graph.

Source: Troha and others, "Experimental determination of the efficiency of a compound planetary gearbox", 41st Danubia-Adria Symposium, 2025, pages 57 and 58, Figure 3. [PDF](https://www.das2025.fin.kg.ac.rs/wp-content/uploads/2025/09/26-41DAS2025.057T.pdf)

### 2. Compound planetary robot actuator, about 14:1: about 1.8 N.m

A compound planetary gearbox joins two planets of different size on one shaft. It is not a true two-stage unit, but its ratio is close.

- Measured efficiency was 90.6 ± 0.3 % at higher torque. At 17 N.m, the loss is 17 x (1 / 0.906 - 1) = 1.76 N.m.
- Measured back-driving torque was 0.52 N.m with no load.
- A second design in the same paper gave 87.3 % and 0.59 N.m. Its loss at 17 N.m is 17 x (1 / 0.873 - 1) = 2.47 N.m.

Limits: the gears were 3D-printed plastic. Input torque was taken from the motor command, not from a sensor. The unit has a peak of about 36 N.m, not a continuous rating.

Evidence: measured. Confidence: medium for that unit, low for a steel one.

Source: BiPathCPG paper, arXiv 2611.24142, Figure 6 and the efficiency and backdrivability sections. [PDF](https://arxiv.org/pdf/2611.24142)

### 3. Steel two-stage planetary with a chain, 47.3:1 overall: about 1 N.m near standstill, 4 N.m at top speed

This exoskeleton actuator has 5.17:1 and 4.33:1 planetary stages behind a 2.11:1 chain. Its greatest output torque was 50.9 N.m.

- The fitted no-load drag is 0.96 N.m at zero speed.
- The greatest no-load drag was 4 N.m. The top speed was 330 degrees per second.

Limits: the figure includes the motor and the chain, and the overall ratio is three times the target. It is therefore likely to be high for a 15:1 gearbox alone. It contains no load-dependent part. The speed term of the printed formula does not reproduce the stated 4 N.m, so only the constant term and the stated maximum are used here.

Evidence: measured. Confidence: medium.

Source: Actuators 2021, 10, 203, sections 2.2, 3.2 and Table 2. [PDF](https://par.nsf.gov/servlets/purl/10292972)

## Evidence from makers

### Efficiency figures: 0.5 to 3.5 N.m

| Two-stage unit | Rated output | Stated efficiency | Loss at 17 N.m if that efficiency held |
|---|---|---|---|
| Neugart PLE060, 15:1 | 44 N.m | 97 % at full load | 0.53 N.m |
| Wittenstein SP+ 060, 16:1 | 26 N.m | 94 % at full load | 1.09 N.m |
| maxon GP 52 C, 15:1 | 15 N.m | 83 % maximum | 3.48 N.m |

The PLE060 is the closest match in ratio and rating. Its loss at 44 N.m is 44 x (1 / 0.97 - 1) = 1.36 N.m. Its loss at 17 N.m should then lie between 0.53 and 1.36 N.m, because friction should not rise as load falls. These figures are at each maker's own test conditions, which the pages do not state fully.

maxon says its figure is a maximum that applies at full continuous torque, and that efficiency falls greatly at very small loads. The GP 52 C would also be above its 15 N.m continuous rating here.

Evidence: maker's specification. Confidence: medium that the pages say this, low that it applies at 17 N.m.

Sources: [Neugart catalogue](https://www.orientalmotor.com/products/pdfs/2015-2016/A/Neugart-Product-Catalog-EN.pdf), pages 16 and 17. [Wittenstein SP+ catalogue](https://www.controlsdrivesautomation.com/orgfiles/ZORGF000011/CDA/EnhancedEntries/Wittenstein/Wittenstein%20PDFs/SP%20Plus%20SP%20Plus%20High%20Speed%20Inline%20Gearhead.pdf), page 74. [maxon GP 52 C](https://www.maxongroup.com/medias/sys_master/root/9406825234462/GP-52-C.pdf). [maxon terminology](https://support.maxongroup.com/hc/de/article_attachments/360009582419), item 7.

### No-load figures: 0.75 to 8 N.m

| Unit | Rated output | No-load torque at the input | Reflected to the output |
|---|---|---|---|
| Neugart PLE040 (sold by Beckhoff), 15:1 | 18 N.m | 0.05 N.m at 3000 rpm, 20 °C | 0.05 x 15 = 0.75 N.m |
| Harmonic Drive HPG size 20, 15:1 | 24 N.m | 0.12 N.m to start, 0.11 N.m at 3000 rpm | 1.8 and 1.65 N.m |
| Harmonic Drive HPG size 32, 15:1 | 92 N.m | 0.25 N.m to start, 0.29 N.m at 3000 rpm | 3.75 and 4.35 N.m |
| Beckhoff NPS015, 15:1 | 18 N.m nominal, 51 N.m maximum | 0.29 N.m, speed not stated on the page | 4.35 N.m |
| Wittenstein SP+ 060, 16:1 | 26 N.m nominal, 42 N.m acceleration | 0.5 N.m at 3000 rpm, 20 °C | 8.0 N.m |

The Harmonic Drive table also lists back-driving torque directly: 1.8 N.m for size 20 and 3.7 N.m for size 32. These agree with the reflected starting torques. Interpolating by rating to 50 N.m gives 1.8 + (50 - 24) / (92 - 24) x (3.7 - 1.8) = 2.5 N.m before any load is added.

The Wittenstein figures do not fit together as one constant friction. A drag of 8.0 N.m would mean far less than 94 % efficiency at 42 N.m. The likely reason is that the no-load figure is for a cool gearbox at high speed. That reason is an inference.

A joint that holds or moves slowly turns its motor far below 3000 rpm. The 4 to 8 N.m figures are therefore upper limits for cold, fast running, not the expected value.

Evidence: maker's specification. Confidence: medium. The Harmonic Drive values came from a garbled text copy of a scanned catalogue, and the maker's own older PDF links were dead. Check them against an original before design use.

Sources: [Beckhoff PLE040](https://infosys.beckhoff.com/content/1033/ag2250_ba/8411770123.html). [Harmonic Planetary catalogue copy](https://www.slideshare.net/Electromate/harmonic-planetary-gearheadscatalog), Table 4, page 15. [Beckhoff NPS015](https://infosys.beckhoff.com/content/1033/ag3300_ba/8881782411.html). Wittenstein as above.

## Hand check: tooth friction alone is small

One published range for tooth efficiency is 99.2 to 99.5 % for an outside mesh and 99.5 to 99.8 % for an inside mesh. One planetary stage has both, so a stage's combined figure is 98.7 to 99.3 %.

With the ring fixed, only the fraction (i - 1) / i of the power passes through the teeth, where i is the stage ratio. Assume 15:1 is made of 3:1 and 5:1. The two fractions add to 0.667 + 0.800 = 1.467.

- Low loss: 0.007 x 1.467 = 1.0 %, or 0.17 N.m at 17 N.m.
- High loss: 0.013 x 1.467 = 1.9 %, or 0.32 N.m at 17 N.m.

The bench tests show about 2 N.m. Most of the loss therefore comes from bearings, seals, grease, preload and imperfect teeth. That is why the total depends on the exact product, temperature and speed.

Source for the tooth figures: Berri and others, "Evaluation of aiding and opposing load efficiency for an actuator planetary drive", 2020, results section. [PDF](https://iris.polito.it/retrieve/handle/11583/2837051/412856)

## How the best value was chosen

| Route | Friction at 17 N.m |
|---|---|
| Bench test 1, four conditions | 1.8 to 2.8 N.m |
| Bench test 2, two designs | 1.8 to 2.5 N.m |
| Neugart PLE060 efficiency | 0.5 to 1.4 N.m |
| Harmonic Drive no-load, interpolated, plus tooth friction | 2.5 + 0.2 to 0.3 = 2.7 to 2.8 N.m |
| maxon GP 52 C efficiency | 3.5 N.m |

The best value sits at the slow, mildly warm end of bench test 1. The range runs from the middle of the PLE060 bounds to the maxon figure. The range is a judgement, not a statistical result.

## What remains unknown

- **Direction.** No source opened here gives loss under a 17 N.m load that drives the gearbox backwards. In a simplified sliding-wedge model of a gearbox, backward efficiency is always below forward efficiency ([arXiv 2106.01842](https://arxiv.org/pdf/2106.01842), section II). The size of that difference for this gearbox is unverified.
- **Standstill.** Friction at the moment of starting under load was not found.
- **PLE060 no-load torque.** It was not in the catalogue. Neugart refers readers to its online data finder for values that depend on ratio.
- **Wear and running-in.** Not covered.

Searches used general terms for two-stage planetary gearboxes with no-load torque, efficiency against load, back-driving torque and robot actuators. They found no public bench test of a steel 15:1 gearbox rated 40 to 60 N.m at about 17 N.m. One session of searching does not prove that none exists.

Two printed-plastic actuators in another paper measured only about 60 to 80 % ([arXiv 2510.07197](https://arxiv.org/pdf/2510.07197v1), power efficiency test). The authors blame print accuracy. They were left out of the best value.

## Experiment card

Cards are proposals. None approves a bench test: hardware work needs the owner's decision first.

- **Question:** what is the friction of the chosen gearbox at 17 N.m, in both directions, near zero speed?
- **Why it matters:** the likely range is 1.0 to 3.5 N.m, or 6 to 21 % of the load. It changes both the stopping distance and the holding current.
- **Method:** on a guarded bench, turn the output slowly at constant speed against a known torque, first lifting and then lowering. Use a torque sensor on each shaft. Half the difference between the lifting and lowering input torques, times 15, is the average friction. Repeat at 0, 8 and 17 N.m, cold and warm.
- **Expected by hand:** with 2.0 N.m each way, the input torque is (17 + 2) / 15 = 1.27 N.m lifting and (17 - 2) / 15 = 1.00 N.m lowering.
- **Would change our minds:** friction below 1.0 N.m or above 3.5 N.m, or a clear difference between the two directions.
- **Load:** hardware.
- **Priority:** medium. A maker's no-load and efficiency data for the exact part should come first, because it is free.
