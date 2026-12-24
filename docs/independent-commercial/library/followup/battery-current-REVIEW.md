# Review of battery-current.md: the main advice stands, but four numbers and one source reading need correcting

Written 2026-12-23 by a second reader whose job was to attack [battery-current.md](battery-current.md). Reading and hand arithmetic only. Nothing was built, run or measured by us. Project numbers are simulation or estimates.

## Verdict

- **Holds:** ordinary work is small, the many-joint peak sets the parts, no pack should be bought yet, and software should limit power by battery voltage.
- **Wrong or too kind:**
  1. The "half full" column is really a nearly full pack for the large peaks. Eight joints need about **297 A** at half charge, not 242 A. Four strings cannot supply them at all.
  2. The "29 strings" sum forgets the page's own 2 mΩ of wiring. It should be about **48 strings**.
  3. The contactor's margin of 1.6 uses the slow cell resistance. With the fast one it is about **1.05**.
  4. The clamp row "303 W, margin 5.5" compares the wrong thing.
- **Weaker than stated:** "walking is cheap in four independent sources". One source is our own simulation. Another disagrees with itself by up to 2.9 times.
- **The 370 A for 0.2 s in the title is an assumption times a bound.** Nobody has simulated or measured either.

## Corrections, with the sums

**A. "Half full" amps are too low for large loads.**
- The page divides watts by 32.4 V at the drives. It calls that 3.6 V a cell and half full.
- With eight strings (20 mΩ) and 242 A, the sag is 242 × 0.020 = 4.8 V. The pack would have to rest at 37.2 V, or 4.14 V a cell. That is nearly full.
- For a pack *resting* at 32.4 V: V = [32.4 + √(32.4² − 4 × 0.020 × 7,848)] / 2 = (32.4 + √422) / 2 = 26.5 V. Current is 7,848 / 26.5 = **297 A**.
- All joints, 9,093 W: (32.4 + √322) / 2 = 25.2 V, so **361 A**, not 281 A.
- Two joints, 2,112 W: 31.0 V and 68 A, not 65 A. Small loads barely change.
- Four strings (38 mΩ): 4 × 0.038 × 7,848 = 1,193, more than 32.4² = 1,050. No solution exists, so the supply collapses.
- *Type:* estimate. *Confidence:* high for the sum, medium for the resistance. *Affects:* the activity table.

**B. "29 strings" should be about 48.**
- The page allows 5 mΩ in all. Its own method gives 2 mΩ of that to wiring, which leaves 3 mΩ for cells.
- 144 / 3 = 48 strings. At 9 × 48 = 432 cells of up to 70 g, that is about 30 kg, not 18 kg.
- *Meaning:* the conclusion, "no sensible pack", becomes stronger. *Confidence:* high.

**C. The contactor margin is thinner in the first moments of a short.**
- The P42A sheet gives 10 mΩ at 1 kHz and 16 mΩ after 1 s. A sudden short starts nearer the first figure ([fuses](../battery/fuses.md), Terms).
- Eight strings: 90 / 8 + 2 = 13.3 mΩ. 37.8 / 0.01325 = **2,850 A**. Against 3,000 A the margin is 1.05, not 1.6.
- The fuse still acts first: 15,100 / 2,850² = 1.9 ms, against up to 12 ms for the contactor. So the page's last line, "the contactor depends on the fuse", is right for the *normal* case too, not only with the 1.6 times allowance.
- *Type:* maker's specification and estimate. *Confidence:* medium. *Affects:* the contactor table.

**D. The clamp row "303 W, margin 5.5" should go.**
- 303 W is −8.0 A × 37.8 V: power returned with the battery *connected*. The clamp did nothing in that run.
- With the battery cut, the same study logs up to 1,682 W in one clamp (`swing.json`, field `clamp_w`). That is no surprise: a clamp is either off or at V² / R.
- The useful figure is energy. The most one clamp took is 17.4 J (field `clamp_j`), and 24 J in all four. Against 360 J that is a margin of about 20.
- *Type:* our simulation. *Confidence:* high. *Affects:* the clamp table.

**E. The JJN-200 at 687 A is slower than stated.**
- We read Eaton's curve (Technical Data 1025, p. 3) at about 0.5 to 1 s, not 0.3 s. The curve is nearly upright there, so a 10% change in current changes the time several times over.
- We agree with 145 A at 300 s for the JJN-100 and about 45 s at 370 A for the JJN-200.
- *Meaning:* four strings with a JJN-200 is a worse pair than the page says. Its advice against that pair stands. *Confidence:* medium, read by eye.

## Verdict on each finding

