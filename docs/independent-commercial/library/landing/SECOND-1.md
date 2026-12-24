# Second review 1: do the sources say what the report says?

**Yes for almost every number. No for four conclusions drawn from them.** I opened each cited datasheet, paper, patent table, code line and stored result on 2026-12-23. Nothing was run. Project numbers are our simulation or hand sums. Nothing was built or measured.

The four conclusions to correct:

1. **"Shown only for a broken gear" is too narrow** (finding 1). The same stored runs also show it for torque gone and torque stuck.
2. **"No published measurement of a robot leg landing after its drive died" is too wide.** A 220 g robot was dropped with its motor torque switched off, and the results are published.
3. **The hydraulic absorber falls outside its maker's weight range** in the case that gives the good force (finding 8).
4. **"So it needs a clutch" does not follow** (finding 10). It rests on our own 42 A limit.

## Verdicts

| Finding | The change | Verdict | My evidence |
|---|---|---|---|
| 1 | Correct the block's energy claim in LANDCATCH.md line 86 | **Uphold with correction** | `sim.c` line 97 adds force times movement both ways, so 14.2 J is energy kept, not energy in. Sheet p. 101: 34.5 J, 43 J emergency, 46 mm. At 3.0 m/s, torque gone and stuck are also inside |
| 2 | Delay the brake until the leg is still | **Uphold with correction** | Stored results match: 100 of 100 still against 0 of 100, middle peak 443.5 against 606 N. Legs only. The 300 ms value is not settled |
| 3 | No outside proof for the whole plan | **Uphold with correction** | Passive spring on real hardware confirmed. The "nobody published" sentence needs the 220 g robot as an exception |
| 4 | Drop the listed transistor | **Uphold with correction** | Figures 3 and 8 read again and agree. They are on pages 4 and 5, not 3 |
| 5 | Do not count on the drive for shorting | **Uphold with correction** | Code lines confirmed. The gate chip gives up at 8.0 to 8.8 V, well before the 4 V in the code |
| 5 | Give the tie circuit its own stored charge | **Uphold with correction** | Two patents do this. It is one option, and only for transistors that need a voltage to turn on |
| 6 | Test the block cold | **Uphold with correction** | Table 6 confirmed. The planned stiffness range is too small to cover it |
| 7 | Choose the tie resistor per joint | **Uphold** | Motor values confirmed on the maker's page. All sums redone and agree |
| 8 | Simulate the MC600EUM absorber | **Uphold with correction** | Table confirmed. Minimum effective weight is 9 kg, and our case gives about 5.8 kg |
| 9 | Give the damper model a delay | **Uphold** as a stress test | Paper, section 4.1: about 24 ms, small 1214H damper, 280 and 620 g |
| 10 | Reconsider a stiffer knee spring | **Not upheld** as a design change | Hand sum only. The clutch claim depends on a limit we chose ourselves |

## Details

### 1. Block energy

- **The sums hold.** I rebuilt the scaled curve from `fail.py`. Its points are 12.4 mm and 759 N, 24.9 mm and 1,472 N, 31.1 mm and 1,998 N, 34.2 mm and 2,323 N.
- Squeezed 22.4 mm the curve holds 15.1 J at 1,331 N. Squeezed 35.9 mm it holds 40.2 J at 2,496 N. Both match the report.
- **Torque gone at 3.0 m/s is inside too.** `built.json` gives a deepest fold of 85.5 mm, so 20.5 mm of squeeze. The curve holds 12.7 J there. The stiffest block allowed is 1.25 times that: 15.9 J.
- **Torque stuck is inside too:** 85.7 mm of fold, at most 16.2 J.
- **Wrong way is the open case,** as the report says: 32.7 mm of squeeze, at most 36 J against 34.5 J.
- **A caveat is missing.** These sums use the sprung foot. With a stiff foot on a hard floor and a broken gear at 3.0 m/s, the full set reaches 1,996 N and 41.7 mm: 1,996 N x (56.4 J / 3,096 N) = 36.4 J. That is over the rating. At 1.8 m/s the same foot gives about 19 J, which is inside.
- **Suggested sentence:** "With the sprung foot, the block stays inside 34.5 J at 3.0 m/s unless the motor pulls the wrong way."

### 2. Brake delay

- **Confirmed** in `rough.json`, faults in the last 160 ms of flight, 1.8 m/s, torque gone.
- **The report leaves out a price.** With the brake the leg folded at most 27.7 mm and never touched its block. Without the brake it folded up to 69.0 mm and ended low. So the choice is a bouncing leg that stays tall, or a calm leg that ends on its block.
- **300 ms is weaker than it sounds.** `bounce.json`: 48 of 48 still with torque gone, but only 28 of 48 with the motor pulling the wrong way.
- **Legs only.** ROBOTSTOP.md covers all joints. An arm holding a load must not get this delay, because tied windings let it sink (finding 7).

### 3. Published landings

