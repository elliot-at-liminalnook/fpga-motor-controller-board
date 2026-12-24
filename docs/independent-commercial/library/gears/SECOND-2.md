# Second look 2 at the gear report: physics and hand sums

Written 2026-12-23. Reading and hand arithmetic only. Nothing was run or measured, and our joint figures are simulation or estimates.

**The report's main advice holds: use a steel output shaft, keep the maker's stage order, and measure play before trusting the model.** Three sums need correcting:

- The aluminium shaft is softer than the report's upper figure. Its top is 1,060 N·m/rad, not 1,239.
- A soft shaft also softens a brake stop. The 84 N·m stop was simulated with a stiffer joint, so the kit's shaft would see less at the same speed. It is at risk only in a fast stop with a strong brake.
- Subtracting twist from the angle check needs a cap. Without one, a faulty drive could excuse its own error.

## Verdicts

| Finding | Change to our design | Verdict | Main reason |
|---|---|---|---|
| 1 | Correct the shaft to aluminium and the joint to 640–760 N·m/rad | **Uphold with correction** | 640–700, for 65 mm free length |
| 1, 2 | Steel output shaft, at most about 40 mm free | **Uphold with correction** | Steel: yes, before brake stops. The 40 mm is not derived for this joint |
| 2 | Kit shaft may twist for good in our hardest stop | **Uphold with correction** | Needs a fast stop. The top torque at the shaft is about 120 N·m, not 105 |
| 2 | Carry the arm on its own bearings | **Uphold** | The maker warns about sideways load; a stop can push with about 210 N |
| 3 | Widen simulated play to at least 35 mrad | **Uphold** | Cheap, and one report already lies outside our range |
| 4 | Subtract expected twist; match sensors at mid-play | **Uphold with correction** | The false stop is real in our own "hard work" job. Cap the subtraction |
| 3, change 5 | Decide what a failed bench mark means | **Uphold, and extend** | The kit's shaft would probably fail the stiffness mark too |
| 5 | Do not compare breaking loads with working ratings | **Uphold** | Catalogue figures checked |
| 6 | Order: motor, 5:1, 3:1, output | **Uphold** | Free, and the maker asks for it. The strength gain is small |
| 7 | Friction law stays | **Uphold** (no change) | Sums agree |
| 8 | Repeat the play test after hours of load | **Uphold** | One hour already tells much |
| 9 | Split "gear slips" into four faults | **Uphold with correction** | Two new cases are enough: slow loosening and jam |

## Details

### 1. Shaft stiffness

The report brackets the hexagon between two round bars, 12.7 and 13.75 mm. The upper bar is too generous. The rounded shaft fits inside a sharp hexagon 12.7 mm across the flats, so it cannot be stiffer than that hexagon.

