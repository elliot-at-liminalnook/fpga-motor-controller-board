# Review of the tilt and foot pages

*2026-12-23. Attacker's review of [sensors.md](sensors.md), [failure.md](failure.md) and [feet.md](feet.md). Reading and hand sums only. Nothing was run, built or measured. Project numbers are simulation or estimates.*

## Verdict

**Most quoted numbers are on the cited pages. Six conclusions that would change the design are not safe as written.**

1. **feet.md: knee torque alone cannot give the load on a foot.** The page fixes the point where the floor pushes. Our balance program moves that point. With full weight near the toe, the knee estimate reads about 20 N, which the page's own table calls "AIR". Use hip, knee and ankle torque together.
2. **failure.md: the "three equal readings" alarm depends on the chip.** It works for the BMI088. With the quieter ICM-42688-P at ±2,000 °/s, a robot standing still would raise a false alarm about every 100 s, by hand.
3. **failure.md: "everything freezes" is worse than stated.** Our filter keeps adding up the frozen turning speed. The 0.34 s holds only if the trunk was not turning when the sensor froze.
4. **failure.md: "close the brakes" when tilt is lost breaks our own rule 6.** That rule wants somebody holding the robot first.
5. **sensors.md: "a cheap raw chip is good enough" is not shown by the robots it lists.** Four of the five carry a chip with built-in fusion, which its own change 1 says to avoid. The code shows only ToddlerBot using the ready-made tilt. *(Count corrected after the citation audit.)*
6. **sensors.md: vibration was dismissed too early.** The data sheet it cites gives an accelerometer shift under vibration. The page says no such figure was found.

**What stands:** a frozen sensor passes requirement 14 as written. A stopped moteus reports zero torque. "Both feet down" in our simulation is a clock. Mounting error matters far more than noise.

## Terms

- **Push point:** where the floor's push acts under the sole.
- **Lever:** the sideways distance from a joint to that push. Torque is push times lever.
- **Digit:** the smallest step a sensor can report.
- **Fusion:** the program that joins gyro and accelerometer into one tilt.

## Claims checked

Evidence marked *reader* came through a page-reading tool, so check wording before quoting it. Everything else was read directly as text or code.