- **The spring paper is right.** Section 3.4 lists compliance ratios 0, 0.37, 0.67 and 1 on hardware. Ratio 1 means a spring and no knee motor torque.
- Two limits: the hardware section does not repeat the 42.5 cm drop height, and the hip stayed under control. The 1.4 m/s is therefore an estimate. According to PubMed, [DOI](https://doi.org/10.3389/frobt.2021.645748).
- **An exception to the report's lead:** [Q8bot, arXiv 2508.01149](https://arxiv.org/pdf/2508.01149), table III. A 220 g four-legged robot was dropped with motor torque disabled. It survived 75 cm in all five positions. At 100 cm gearboxes failed when the bottom or front hit first. With torque enabled they already failed at 75 cm.
- Type: measured, pass or fail only, no forces. Confidence: high for that robot, low for ours, which is far heavier.
- **It does not test our plan.** No windings were reported tied, no brake, no end block. "Nobody shows the whole" still stands. One new search for tied windings in a landing found nothing.

### 4. Transistor

- Figure 8 (page 5): the 175 °C curve ends at 150 A and about 90 mΩ. Figure 3 (page 4): with 0 V on the gate it reaches about 143 A at 10 V. Page 3 holds only the table.
- **"Does not fit" is proven only for a hot part.** At 25 °C figure 8 reaches 200 A at about 40 mΩ. The curves are typical, not guaranteed. The 168 A lasts milliseconds and belongs to the wrong-way fault. With torque gone the peak is 69 A.
- **A stronger reason is missing from the report.** The part needs a steady negative gate voltage to stay open: threshold -14 to -6 V, page 3. Losing that voltage while the drive runs would short a live bridge.

### 5. Shorting through the drive

- `DoBrake` is at `bldc_servo.cc` line 1320. The fault checks are in `bldc_servo_control.h`, in the cited lines. A fault leads to `ISR_DoStopped`, then `DoHardStop`, which powers the gate driver off.
- **The useful voltage limit is the chip's.** TI's DRV8353 table: supply falling, 8.0 to 8.8 V, then all transistors off (section 8.3.6.1).
- **Stored charge:** [US 11,938,628](https://patents.google.com/patent/US11938628B2/en) and [US 9,114,536](https://patents.google.com/patent/US9114536B2) both use a capacitor to turn on shorting transistors. Neither says how long the charge must last for a joint like ours. A normally-on part needs the opposite: a supply to stay open.

### 6. Cold block

- Table 6 at 4.0 mph (1.79 m/s), pounds, -20 °F against 75 °F: 18,500 / 10,000 = 1.85, 13,500 / 8,750 = 1.54, 15,500 / 9,500 = 1.63. Read as extracted text, not from the scan.
- **The report compares force with stiffness.** They are different things. Force over squeeze, from the same table:
  - A: (18,500 / 0.15 in) / (10,000 / 1.30 in) = 16 times stiffer.
  - B: (13,500 / 0.54) / (8,750 / 1.65) = 4.7 times.
  - C: (15,500 / 0.50) / (9,500 / 1.50) = 4.9 times.
- **So the experiment card's 0.25 to 3.5 times stops too early.** Go to at least 5 times.
- **Another plastic.** ACE rates the TR family from -40 to +90 °C and uses a co-polyester. The sheet gives no force curve in the cold. A test is the only answer.

### 7. Resistor per joint

- 17.3 N·m / 15 / 0.083 N·m/A = 13.9 A. With 77.1 mΩ that is 19.4 rad/s at the motor, 1.29 rad/s at the joint. With 27.1 mΩ it is 0.45 rad/s.
- At 4.2 rad/s, bare: 3.49 V x 27.1 mΩ / (27.1² + 12.5²) mΩ² = 106 A, 8.8 N·m, 132 N·m at the joint.
- **Context:** the sensor is rated 100 N·m with a last limit of 150 %. An ordinary brake stop is already 105 N·m by hand. The gear stages held 240 to 290 N·m. So this protects the bench sensor first, not the gear.

### 8. Hydraulic absorber

- Sheet p. 21 confirms 136 J, 25.4 mm, 5 to 10 N, 2° of side load, 9 to 136 kg. Page 20 confirms 0 to 66 °C.
- **The good force needs little energy, and little energy breaks the weight rule.** 510 N x 0.0254 m = 13.0 J. At 2.12 m/s that is 2 x 13.0 / 2.12² = 5.8 kg, below the 9 kg minimum.
- 510 N also assumes a perfectly even force. The 890 N beside it is not a perfect case, so the gain is overstated.
- **Simulate it only with this limit stated, at low priority,** or ask the maker about a softer version.

### 9. Damper delay

Confirmed. The paper gives no build-up time for the larger damper. Use 24 ms as a hard case, not as a property of oil dampers.

### 10. Stiffer spring

- The 620 N sum is right for 8.8 kg and a spring 10 % too stiff.
- **The clutch claim:** 65 N·m against 42 N·m uses 42 A. The maker allows 80 A for 3 s: 80 x 0.083 x 12 = 80 N·m, enough for a short fold. At the 60 A drive limit it is 60 N·m, just short. Heat over many steps would decide, and nobody has added it up.
- Keep it as a simulation idea. It should not change LANDCATCH.md yet.

## Contradictions table

All five quoted lines are in the files as stated: LANDCATCH.md 52, 57, 86, 255 and 273, and RECOMMENDATION.md 114.

## What I did not check

- The scan of table 6, and the end of the longest patent pages.
- A newer ACE sheet. Both sheets are issue 08.2016. A search excerpt of the 04.2018 catalogue gives the same 34.5 J, 43 J and 46 mm.
- Whether the simulation itself is right. I compared stored results only.
- Sources used only in the detailed pages.
