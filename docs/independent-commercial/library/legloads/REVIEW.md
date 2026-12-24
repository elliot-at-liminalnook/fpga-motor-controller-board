# Review of the leg-load pages

**Most printed numbers are really in the sources. Several conclusions drawn from them are too strong.** Do not use the three pages to settle eight or nine cells yet.

| Page | Verdict |
|---|---|
| [walking.md](walking.md) | Best of the three. Its main shape holds: high torque when slow, low torque when fast. Its stair torque is one robot's style, not a requirement |
| [recovery.md](recovery.md) | Sources hold. It leaves out the ankle, which brakes harder than the knee in a landing |
| [choice.md](choice.md) | The hand sums are right. Two headlines are not: "at least 50% speed to spare", and "a catching step decides the cell count" |

**The five objections that matter**

1. **"At least 50% to spare" rests on human knees.** walking.md says not to size a robot that way. The real robot on stairs in walking.md leaves eight cells about 5 to 13%, not 50%.
2. **All three pages leave out the torque that spins up our own rotor in a fast step.** By hand it adds about 20 to 35 N·m in a hard catching step. The step then runs out of torque on a bad day, whatever the battery.
3. **"One 15 cm stair needs about 94 N·m" is one robot's way of climbing.** A robot with joint torque sensors climbed 18 cm steps at a level that scales to about 58 to 68 N·m for us. No page found it.
4. **The ankle breaks the 647 W match.** The table used for the knee gives 726 W at the ankle for the same scaled landing.
5. **"Full, nine is slower" is not shown.** It needs a pack that hardly sags.

Written 2026-12-23. Reading and hand arithmetic only. Nothing was run or measured. "By eye" means read from a graph.

**Terms.** *Bad day:* motor 10% weak, 30% more winding resistance, double gear friction. *Rotor inertia at the joint:* how heavy the motor's spinning part feels through the gear. It grows with the ratio squared. *N·m/kg:* joint torque divided by body mass; multiply by 43.5 for our robot.

## Claims checked

