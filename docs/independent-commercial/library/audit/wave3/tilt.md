# Citation audit: wave3/tilt

*2026-12-23. Covers [REPORT](../../wave3/tilt/REPORT.md) and [SOURCES](../../wave3/tilt/SOURCES.md) only. Reading and hand sums. Nothing was run or measured. Robot figures are our simulation or estimates.*

## Result

**Every cited page exists and none that we searched is marked confidential. Five entries need new wording. One matters: the freeze alarm says "three times", but its numbers belong to four equal readings.**

| Checked | Right | Wrong | Could not open |
|---:|---:|---:|---:|
| 50 | 45 | 5 | 0 |

"Wrong" means the entry does not match its source as worded. "Right" is about the citation, not about whether our design will work.

- **Quotes:** all are far under 15 words.
- **Private details:** a search of the area's files for home paths and the owner's name found none.
- **Links:** every relative link in both files leads to a file. Every web link in the two files opened.

## How it was checked

- Data sheets, project pages and code: the cited page or line was read as text.
- Three PDFs were also read as text: Yim 2019, Solo (arXiv 1910.00093) and the Schiaparelli inquiry.
- Other web sources came through a page reader that answers questions. These rows say "reader". Exact wording can differ a little.
- Confidential marks: word search of the local sheets and the inquiry. Web pages were not searched for this.

## Replacement wording for each wrong entry

**W1. REPORT, finding 2, title and value.** The figures 0.02 and 40 s are for *four* equal readings. By hand, for the BMI088 gyro with noise of 4.36 digits:
- Three equal: (0.0919 / 4.36²)³ × 4.5 × 10⁸ readings = about 50 false alarms in 500 h.
- Four equal: (0.0318 / 4.36³)³ × 4.5 × 10⁸ = about 0.02.

The settings are also not those of the board we modelled. The [second reviews](../../wave3/tilt/SECOND.md) found both points too. Replace the title and the first bullet with:

> **2. "Four equal readings in a row" is not a safe alarm for every chip.**
> - *Value:* gyro alone, robot still, 230 Hz bandwidth, 250 readings a second, ±2,000 °/s. Four equal raw readings in a row (three repeats after the first, 12 ms). BMI088: about 0.02 false alarms in 500 h. ICM-42688-P: one about every 40 s. With only three equal readings the BMI088 gives about 50 in 500 h. Requiring gyro **and** accelerometer to repeat makes both negligible. A gyro that freezes alone then needs its own, longer count.
> - *Not the pi3hat's settings:* its firmware fixes ±1,000 °/s and reads 400 times a second by default (`imu.h`). At that rate the BMI088 gyro's filter is 47 Hz (p. 39). Do the sum again for the chosen board.
> - *Noise and digits:* BMI088 p. 10; ICM-42688-P p. 11. We assume a noise bandwidth of 1.57 times the filter's corner.

**W2. REPORT, finding 6, last sentence of the value.** Four of the five carry a chip with a built-in filter, not three. The BNO055 in Open Duck Mini is the fourth. Its program reads only turning speed and acceleration. The papers for Berkeley Humanoid Lite and AGILOped do not say whether the walk uses the chip's own tilt. So the wording proposed in SECOND-1, "three of five use the chip's ready-made tilt", is not supported either. Replace with:

> Four of the five low-cost robots listed in `[sensors](sensors.md)` F1 carry a chip with a built-in filter. Only for ToddlerBot does the code show that the chip's ready-made tilt is used. Open Duck Mini reads only turning speed and acceleration from its chip.

**W3. REPORT, finding 8, value.** The 0.7 m/s has no source in the finding, and it is the speed of a *foot* (STEPPING line 228). The sensor sits on the trunk. Replace with:

> *Value:* the pi3hat fixes ±6 g (BMI088) or ±8 g (ICM-42688-P). Our fastest simulated **foot** landing is about 0.7 m/s (STEPPING line 228). If the trunk took all of it, ±6 g would clip when the knock is shorter than 14 ms (even push) to 22 ms (rounded push). How much reaches the trunk is unknown.