### sensors.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| F1 | Five robots walk with cheap sensors | **Corrected** | Prices, chips, 364 m and 38 falls are right (*reader*). But "these robots use learned controllers" is wrong for AGILOped: its gait is a hand-written pattern generator (arXiv 2509.09364). That paper does not say the BNO085 feeds the gait |
| Answer, change 1 | A raw chip with our own fusion is enough | **Not shown** | Berkeley Humanoid Lite, AGILOped and ToddlerBot use BNO08x parts. ToddlerBot's code asks for the chip's ready-made orientation (*reader*). Berkeley Humanoid uses a raw chip but does not say how it is fused. The best result in F5 also came from closed fusion |
| F2 | Noise gives about 0.009° | **Upheld** | Sum repeated. BMI088 p. 9 gives the 160 and 190 µg per √Hz **at ±3 g only**. The page recommends a wider range without saying so. The LSM6DSO rises from 70 to 110 between ±2 and ±16 g (p. 9) |
| F3 | Heat "uses most of" the 0.25° | **Refuted as a heading** | The 0.23° of heat is already inside every simulated run. The 0.25° is extra. The [code review](../../code-studies/stepping.md), line 90, warns against counting it twice. The text under the heading says it correctly. The sums are right |
| Table, 3DM-CX5 | Zero change with heat: "–" | **Corrected** | Page 2 gives "offset error over temperature" of 0.06% and 0.04% (typical). If that means per cent of range: 4.8 mg (0.27°) and 0.12 °/s. The accelerometer figure is no better than the BMI088 over 20 K. This *supports* change 2 |
| Table, 3DM-CX5 | 0.25° "moving" | **Corrected** | Page 2 gives ±0.25° RMS (typical) and does not say moving or still |
| F4 | BNO08x 1.5° still, 2.5° moving; simulated from 210 parts | **Upheld** | Sheet p. 49, "Gaming Rotation Vector" row. BNO055 p. 24 and the VN-100 page (*reader*) also agree |
| F5 | VN-100 passes 1° after 80, 40 and 20 s | **Upheld, wording corrected** | *Reader*. This is **roll**. At 4 g, pitch left its limit in only one of three runs. BNO055 roll was better than the VN-100's. "Gentle bouncing" in the summary is wrong: 4 g peaks at 1.9 m/s |
| F5 | Hopping robot: roll 1.10°, pitch 0.91° | **Refuted: swapped** | The paper gives pitch 1.10° and roll 0.91° |
| F6 | BNO08x can break the 8 ms rule | **Upheld at 100 and 200 Hz only** | p. 50: 6.6 and 3.7 ms, typical. The same page allows 400 Hz for this output, with no delay given. So the part is not excluded, only unverified |
| F7 | The pi3hat fixes ±6 g or ±8 g, no clipping check | **Upheld** | `imu.h` (*reader*). It also fixes the gyro at ±1,000 °/s |
| F7 | Clipping times | **Corrected: too short** | The sum assumes a perfectly even push. A half-sine knock peaks at 1.57 times its average. At ±6 g, 0.7 m/s then clips below 22 ms, not 14 ms |
| Change 3 | "At least ±16 g" | **Corrected** | The BMI088 has ±3, 6, 12 and 24 g (p. 9). For that chip this means ±24 g |
| F8 | Two robots reuse old readings silently | **Upheld** | Both files (*reader*) |
| F9 | Wrong axes are the commonest fault | **Weak** | The Upkie items exist (*reader*). Item 536 concerns a position in a simulator. A few trackers cannot rank causes |
| F11 | Vibration is "probably harmless"; accelerometer shift "not found" | **Refuted in part** | The 3DM-CX5 sheet, p. 2, same line as the gyro figure used: accelerometer vibration rectification error 0.03%. If that is of ±8 g: 2.4 mg = 0.14°, over half of our 0.25°. The sheet gives no test level. The BMI088 sheet gives no figure |
| F12 | Skipping footfalls can tilt the answer by 2.6° | **Upheld as a sum** | Repeated. True only for steady, repeating steps, as the page says of its invented step |
| F13 | A soft floor did not harm tilt on HyQ | **Upheld** | *Reader*. Plots were left out of the paper |