| Finding | Verdict | Evidence |
|---|---|---|
| 1. Whole-pack current is already stored | **Correct, with a gap** | We found every quoted value in `ground.json` and `swing.json`. The 41.6 A kick is missing from the activity table. At about 37.5 V, plus 200 W, it is about 54 A half full and 72 A nearly empty: twice the squat |
| 2. X2-N robot, 74 W standing, 128 to 173 W walking | **Numbers correct, meaning doubtful** | See below |
| 3. WANDERER, 453 W | **Correct** | Slides 2, 4 and 7 read directly. 91 kg is derived, and the slides give no mass. The page leaves out slide 5: the sister robot STEPPR used 750 W at 0.15 m/s and 920 W at 0.3 m/s, without springs and without battery weight |
| 4. Unitree G1, 135 W at rest | **Correct, but weak support** | Section III-B says so. In the experiments the robot stood with a safety harness and crane. A second sensor that leaves out most legs and computers still read 120 W, which the paper does not explain. Scaling an electronics load by weight has no physical basis |
| 5. Walking is cheap in four sources | **Overstated** | Three outside sources, not four. X2-N is ambiguous. "Plan on 300 W" is a fair start. "Check 410 W" is too low as an upper check: use 700 W until the X2-N mismatch below is explained |
| 6. The eight-joint peak is what a jump costs | **Numbers correct, title too strong** | 4.5 kW, 0.25 s, 20 V of sag and 23.5 kg are in the paper. That 8.3 kW lands near 7.8 kW is a coincidence of weight scaling. Jump height, gearing and joint count all differ |
| 7. A bought battery may trip | **Right warning, poor comparison** | It compares only times. The other robot's limit was 7,356 W, about 125 A at 58.8 V. Trip current and time must be read together |
| 8. Cells take the braking current | **Correct and useful** | We get the same 40.6 V. The page should add the cell voltage: 37.8 + 139 × 0.018 = 40.3 V, or 4.48 V a cell. TI's example protection stops charging above 4.30 V after 500 ms ([battery report](../battery/REPORT.md), finding 5) |
| 9. Our push result says little | **Correct** | Highest value in the four files is 2.1 A |
| 10. Two walking costs are unusable | **Correct** | Duke's 0.77 and 1.13 found. The G1 paper defines its cost from joint torque times speed. We did not find its 0.41 to 0.62 range again |

### Finding 2: the X2-N table disagrees with itself

- *Claim:* average power times time does not give the energy printed in the same row.
- *Values,* walking on feet, 30.7 kg, energy for 16 m:

| Speed | Average power | Energy printed | Energy / time at that speed | Ratio |
|---:|---:|---:|---:|---:|
| 0.4 m/s | 133 W | 8,505 J | 8,505 / 40 s = 213 W | 1.6 |
| 0.6 m/s | 128 W | 4,926 J | 4,926 / 26.7 s = 185 W | 1.4 |
| 1.0 m/s | 173 W | 8,142 J | 8,142 / 16 s = 509 W | 2.9 |

- *Likely reason:* the runs were ten round trips on an 8 m path, 160 m in all. Turning, stopping and slow stretches would add time. The paper does not say. This reason is our guess.
- *Meaning:* either the robot averaged only about 0.34 m/s (173 / 8,142 × 16), or steady walking at 1 m/s costs more than 173 W. Scaled by weight, 509 W becomes 509 × 1.42 = 721 W for our robot, or 22 A at 32.4 V.
- *Effect:* no fuse or contactor changes. Run time could halve.
- *Source:* [arXiv 2604.21541](https://arxiv.org/html/2604.21541), supplement Tables 6 and 8, read through a page tool. *Type:* measured by the authors, ratio ours. *Confidence:* high for the mismatch, low for the cause.

## Is eight strings the right number?

- **The page gives two reasons. Only one holds.**
- *Cell current:* it calls six strings "over" because 53 A passes the sheet's 45 A. That figure is for *continuous* current. The sheet gives no limit for 0.2 s. So 53 A for 0.2 s is unproven, not forbidden.
- *Voltage:* this is the real reason. Six strings need 3.65 V a cell at rest for eight joints, eight strings need 3.44 V. We get the same figures.
- **But whether eight joints ever peak together is unknown.** In the stored runs we read (`ground`, `swing`, `arms`, `limit`, `push-0` to `push-3`) the highest is 41.6 A, about 1.6 kW, with the trunk held and both legs kicking. That is less than two joints at peak (1.9 kW).
- *Our advice:* call eight strings "the choice if the robot must jump". Call four to six "enough for every run we read". Do not call either one a plan yet.
- *Also missing:* 5 kg is bare cells. Case, links and protection board add to it. The robot model has a 12 kg trunk and names no battery, so check that the pack fits in that weight.

## Checked and found right

- The table's watts to amps at the stated voltages.
- The resting voltages for 4, 6, 8 and 10 strings.
- The 84 A RMS figure, but it rests on an invented rhythm: one burst every 3 s.
- The braking bound of 139 A, and the sinking energy of 128 J.
- The GV24 ratings on pp. 1 and 2 of its sheet, and the P42A ratings on p. 1.
- The average in the example minute: we get 8.4 A. The title says 10 A. Use "8 to 13 A, by charge".

## Experiment cards

| Question | Why it matters | Method | Expected by hand | Would change our minds | Load | Priority |
|---|---|---|---|---|---|---|
| How many joints peak at the same instant in stored motions? | Decides 4, 6 or 8 strings | Rerun the kick and squat at 15:1 with a sagging pack (20, 26, 38 mΩ), log each joint's watts every 1 ms | Under 1.8 kW in total | Over 4 kW | Heavy | 1 |
| Does the supply collapse with four strings? | A drive draws constant power, so sag feeds on itself | Supply model, 32.4 V at rest, 38 mΩ, ramp the load | Collapse at 32.4² / (4 × 0.038) = 6.9 kW | Collapse below 4 kW | Light | 2 |

## Not checked

- An MIT thesis on battery sag in the MIT Humanoid is still unread. The [record page](https://dspace.mit.edu/handle/1721.1/159094) opened, the file was refused. It is the best lead for a measured pack.
- Fuse sizes between JJN-100 and JJN-200, reverse breaking in the GV24, and the TE resistor's joules.
- The last part of the X2-N paper was read only in extracts.
- Two general web searches for a measured squat or jump current in a humanoid found none. This agrees with the page.