**W4. SOURCES, ICM-42688-P row.** The figures and pages are right. The row leaves out that page 1 describes a pre-production product. Replace the first cell with:

> ICM-42688-P data sheet, DS-000347 rev 1.2 (April 2020), reseller copy, `tilt_icm42688p.pdf`. Page 1 says it covers a pre-production product. A newer revision exists and was not read, so treat its figures as provisional

**W5. SOURCES, BNO08x row, evidence type.** Only the accuracy on p. 49 comes from simulation. The sheet calls its delays measured. Replace the last cell with:

> Maker's specification. Accuracy (p. 49): the maker's simulation from 210 characterised parts. Delay (p. 50): measured by the maker, typical, at 100 and 200 Hz only

## Every citation

### REPORT.md, findings

| # | Where | Source | What the source shows | Verdict |
|---:|---|---|---|---|
| 1 | F1 | robot-stop-logic 88 | Age 8 ms, finite numbers, "inside its limit" with no limit named. No test for a repeat | Right |
| 2 | F1 | `walk.hpp`, `estimate()` | Lines 50 to 52 add up the gyro reading, frozen or not | Right |
| 3 | F2 | BMI088 pp. 9, 10; ICM pp. 11, 12; hand sum | Noise and digits right. Sum is for four readings | **Wrong, W1** |
| 4 | F2 | BMI088 pp. 16, 27 | 24-bit counter, 39.0625 µs a step, accelerometer half only | Right |
| 5 | F2 | ICM pp. 36 to 38 | Time stamp in packets 3 and 4 only | Right |
| 6 | F3 | robot-stop-logic 88, 89 | A stale reading stops the pulse; silence closes all brakes | Right |
| 7 | F3 | ROBOTSTOP 64 | 34 of 39, foot in the air, everything brakes | Right |
| 8 | F4 | `plant.cpp` 38 | Timer starts when the plan's speed is zero; no contact is read | Right |
| 9 | F4 | moteus `bldc_servo_control.h` 529 to 549, 620 | Stopped and fault count as torque off; reported torque is then 0 | Right |
| 10 | F5 | `stepping/__init__.py` 25, 26, 37, 116 | Sole, friction, friction spread, leg height 0.66 m. 6.3 / 0.117 = 54 N | Right |
| 11 | F6 | BMI088 pp. 9, 10 | 0.007° and 0.005° give 0.009°. Heat is "under" 0.2 mg/K, so 0.23° is an upper value | Right |
| 12 | F6 | STEPPING 109 | 0.25°: 23 of 24. The heat drift on top is in the code review | Right |
| 13 | F6 | sensors.md F1, not named in the finding | Four of five carry such chips | **Wrong, W2** |
| 14 | F7 | Frontiers 2023, 5.1 to 5.3 (reader) | VN-100 roll passes 1° after about 80 s at 4 g. 3DM-GX5-15 stays inside at 4 and 8 g. One part of each | Right |
| 15 | F7 | 3DM-CX5 p. 2 | Vibration error 0.03%, standard range ±8 g. 2.4 mg = 0.14°. The sheet does not say "of range"; the report says "if" | Right |
| 16 | F8 | pi3hat `imu.h` (reader) | 6 g for BMI088, 8 g for ICM-42688-P | Right |
| 17 | F8 | `step.cpp` 38 to 40 | Simulated sensor has no range limit | Right |
| 18 | F8 | 0.7 m/s, no source given | STEPPING 228: speed of a foot. The 14 and 22 ms are right | **Wrong, W3** |
| 19 | F9 | arXiv 2412.03462v2, IV-B (reader) | 70.15% plan, 77.12% best estimate, 150 kg, about 12 s, labelled from video | Right |
| 20 | F9 | arXiv 2608.29487v1, V-A, Table I (reader) | 96.1 ± 0.5% with, 90.4 ± 1.1% without, simulation with pushes. Without earlier actions as well: 89.1% | Right |

### REPORT.md, other parts