- Side of the hexagon: 12.7 ÷ √3 = 7.332 mm. Side to the fourth power: 2,890 mm⁴.
- Torsion constant of a regular hexagon: 1.0355 × side⁴ = **2,993 mm⁴**. Source of 1.0355: [note in the OEIS, section on the hexagon](https://oeis.org/A241026/a241026.pdf).
- The 13.75 mm bar gives 3,509 mm⁴, which is 17% too much.
- Check: steel at 79.3 GPa gives 79,300 × 2,993 ÷ 76.2 = 3,115 N·m/rad. That is the 3,100 in `data.py` line 14, so only the material was wrong there.

| Free length | Aluminium, 26.9 GPa | In a row with 1,614 |
|---|---:|---:|
| 76.2 mm | 902–1,057 | 578–639 |
| 65 mm | 1,057–1,239 | **639–701** |

The shear moduli are usual textbook values and were not opened in a source: unverified. The 1,614 comes from a cable-driven leg, so the total remains a guess until card A. Confidence: high on the shaft, low on the joint.

### 2. Will a brake stop twist the kit's shaft?

**At the limit, yes. In an ordinary stop, no.**

- *Yield torque.* 0.577 × 430 MPa × 402 mm³ = 100 N·m; with 480 MPa, 111. I agree with the method. [The encyclopedia page](https://en.wikipedia.org/wiki/7075_aluminium_alloy) gives "at least 430–480" for temper T6, and REV states no temper.
- *Highest torque at the shaft.* The brake slips at 4 × 1.75 = 7 N·m, or 105 at the joint. When the arm drags the slipping brake, gear friction adds to it. With our friction law: (105 + 0.61) ÷ (1 − 0.119) = **120 N·m**. So the report's 105 is too low for the shaft.
- *Torque in a stop.* The motor stops first, then the arm swings on its spring: torque = M + √(M² + K × J × ω²). M is 17.3 N·m, J is 0.18 kg·m². This ignores losses and the time the brake takes, so it reads high.

| Arm speed when the motor stops | K = 1,614 (model) | K = 670 (kit shaft) | K = 1,270 (short steel) |
|---|---:|---:|---:|
| 5.2 rad/s, fastest healthy reading | 108 | **77** | 98 |
| 7.4 rad/s | at the brake's limit | 100 | at the brake's limit |
| 9.2 rad/s | at the brake's limit | 120 | at the brake's limit |

"At the brake's limit" means about 120 N·m. So the kit's shaft reaches its lowest yield figure at about 7.4 rad/s. Our board's speed limit is 10 rad/s, so a runaway can get there.

- *How much lasting twist?* At 105 N·m with the lowest strength, under 1 mrad by a simple yield model (elastic, then constant stress). At 120 N·m, about 15 mrad the first time; repeats in the same direction add little in this model. That adds almost half to the reported play.
- *What steel?* 120 N·m gives 298 MPa of shear, which needs 298 ÷ 0.577 = **517 MPa** yield, before any margin. The report's 452 is for 105.
- *The other side.* Steel makes stops harder on the gear, 98 against 77 N·m in the table. That is still far below the socket's 250 N·m, a still-load figure.

For card A at ±17 N·m the kit's shaft is safe: 17.3 ÷ 402 mm³ = 43 MPa. Measure play with the shaft that will stay, because half of the reported play sits in its fit.

**The 40 mm.** Steel needs 34 to 40 mm to keep 1,270 N·m/rad. But 1,270 comes from knees in a whole-robot study (`topics/ROBOTPACK.md` 127). Nothing asks for it on this joint. Even 65 mm of steel gives 1,063–1,119, about 60% stiffer than the kit's shaft. Write "as short as the build allows".

**Own bearings.** A mass at the hand under 84 N·m pushes on the shaft with 84 ÷ 0.4 = 210 N. At 65 mm that bends it with 14 N·m, or 68 MPa. Shear dominates in the shaft. The reason for bearings is the gear: [the maker says](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings) a sideways load lowers what it can carry.

### 3. Play of 35 mrad

[The post](https://www.chiefdelphi.com/raw/505971/154) says what the report says, without a test method. At the hand it is 0.035 × 400 = 14 mm. Gravity keeps the teeth on one side, so it shows only when the load reverses. Our "person lifts" job does that: 20 N·m up against 17.3 down. Widening the range costs nothing. One post is weak evidence for a middle value, so do not move the 10 mrad centre yet.

### 4. The false stop

**Real, and I could tie it to a job in our own healthy list.** "Hard work" moves 1 rad in 0.3 s while something pushes back (`joint/cases/work.py`).

- Peak acceleration of that smooth move: 5.77 ÷ 0.3² = 64 rad/s². Times 0.18 kg·m²: 11.5 N·m.
- At that moment gravity takes about 16 N·m and the push about 7. Sum: **about 34 N·m**.
- Twist: 34.4 ÷ 701 to 639 = 49 to 54 mrad. Half of 35 mrad play adds 17.5. Sum: **67 to 71 mrad, over the limit of 65.**
- The simpler tuning jobs peak at 24.5 N·m. They give 35 to 38, plus 17.5: 53 to 56 mrad, no stop.
- Check of the method: softest machine 807, 24.5 N·m and 15 mrad gives 45. The simulation's largest reading was 42.

**Correction: cap the subtraction.** The board would take the torque from the drive's own report. At the drive's 60 A that is 74.7 N·m, or 117 mrad at 640. That is more than the whole limit, so a drive with a wrong angle could hide it. Never subtract more than the twist at 35 N·m.

The reported torque also contains friction and the motor's own acceleration. In "hard work" that is about 13 N·m too much, or 20 mrad.

**Steel comes first.** At 1,100 N·m/rad the same sum is 31 + 17.5 = 49 mrad. The present limit then holds, and the program change can wait for the measurement.

### 5 and the bench marks

- I checked the Neugart table at 15:1 (`docs/datasheets/revc/ple.pdf`): PLE060 35 running, 70 maximum, 88 emergency; PLE080 93, 176 and 220. The emergency figure is allowed 1,000 times. The report's comparison is fair.
- The bench play limit is 32 mrad; the reported gear has 34.9. It misses by 3 mrad, less than the uncertainty of that report.
- The bench stiffness limit was 700 when read, and is 650 since a later edit (`topics/BENCHDAY.md` 82). The kit's shaft gives 640–700, on that edge. **So the bought joint may fail two marks on its first day.** Decide beforehand that this corrects the model and does not condemn the gear.

### 6. Stage order

In an 84 N·m stop the 5:1 stage carries 84 ÷ 3 = 28 N·m in the maker's order, and 84 the other way round. The weakest listed part changes from 240 to 250 N·m, only 4%. A second gain: play in the motor-side stage reaches the joint divided by 3. The [assembly guide](https://docs.revrobotics.com/ion-build/build-guides/maxplanetary-gearbox-assembly/neo-and-other-500-motors) asks for the highest reduction nearest the motor. LEGRATIO's "weaker stage" argument against 15:1 falls away.

### 7. Friction

0.609 + 0.119 × 17.3 = 2.67 N·m. Starting torques of 7.4 and 12 N·cm times 15 are 1.1 and 1.8 N·m. Both agree with the report. I did not reread the curves.

### 8. Growth of play

If the reported 15° were plain wear, it gained 262 − 35 = 227 mrad in an hour at 75 N·m. Wear is roughly in step with load, so 17.3 N·m would give 227 × 17.3 ÷ 75 = 52 mrad an hour. That is a worst case, since the cause is unknown. It means the 1-hour reading of card D settles the worst case.

### 9. Fault list

- *Broken path* is already in the list (`gear_broken`).
- *Ratcheting* drops the arm just as our slip does, if its average torque is below 17.3 N·m. It adds no new decision.
- *Slow loosening* is new and useful. A loose joint slips first at peaks, between 17 and 35 N·m, and leaves an offset a board could notice. Our 4 to 14 N·m lies below the load, so the arm always falls at once.
- *Jam* is new. The arm is held and the motor stalls. It tests the current limit, not the brake.

Add the last two. No stop-board part changes.

## Could not check

- Shear modulus and strength from a primary source, and the shaft's temper.
- Peak stress of a rounded hexagon. The round-bar figure may be a few percent off.
- Any real play, stiffness or friction of this gear.