| File, finding | Claim | Verdict | Evidence |
|---|---|---|---|
| walking 1 | Adam Lite ranges: knee -129.4 to 46.1 N·m, -7.5 to 11.2 rad/s; hip roll 128.9 | **Upheld** | Printed in [Fig. 9](https://arxiv.org/html/2509.12858). All ten panels read |
| walking 1 | Average heating torque (RMS): knee 35.7, hip roll 45.4 N·m | **Upheld** as a sum | Printed means and spreads agree |
| walking 1 | "105 N·m at 2 to 3 rad/s" | **Corrected** | Torque and speed have opposite signs there, so the knee is braking. When pushing, the high points lie at 0 to about 2.5 rad/s |
| walking 1 | Source is consistent | **Corrected** | The paper's text says hip pitch and knee need the most torque. Its own plot shows hip roll at 129 and hip pitch at 62. The page should say so |
| walking, change 3; sum B | A 15 cm stair needs about 94 N·m | **Corrected** to a range, about 58 to 94 | See objection 3 |
| walking 2 | Human pairs | **Upheld** | [Grimmer 2020](https://www.frontiersin.org/journals/robotics-and-ai/articles/10.3389/frobt.2020.00013/pdf), Figs. 7 to 9. The larger ones were re-read by eye |
| walking 2 | One leg or both: "could not settle" | **Mostly settled** | Its Table 1 lists a force plate under the right foot only for sit to stand, and one plate per limb for lifting. That points to one leg |
| walking 3 | T1 knee 8 to 9 rad/s at 0.6 m/s | **Upheld** | [arXiv 2606.27813](https://arxiv.org/pdf/2606.27813), Fig. 7, p. 7. No unit is printed, as the page says |
| walking 4 | Duke knee about 50 N·m at 0.3 m/s | **Upheld** by eye | [arXiv 2409.19795](https://arxiv.org/pdf/2409.19795), Fig. 9, p. 7 |
| walking 4 | "Robots need about twice a person's knee torque to walk" | **Corrected** to "some robots" | Two cases, compared with a person walking five times faster. A simulated HRP-5P needs 76.3 N·m at about 103 kg, or 0.74 N·m/kg ([arXiv 2207.12644](https://arxiv.org/pdf/2207.12644), Table I) |
| walking 4 | Our simulation "agrees" at 73 N·m | **Corrected** | `STEPPING.md` says this peak comes while the knee gives way and friction helps. It is also the worst robot. The match is weak support |
| walking 5; choice 4; recovery 7 | G1 peaks and curves | **Upheld** | [arXiv 2609.22795](https://arxiv.org/pdf/2609.22795), Fig. 3, p. 2. Simulation |
| walking 8 | The "human-level" table contradicts itself | **Upheld** | [arXiv 2511.06796](https://arxiv.org/pdf/2511.06796), Table 3. 2.5 / 1.9 = 1.3 and 3.5 / 1.2 = 2.9 rad/s, not 8 to 12 |
| walking, sum A | Eight cells have about 5% to spare | **Upheld**, rough | choice.md's own curve gives 12.1 rad/s at 20 N·m, so about 8%. The 13% for leg length came from a person's 0.9 m leg, not Adam Lite's |
| walking, sum C | Knee and hip roll could overheat on a long walk | **Upheld as "could"** | The recording mixes level steps, four stairs and a ramp. The left knee's figure is raised by four stair pushes. Hip roll is the stronger case: both legs give 44 to 45 N·m |
| recovery 1 | Knee 12.6 and 13.8 rad/s; braking about 105 N·m | **Upheld** by eye | [Madigan 2006](https://stacks.cdc.gov/view/cdc/185808/cdc_185808_DS1.pdf), Figs. 1 and 3. One trial |
| recovery 1 | Above 10 rad/s for about 60 ms, twice | **Upheld** | Same figure |
| recovery 2 | 847, 255 and 534 W | **Upheld** | Table 1, p. 189 |
| recovery 3, 4 | Valkyrie peaks | **Upheld** | [arXiv 2002.02991](https://arxiv.org/pdf/2002.02991), Table V. Simulation. Scaling checked |
| recovery 5 | Knee and ankle numbers per leg, landing on both feet | **Upheld**, but incomplete | [PMC2465350](https://pmc.ncbi.nlm.nih.gov/articles/PMC2465350/), Tables 2 and 3. Ankle power is missing: objection 4 |
| recovery 6 | BHR8-J1: 286 N·m, 15.5 rad/s, 1.5 kW | **Upheld** | [arXiv 2506.12314](https://arxiv.org/pdf/2506.12314), p. 7 |
| recovery 8 | ANYmal 7.5 rad/s; RH5 knee 94 to 139°/s | **Upheld** | [arXiv 2208.08373](https://arxiv.org/pdf/2208.08373), Fig. 17; [arXiv 2101.10591](https://arxiv.org/pdf/2101.10591), Table III |
| recovery 9 | Landing speed against knee bend; 620 W; 70 J | **Upheld** as arithmetic | Redone by hand |
| recovery, change 2 | A flat 10 rad/s trip is wrong for a leg | **Upheld, and stronger** | A robot that climbed stairs like Adam Lite would trip it too: knee 11.2, ankle 13.3 rad/s |
| recovery, change 4 | Braking does not need the ninth cell | **Upheld for the knee only** | See objection 4 |
| recovery, card 2 | A runaway takes about 40 ms from 10 to 20 rad/s | **Could not check** | The 0.31 kg·m² has no source. It is close to our rotor (0.12) plus `PACKAGE`'s leg (0.18) |
| choice, curve | 10.3 and 12.0 rad/s at 60 A on a bad day | **Upheld** | Solved again by hand |
| choice, headline | At least 50% speed to spare | **Refuted** as a robot claim | Objection 1 |
| choice 1b | A catching step decides the cell count | **Not supported** | Objection 2 |
| choice 2 | The drive's power limit: 1,333 W, 1,183 W at 37.8 V | **Upheld** | `moteus_hw.cc:573-580`, `bldc_servo.cc:330` and `1031-1046` |
| choice 2 | Full, nine cells are slower | **Not shown** | Objection 5 |
| choice 7 | 60 A blocks the 53.6 N·m crouch on a bad day | **Upheld** as a sum | 47.7 N·m against 53.6 |
| choice 9 | "Published legs are built faster than ours" | **Refuted** as a general claim | TORO's knee: 176°/s, 3.1 rad/s. RH5's: 1.6 to 2.4, in recovery.md itself. The table holds only fast robots |
| choice 9 | G1 knee: 139 N·m and 20 rad/s | **Corrected** | The maker's actuator file, which the page cites for the ratio, gives 111 N·m when pushing, held up to 14.5 rad/s, and 22.7 with no load |
| choice 9 | "That 22.5 is the knee is our inference" | **Settled** | Unitree's [robot configuration](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_lab/main/source/unitree_rl_lab/unitree_rl_lab/assets/robots/unitree.py) gives that motor to knee and hip roll |

## The five objections, with sums

### 1. Eight cells at the knee: about 10%, not 50%

- choice.md uses a person's 37 N·m for walking and 48 for stairs. walking.md gives 73 for our simulated walk and 94 for the robot on stairs. The bad-day limit is 62 at 80 A.
- So on torque the stair and the walk's peak do not "pass" on a bad day. A speed margin means nothing there.
- On speed, Adam Lite's fastest knee point is 11.2 rad/s at about 15 N·m by eye, or 11 scaled by mass. choice.md's bad-day curve gives eight cells about 12.7 there. **That is 13%.** walking.md's sum gives 5%.
- **Better headline:** eight cells look fast enough for walking and stairs, with about 5 to 13% to spare. Torque on stairs is not shown to be enough.
- *Type:* estimate. *Confidence:* high that 50% is wrong, medium for the new figure.

### 2. The missing rotor

- Human joint torque does not include a geared motor. Ours must also speed up its own rotor.
- The gear study puts that rotor at 0.122 kg·m² at the joint for 15:1 (`legratio/points.csv`). The project's older rotor gives 0.072. Both are estimates. The G1 knee motor's file says 0.025.
- In Madigan's trial the knee goes from -12.6 to +13.8 rad/s in 140 ms. As a half sine, the peak is 13.2 × π / 0.14 = 296 rad/s².
- Rotor torque at that moment: 296 × 0.122 = **36 N·m**, or 21 with the lighter rotor.
- The person's knee torque is then about 75 N·m by eye, or 46 scaled by mass. Together: 67 to 82 N·m. Our joint gives 62 on a bad day, and about 60 at the 60 A setting on an expected day.
- **So a copied hard step fails on torque before the battery matters.** A robot could step differently; nobody has shown how.
- It also changes a row in choice.md. The "pushing" point becomes about 32 to 40 N·m at 11.3 rad/s. Eight cells go from +7% to about +1% or -4%. Nine go from +22% to about +16% or +11%.
- choice.md does say its curve is for steady speed. It then uses the curve for the fastest moves.
- Adam Lite's figures come from a real geared robot, so they may already include its rotor. The paper does not say.
- *Type:* estimate. *Confidence:* medium. One trial, read by eye, and a guessed rotor.

### 3. Stairs with less torque

- TORO (76.4 kg, real robot) climbed two **18 cm** steps slowly. The authors give the knee and hip of the loaded leg as 78% and 92% of their limits.
- Its knee limit is 130 N·m ([TORO overview](https://elib.dlr.de/94529/1/TORO_Humanoids2014_FinalSubmission_copyright.pdf), Table I). It has torque sensors on the joint's output side.
- 0.78 × 130 = 101 N·m. / 76.4 = 1.33 N·m/kg. × 43.5 = **58 N·m**. The plot's legend swaps hip and knee against the text. If the knee is the 92% one, it is 68.
- Adam Lite's 129 / 60 = 2.16 N·m/kg, on a lower step.
- TORO pushed off with the rear toes. In the authors' simulation that cut the knee from 96% to 76%.
- *Source:* [Henze 2019](https://elib.dlr.de/127671/1/icra_2019_henze.pdf), section III-B and Fig. 8. *Type:* measured. *Confidence:* medium: slow motion, larger robot, labels disagree.
- **This supports walking.md's advice on posture.** It also answers its open point that no robot source used a torque sensor.
- So `NEEDS.md` line 165 is not proven "too low" by a factor of 2.7. That row is also a placeholder until a robot is named.

### 4. The ankle in a landing

- Same source and scaling as recovery.md finding 5: 0.21 m drop on both feet, power per leg, 43.5 kg, 0.70 m leg.
- Ankle braking: 0.649 × 43.5 × 9.81 × 0.70 × 3.744 = **726 W**, at up to 5.498 × 3.744 = 20.6 rad/s. The knee gives 640 W.
- From 0.5 m the person's ankle takes 2,870 W and the knee 1,970.
- 726 W is motion power. Friction and winding heat lower what reaches the supply. So it does not prove the 647 W bound wrong. It removes the comfort of "640 matches 647".
- **At 20.6 rad/s the motor's own voltage passes a nearly empty pack.** 20.6 × 0.83 × √3 = 29.6 V between leads. Eight cells sag to 22.0 V and nine to 24.8. Current can then flow back through the drive even when it is switched off. The crossing is at about 15.3 rad/s on eight and 17.2 on nine.
- *Type:* estimate from human data. *Confidence:* medium for the power, low for our robot landing that way.

### 5. A full nine-cell pack

- The drive allows 1,333 W up to 36 V, and less above. choice.md uses 37.8 V, a full pack with no sag.
- The same page takes 5% off for sag on the empty pack. 37.8 × 0.95 = 35.9 V. That is below 36, so nine gets the full 1,333 W and 14.8 rad/s, the same as eight.
- At about 36 A, any pack above 1.8 / 36 = 50 mΩ sags that far. [SECOND-2](../guesses/SECOND-2.md) uses 135 mΩ for nine single cells.
- **Better wording:** a full nine-cell pack gives no more speed at 60 A. It is slower only on a stiff pack or a bench supply.
- *Type:* estimate from code. *Confidence:* high.

## Contrary evidence the pages missed

| Source | What it adds |
|---|---|
| [HRP-4 on real stairs](https://arxiv.org/pdf/1809.07073) | **Our size: 1.5 m, 40 kg.** Five 18.5 cm steps in 18 s. No joint torque printed. The authors estimate about 750 W peak for the robot, and say its height lets it bend its knees less than a shorter robot |
| [TORO on real stairs](https://elib.dlr.de/127671/1/icra_2019_henze.pdf) | Objection 3. Its knee tops out at 3.1 rad/s, so slow stairs need no fast knee |
| [Atlas, 31 cm step](https://arxiv.org/pdf/2004.12083) | Real knee torque fell from 591 to 478 N·m with a better body path. For 150 kg that is 3.9 and 3.2 N·m/kg. High steps cost far more |
| [HRP-5P, simulated walk](https://arxiv.org/pdf/2207.12644) | Knee 0.74 N·m/kg at up to 2.0 rad/s. Not every robot walks at 1.7 |
| [G1 actuator file](https://raw.githubusercontent.com/unitreerobotics/unitree_rl_lab/main/source/unitree_rl_lab/unitree_rl_lab/assets/robots/unitree_actuators.py) | 111 N·m when pushing, not 139. The simulated jump of 127 to 133 N·m may be beyond the real motor |

## Do the pages contradict each other?

- **Yes, on the knee.** walking.md: eight cells pass "narrowly". choice.md: "at least 50%".
- **Yes, on using people.** walking.md warns against human knees. choice.md's headline depends on them.
- **Partly, on speed.** recovery.md finds no need above 10 rad/s for a modest robot. It does not mention stairs, where walking.md shows 11.2 and 13.3.
- **No** on the G1 curve, the catching step or the sums for no-load speed. These agree.

## Are the contradictions with our pages real?

| Page | Ruling |
|---|---|
| `LEGRATIO.md` 78, knee under 4 rad/s | **Real.** True for crouches only |
| `battery-VERDICT.md` 3, a 9 rad/s test | **Real.** Torque must be part of the test |
| `battery-VERDICT2.md`, one top speed of 10 | **Real.** Real stairs pass it, not only big recoveries |
| `ROBOTPACK.md` 167, never 12 rad/s | **Weak.** That line argues from the hip's inertia. It is wrong only if read as covering the ankle |
| `NEEDS.md` 165, too low for stairs | **Weak.** See objection 3 |
| `guesses/SECOND-2.md` 118, 647 W "is not ours" | **Open.** True for planned moves. A landing gets near it |

## What should change

1. Rewrite choice.md's first two paragraphs.
2. Add rotor torque to every fast point, in all three pages.
3. Give the stair as 58 to 94 N·m, and name the climbing style.
4. Add ankle power to recovery.md finding 5.
5. Keep card 1, which all three pages share: log torque and speed together in our own runs. It still decides more than any of this.

## Experiment card

**Can the joint copy a catching step at all?**
- *Question:* does torque or voltage stop the 15:1 joint first in Madigan's knee motion?
- *Why:* choice.md rests the cell count on this step.
- *Method:* feed the scaled speed and torque path to the virtual joint. Use both rotor values and both cell counts, expected and bad day.
- *Expected by hand:* 67 to 82 N·m needed near the turning point, against 62 on a bad day. Torque stops it first.
- *Would change our minds:* the joint follows the path within 0.1 rad on nine cells and not on eight.
- *Load:* light. *Priority:* high.

## What I did not check

- The figures on getting up (2502.08378, Fig. 9b; 2502.12152). Only the G1's size and the lack of printed torque were confirmed.
- King 2019, HECTOR, MIT Humanoid, Berkeley Humanoid, 2610.16604, and the sources the pages list as searched only.
- ODrive's motor page. The motor values were taken as given.
- The G1's leg length and the scaling built on it.
- The Unitree files, DRACO 3, HRP-5P's mass in the table, and both landing tables were partly read through a page reader or as extracted text, not on the printed page.
- choice.md's 20:1 row and its torque-loss model, beyond the 15:1 rows.
- Madigan and Lloyd 2005, on joint speeds in catching steps. Only its abstract was seen. It is still the best paper to get.
- Whether TORO's plotted torques are the sensor readings or the commands. The paper does not say in the part read.