### failure.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| Sum A | 0.34 s from 10 mm on one foot | **Upheld as a sum, too kind as a fault time** | Matches [ROBOTSTOP](../../../topics/ROBOTSTOP.md). See objection 3 |
| Sum B | 16 mm per degree; 37 mm if sudden | **Upheld** | Checked against `walk.hpp` lines 52 and 83. The two parts do add, not cancel |
| Sum C | Frozen gyro at 10 °/s: 1.8° after 0.2 s | **Upheld, slightly kind** | Later the trust gate also weakens the pull back. The frozen rate also feeds the trunk damping (`Kd`), which the page leaves out |
| Sum D | One bad cycle: 8°, kept for about 3 s | **Upheld for ±2,000 °/s** | About 4 to 5° should remain after 2 s, by hand. The pi3hat's ±1,000 °/s halves the error |
| Table | "Nobody" notices a full-scale jump | **Corrected** | Requirement 14 already asks for numbers "inside its limit". It gives no value. A limit set below full scale would catch it |
| Sum F | Unstable at 0.14 s of delay | **Upheld** | Repeated: 1.133 / 7.95 = 0.1425 s. It ignores filter and leg delays, so the real limit is lower |
| Answer 2 | 34 of 39 fell when everything braked in mid step | **Corrected** | True, but one joint had **also** stopped in those runs ([ROBOTSTOP](../../../topics/ROBOTSTOP.md), "At the moment of the stop"). The specification says so under requirement 15. Nobody has simulated "tilt lost, all joints healthy". feet.md has the same gap |
| Proposal 4 | Tilt gone, both feet down and still: close the brakes | **Conflicts with our rule** | Rule 6 of ROBOTSTOP: only once somebody holds or supports the robot. All 24 braked robots fell to a 10 N·s bump from at least one side. The "0 of 80" robots had good tilt until the stop |
| F1 | A frozen sensor passes requirement 14 | **Upheld** | Specification line 88: age, finite, limits. No liveness test |
| F2 | PX4 flags 100 equal values, counted across axes; 40 ms time-out | **Upheld** | Header and `put()` (*reader*). For the gyro and accelerometer it leaves the default threshold in place |
| F3 | PX4: several estimators can find stuck data | **Upheld** | Guide (*reader*) |
| F4 | Unitree example never checks age after the start | **Upheld** | *Reader*. Ours too: `Sense` has no fresh mark for the body sensor |
| F5 | Three repeats: about 0.01 false alarms in 500 h | **Upheld for the BMI088, refuted as a general rule** | See objection 2 |
| F6 | Schiaparelli: 165°, 15 ms | **Upheld** | Inquiry report: event list f, root causes, 6.3.2 and 6.3.3 |
| F7 | BNO055 orientation jumps | **Weakened** | The thread names `orientation.x` in a mode that also uses the compass (*reader*). It does not show that tilt jumped. One user; the wiring was suspected |
| F9 | A humanoid can *walk* without a tilt sensor | **Corrected** | 96.1 and 90.4% are right (*reader*). It is a manipulation paper. Its hardware evidence is balance and push recovery. Whether the robot's own lower layer still used its sensor is not stated |
| F10 | 3.7% per 10 ms; 10, 10 and 3 of 12 | **Upheld** | *Reader*. The delayed signal was the push estimate, not tilt |
| F11 | Romeo and Toro delay limits | **Upheld** | Romeo tables (*reader*); Toro section VII. The table leaves out that Romeo's small local loop also balanced at 90 ms. Toro's stop above 120 ms came from arm motion, not from balance |
| F13 | A commercial humanoid has a routine for *drift* | **Corrected** | The guide says the data "requires balance correction" (*reader*). It does not mention drift |
| F14 | Segway uses its spare sensors to end the ride | **Inference, not in the source** | Pages 57 and 67 (*reader*): all sensors are watched, and a failure starts a slowing shutdown. The use of spares is not described |
| F15 | Two sensors do not find half a degree of drift | **Upheld** | Sum repeated. Two equal chips on one board also warm together |

### feet.md

| Finding | Claim | Verdict | Evidence |
|---|---|---|---|
| Answer 1, sums 1 and 2 | Knee torque tells half the weight from none, within ±49 N | **Refuted as written** | See objection 1 |
| Sum 2, last point | "The hip and ankle help little" | **Refuted** | Ankle torque is what removes the unknown push point. The Solo test in finding 3 used the whole leg: force from all joint torques |
| Sum 4, change 4 | Two feet must add up to 427 N | **Corrected** | 427 N is the empty robot (43.5 kg). With 1 kg in each hand it is 446 N, as failure.md uses. The check needs the payload |
| F1 | Mini Cheetah: 71.3 / 85.1 / 98.2% | **Upheld** | Table 2 (*reader*). The torque was the command, as the page says |
| F2 | 77.12 against 70.15% on a 150 kg walker | **Upheld** | Section IV-B. Without its smoothing model the method scored 76.10% |
| F3 | Switch 3 ms, motor current 31 ms | **Upheld** | Text beside Fig. 8. Both are delays against a force sensor on a test stand |
| F5 | A stopped moteus reports zero torque | **Upheld** | `bldc_servo_control.h` lines 529 to 552 and 620 to 622 |
| F6 | "Both feet down" is a clock | **Upheld** | `plant.cpp` line 38 reads only the plan's speed. `walk.hpp` lines 79 to 80 use planned load |
| F7 | Shoe cells: 0.022 to 0.023 N error | **Upheld, but static** | *Reader*. The robot stood still for 8 s at a time. This says nothing about landing |
| F8 | Film sensors end at 20 N | **Corrected** | The cited guide shows the 402 part to 10 kg (about 98 N) and saturating beyond that. "Not suitable for precision measurements" is on page 3. Precision, not range, is the reason to refuse them |
| F10 | 50 kg cell, $7, 60 kg maximum | **Upheld** | *Reader*. Deflection and life are not given |
| F11 | Three groups avoid foot sensors | **Corrected** | The 2026 study covers quadrupeds only, and uses encoders **and** a body sensor. So it is not "encoder-only" |
| F13 | SURENA IV: 7 cm, 1 cm obstacles, 3° | **Upheld** | *Reader* |
| F15, F16 | 200 N best threshold; 64 to 93% on slippery floors | **Upheld** | *Reader*. Both are simulation |