| # | Where | Source | What the source shows | Verdict |
|---:|---|---|---|---|
| 21 | Change 3 | STEPPING 3; stepping code review, assumption 1 | 22 of 24 finished; no contact check in the program | Right |
| 22 | After review | STEPPING 228; ROBOTSTOP 188 | 427 N; 45.5 kg with 1 kg in each hand = 446 N | Right |
| 23 | Contradictions | robot-stop-logic 88 | As stated | Right |
| 24 | Contradictions | Same, 166, 175 | "Both feet still" names no signal; line 175 says a leg in the air never settles | Right |
| 25 | Contradictions | Same, 215 to 237 | No row for wrong, frozen or late tilt | Right |
| 26 | Contradictions | stop-button 118 | "Fresh answers", not defined | Right |
| 27 | Contradictions | ROBOTSTOP 29 | "Both feet down?" | Right |
| 28 | Contradictions | STEPPING 37; `walk.hpp` 79, 80 | Place is taken when the plan's load starts | Right |
| 29 | Contradictions | STEPPING 56; `step.cpp` 47, 48 | Only orders are delayed. Quote is exact | Right |
| 30 | Contradictions | BALANCE 179; `imu.h` | Page names the BMI088 only; firmware tries both | Right |
| 31 | Objections | robot-stop-logic 63 | Silence may lock a robot that nobody holds | Right |

### SOURCES.md, not covered above

| # | Source | What the source shows | Verdict |
|---:|---|---|---|
| 32 | Yim 2019 | Pitch 1.10°, roll 0.91°; over 300 jumps in 200 s | Right |
| 33 | AGILOped, IV, V (reader) | Pattern-generator gait, adapted and tuned, not learned. Forces from joint torques, no accuracy. $30 | Right |
| 34 | ToddlerBot `IMU.py` (reader) | Reads the chip's orientation. Keeps the last value after an error, no time mark | Right |
| 35 | Walker Tienkung guide (reader) | Cause is "balance correction". Page address says 13, its heading says chapter 12 | Right |
| 36 | Segway manual pp. 67, 57 (reader) | A fault slows it to a stop. Five gyros, two tilt sensors. Use of spares not described | Right |
| 37 | Interlink FSR guide | Not for precision; saturates beyond 10 kg | Right |
| 38 | BNO055 thread (reader) | `orientation.x` jumps; the angle is not named | Right |
| 39 | Upkie and Open Duck trackers (reader) | The items listed in sensors.md F9 exist and concern axes, frames or mounting | Right |
| 40 | Stepping code review | Point 9, the 0.25° note and assumption 1 say what is claimed | Right |
| 41 | ICM-42688-P row | Pages right; pre-production status missing | **Wrong, W4** |
| 42 | PX4 `DataValidator.hpp` (reader) | 100 equal values, added up across axes; 40,000 µs | Right |
| 43 | PX4 estimator guide (reader) | One instance guards against lost data, not wrong data | Right |
| 44 | Solo, arXiv 1910.00093 | 3 N within 3 ms; joint torque about 31 ms. Uses the leg's full force equation | Right |
| 45 | Load-cell shoes, Table II (reader) | 0.022 and 0.023 N, robot standing still | Right |
| 46 | Phidgets 3135 (reader) | $7; 50 kg, 60 kg maximum; no deflection | Right |
| 47 | BNO08x pp. 49, 50 | Figures right; evidence type covers accuracy only | **Wrong, W5** |
| 48 | LSM6DSO pp. 9, 10 | 3.8 mdps/√Hz; ±20 mg; ±1 °/s | Right |
| 49 | Schiaparelli inquiry, 6.3.2, 6.3.3 | About 165° error; flag believed to last 15 ms | Right |
| 50 | "No source is marked confidential" | Word search of the six local sheets used, plus the inquiry: no such mark | Right |

## Not covered

- Citations that appear only in sensors.md, failure.md or feet.md.
- The claim that no published fall was found. It is a search result, not a citation.
- Whether the design advice is good. The [second reviews](../../wave3/tilt/SECOND.md) changed several proposals, including the single blind time of 0.34 s.