## The main objections, with the sums

### 1. The knee estimate needs the push point

- The knee is 0.117 m ahead of the ankle. The page puts the push 0.030 m ahead of the ankle, so the lever is 0.087 m.
- Our balance program may move the push by 90 - 6.75 = 83 mm forward or back inside the sole (`stepping/__init__.py`, `HALF` and `edge`).

| Push point, ahead of the ankle | Knee lever | Knee torque at 427 N | Load the page's method would report |
|---:|---:|---:|---:|
| -53 mm (heel) | 170 mm | 73 N·m | 834 N |
| 30 mm (middle) | 87 mm | 37 N·m | 427 N |
| 50 mm | 67 mm | 29 N·m | 329 N |
| 113 mm (toe) | 4 mm | 1.7 N·m | 20 N |

- **A shift of only 20 mm costs 23%.** That is larger than the friction error on the page at full load (±87 N of 427 N, or 20%).
- **The fix:** ankle torque is push times its own distance ahead of the ankle. Knee plus ankle torque is then 427 × 0.117 N·m for *any* push point, as long as the floor pushes straight up.
- **Sideways push still leaks in.** 10 N along the floor adds about 10 × 0.33 = 3.3 N·m, or 28 N of load error at a 0.117 m lever. Hip torque is needed to separate it.
- **So:** solve for the push with all three pitch joints, and add their friction errors. Expect a larger error than ±49 N at half load. Nobody has worked it out.
- Experiment card A in feet.md should use this method, and should move the push point on purpose.
- **What survives:** the advice to put load cells in the sole gets stronger, not weaker.

### 2. The freeze alarm depends on the chip

Same method as finding 5 of failure.md: 230 Hz bandwidth, 250 readings a second, robot standing still.

| Chip and range | Noise, in digits | Three equal readings in a row, all three gyro axes | False alarm about every |
|---|---:|---:|---|
| BMI088, ±2,000 °/s | 4.4 | 2 × 10⁻¹¹ | thousands of hours |
| ICM-42688-P, ±2,000 °/s | 0.87 | 4 × 10⁻⁵ | **100 s** |
| ICM-42688-P, ±1,000 °/s (as on the pi3hat) | 1.7 | 8 × 10⁻⁸ | 15 hours |

- *Steps for the second row:* 0.0028 × √(230 × 1.57) = 0.053 °/s. One digit is 0.061 °/s. One axis repeats 1 / (2 × √π × 0.87) = 32% of the time, all three 3.4%, three times running 3.8 × 10⁻⁵.
- **Why it matters:** sensors.md lists this chip as the quieter one, and the open board may carry it.
- **Cheap fix:** require all six values to repeat, gyro and accelerometer. By hand that makes false alarms negligible for this chip too. It then misses a fault that freezes the gyro alone, so that case needs its own, longer count.
- Noise from the data sheet. Real noise is not perfectly random, so card T7 in failure.md is still needed.

### 3. A full freeze also adds false tilt

- `estimate()` in `walk.hpp` adds up the gyro each cycle. A frozen gyro at 10 °/s keeps adding, and the frozen accelerometer pulls towards the old direction. That is sum C on top of sum A.
- False tilt reaches 0.76°, the page's own sideways limit, after about 0.08 s.
- If the false tilt pushes the wrong way, a hand sum gives roughly 0.2 s to the edge from 10 mm, not 0.34 s. In the other direction it helps.
- How fast our trunk turns in a normal step is unknown. failure.md says so too.

## Contradictions between the files

| Topic | One file | Another file | Which to use |
|---|---|---|---|
| Closing brakes with "both feet down" | failure.md, proposal 4 relies on it | feet.md: nobody knows it today | feet.md. The proposal needs a real load signal first |
| Number of tilt sensors | sensors.md designs for one | failure.md asks for two, plus perhaps one per foot | Open. One page should decide |
| Robot weight | feet.md, sensors.md: 427 N | failure.md: 446 N | Both: empty, and with 2 kg in the hands |
| Gyro range | failure.md: ±2,000 °/s | The board in sensors.md is fixed at ±1,000 | State the range beside every sum |

**Contradictions claimed with our main pages:** I opened the cited lines. They are real, with two limits. BALANCE line 185 (0.2 against "under 0.2" mg per K) is harmless. The claim that later pi3hat boards carry the other chip rests on the firmware; I did not check the board history.

## Contrary evidence they missed

- **Reports of BNO08x sensors that stop giving data exist.** One user's sensor stopped being readable after ten minutes to over an hour, and restarting the bus did not help ([Nordic forum](https://devzone.nordicsemi.com/f/nordic-q-a/110725/the-twi-master-driver-bno085-obtains-invalid-data-for-a-period-of-time)). Another stopped within seconds ([Arduino forum](https://forum.arduino.cc/t/esp32-bno085-data-stops-displaying-on-serial-monitor/1364490)). *User reports, no cause found, not robots; low confidence.* ToddlerBot reads this chip over the same kind of bus. This is the fault failure.md worries about.
- **Humanoids do estimate floor force from joint torque on hardware.** AGILOped shows contact forces from joint torques while walking on artificial grass (arXiv 2509.09364, Fig. 6, *reader*). It uses the whole leg, and gives no accuracy that we saw.
- **Frozen, offset and drifting *foot* sensors have been studied.** A simulated humanoid found and replaced such signals from its weight centre, leg angles and body sensor ([Hashlamon and Erbatur](https://research.sabanciuniv.edu/23697/1/06606340.pdf), abstract). *Simulation by others.* It fits feet.md's "design the check first". It also needs a working body sensor, so the two checks are not independent.
- **Vibration can shift an accelerometer a lot.** Search extracts from two Analog Devices articles mention shifts of about 100 mg at 1 g rms in one example, and 0.2 g on an unnamed sensor on a drone. *Unverified: neither article would open. The maker sells a competing part.*
- **Falls blamed on a tilt sensor:** two more general searches found none on a legged robot. The "none found" statement stands.

## What I would change first

1. feet.md: replace the knee estimate with a whole-leg estimate, and redo the error table.
2. failure.md: make the freeze alarm use six values, and name the chip and range.
3. failure.md, proposal 4: add "and somebody holds the robot", or simulate it (its card T2).
4. sensors.md: withdraw F11's "removes a worry". Add vibration to card E.
5. sensors.md: say that no robot on the list proves our raw chip and our filter. Card E is that proof.
6. Fix the swapped roll and pitch, the F3 heading, the 3DM-CX5 row and the "learned controllers" sentence.

## What I did not check

- The Berkeley Humanoid Lite sensor comparison, EVAL-03, MEVITA, the K-Scale change, the Open Duck tracker, and the ArduPilot and MicroStrain pages.
- The two drone failures in failure.md finding 7, Stepan's paper itself (I only repeated the √2 / ω sum), and the DARPA contest paper.
- In feet.md: the Cheetah 3 abstract, the Camurri table, the self-calibrating shoes, the film sensor on a quadruped, and the Unitree, Spot and Open Duck files.
- The BNO055 mounting guide, and the newer ICM-42688-P sheet. The copy read is revision 1.2.
- The simulated fall counts. I compared them with our pages and did not re-run anything.
