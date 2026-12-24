# Review of holding-stop.md: the idea stands, but the magnet brake has unstated conditions and other candidates were missed

2026-12-23. Reading and hand sums only. Nothing was built, simulated or measured. Project loads are simulation or estimates.

Reviewed file: [holding-stop.md](holding-stop.md).

## The answer

- **Upheld:** a spring or magnet closes the brake, current opens it. The mayr, Kendrion and exoskeleton values we could open are copied correctly.
- **Correct before use:** the magnet brake is not an equal choice yet. Two manuals of its sister products allow only ±10 % on 24 V and ask for repeated breaking-in. A mounted knee cannot do that breaking-in by simple turning (attack 1).
- **Missed:** two brakes already in our datasheet folder. KEB S1 size 05 is a spring brake with 4.5 N·m stated as a minimum. Kendrion High Torque size 06 guarantees 9 N·m (attack 2).
- **Refuted:** the sink table is headed "at most". It leaves out the travel after the brake grips, and a drive that pushes the wrong way (attack 3).
- **Thin:** "the 4 N·m brake fails warm" depends on 35 N·m. With the 32 N·m of a later study it passes (attack 4).

## The main attacks

### 1. The magnet brake has two conditions that the file does not state

**Voltage.** The file could not confirm the ±10 % window with Kendrion. Two Kendrion manuals in our folder state it.

| Kendrion manual | Rated voltage | Tolerance | Where |
|---|---:|---:|---|
| PM line, BA 86 611..H00 | 24 V | ±10 % | Table 37/2 |
| High Torque line, BA 86 611..P00 | 24 V | ±10 % | Table 46/2, p. 46 |

- By hand: 21.6 to 26.4 V, all the time the brake is open. So the trick of opening at 24 V and holding at 8 V, which mayr allows, is outside the stated range.
- 12 W per brake then stays 12 W. Card E is mostly answered: expect 48 W for four.
- *Limit:* we found no manual for the Slim PM itself (type SP 611). One search. That it follows its sisters is likely, not proven.

**Breaking-in.** The 5 N·m is guaranteed only "with ground-in brake" (Slim PM brochure p. 12, note 1).

- The High Torque manual asks for a new breaking-in after mounting, even for brakes ground at the factory (p. 47).
- It warns that torque may drop if the brake only holds. It then asks for breaking-in at regular intervals (p. 13).
- Size 06 needs 120 rpm for 30 s (Tables 47/1 and 47/2). That is 60 motor turns. Through 15:1 it is **4 full turns of the knee**. A knee cannot do that.
- Ways out: break in before the gear is fitted, or ask the maker whether swinging to and fro is enough. Neither is checked.
- mayr is not free of this. Its manual says linings may need running in, also after long storage (B.8981.EN p. 25). It gives no speed there.

**Persons.** Beckhoff writes that its magnet holding brakes "alone are not approved for the protection of persons" ([page](https://infosys.beckhoff.com/content/1033/am8100/1333496971.html)). That is another maker's product, but the same principle.

*Type:* maker's specification. *Confidence:* high for the texts, medium for applying them to the Slim PM. *Affects:* the candidate table, finding 7, cards A and E.

### 2. Two more candidates were in the folder

| Brake | Stated minimum | At the knee, 15:1 | Mass | Power | Closing time | Energy per stop |
|---|---:|---:|---:|---:|---:|---:|
| Slim PM 06 (the file's choice) | 5 N·m | 75 N·m | 0.4 kg | 12 W | 25 ms | 300 J |
| Kendrion High Torque 05 | 5 N·m | 75 N·m | 0.4 kg | 12 W | 25 ms | 150 J |
| **Kendrion High Torque 06** | **9 N·m** | **135 N·m** | 0.65 kg | 15 W | 25 ms | 300 J |
| **KEB COMBISTOP S1 size 05, spring** | **4.5 N·m** | **67.5 N·m** | not in the table | 15.3 W | not in the table | not in the table |

- *Sources:* Kendrion High Torque brochure 2024-07, technical data. KEB magnet technology catalogue p. 15, column "M4min120". Both are local copies.
- We read "M4min120" as the smallest torque at 120 °C. The table does not explain the label. **Ask KEB.**
- **KEB S1 05** passes the 3.79 N·m of sum 1 without a deduction for heat. It is a spring brake, so attack 1 may not apply. KEB also says its brakes can be held at a lower, tested voltage ([KEB, 2026](https://www.kebamerica.com/blog/thin-is-the-new-strong-flat-profile-brakes-for-humanoid-collaborative-and-exoskeleton-robots/)). Mass, time and price are missing.
- **High Torque 06** reaches the 135 N·m that sum 2 asks for one leg. But its nominal 13 N·m gives 13 × 15 = 195 N·m. That is above the force flange's last limit (150) and near the gear's breaking point (240). It is not a drop-in part.

*Confidence:* high for the numbers, medium for the KEB label.

### 3. The sink table is not "at most"

**The arithmetic is right:** 3.1, 5.0, 9.9 and 31 mm. Two things are missing.

**Travel after the grip.** The body is already falling when the brake takes hold.

- Load per knee: 35 N·m / 0.212 m = 165 N, or 16.8 kg.
- Speed after 32 ms of free fall: 9.81 × 0.032 = 0.31 m/s.
- Braking: (brake torque − 35) / 0.212 / 16.8. Left out: gear friction, which helps, and rotor inertia, which slows both the fall and the braking.

| Brake at the knee | Slows at | Extra travel from rest | Extra travel if already sinking at 0.5 m/s |
|---|---:|---:|---:|
| Cobot 80 warm, 54 N·m | 5.3 m/s² | 9 mm | 62 mm |
| Cobot 80 cold, 60 N·m | 7.0 m/s² | 7 mm | 47 mm |
| Slim PM 06, 75 N·m | 11.2 m/s² | 4 mm | 30 mm |
| Lean 80, 82.5 N·m | 13.3 m/s² | 4 mm | 25 mm |

- So from rest the body sinks 9 to 14 mm, not 5. The second column starts at 0.5 + 0.31 = 0.81 m/s and leaves out 21 mm before the grip.
- **This is the best argument for a stronger brake, and the file does not make it.** It rests on stopping distance, not on a test factor.

**A drive that pushes down.** Free fall is the limit only for a limp drive. [ROBOTPACK](../../topics/ROBOTPACK.md) says a slipped angle sensor can make the motor push the wrong way.

- With 54 N·m the wrong way: 9.81 + 54 / 0.212 / 16.8 = 25 m/s². In 32 ms that is 13 mm, not 5. Rotor inertia lowers it.

*Type:* our estimate. *Confidence:* medium. One fixed lever, rigid gear.

### 4. "Fails warm" depends on which project number is used

| Load per knee | Needed at the motor, × 1.3 × 1.25 / 15 | Cobot 80 cold, 4.0 | Cobot 80 above 60 °C, 3.6 |
|---:|---:|---|---|
| 35 N·m ([LEGRATIO](../../topics/LEGRATIO.md)) | 3.79 N·m | passes by 5 % | fails by 5 % |
| 32 N·m ([WHOLELEG](../../topics/WHOLELEG.md)) | 3.47 N·m | passes by 15 % | passes by 4 % |

- Above 80 °C mayr takes off 20 %. Then 3.2 N·m fails both rows. The file does not show this for the Cobot.
- The margins are smaller than our knowledge of the load. Say "no reliable margin", not "fails".
- The insurers' 1.3 is an upper value in mayr's leaflet, which writes 1 to 1.3. The 1.25 is mayr's own.

### 5. A larger brake does not save a robot on one leg

- **Sum 2 is about right.** Checked from the parts: 36.7 kg above the hip × 9.81 × 0.212 = 76 N·m. The thigh adds 3.1 × 9.81 × 0.106 = 3 N·m. Together 80, against the file's 83. The file's 40 kg is close: 43.5 − 2.6 − 1.3 = 39.6 kg.
- **The advice "or choose a larger brake" is weak.** [ROBOTSTOP](../../topics/ROBOTSTOP.md) calculates that a robot locked on one foot creeps over forwards and falls sideways. With 10 mm of offset it passes the edge of the sole after 0.34 s.
- So "forbid deep crouches on one leg" is the useful half of that sentence.
- **The 73 N·m of walking is not a brake load.** It came at 12:1. [STEPPING](../../topics/STEPPING.md) says it includes gear friction that helps to hold, plus rotor inertia.

### 6. The sinking alternative looks worse than the file says

- The file says the fracture report does not name the device. The abstract does not. The full paper is open, and it names ReWalk.
- According to PubMed: case 1 began when a helper pressed the power button by mistake. The device lowered the user by its planned collapse. The fracture showed when she tried to stand up again. The authors blame hip misalignment after the collapse. The maker found no defect. [DOI 10.1038/s41394-019-0244-2](https://doi.org/10.1038/s41394-019-0244-2), full text PMC6906330.
- The second fracture had no shutdown at all.
- *For us:* after any sink, check the joints before standing up again. This says little about a robot without a person inside.

## Verdict per finding

| No. | Claim | Verdict | Own evidence |
|---|---|---|---|
| Sum 1 | 3.79 N·m needed | **Arithmetic upheld**, conclusion thin | Attack 4 |
| Sum 2 | 83 N·m on one leg | **Upheld**, 80 by parts | Attack 5 |
| Sum 3 | 144 N·m from the strongest Lean | **Upheld** | 5.5 × 1.75 × 15 = 144.4. Flange limit 150, gear broke at 240 (PARTS.md) |
| Sum 4 | Sink "at most" | **Refuted as a limit** | Attack 3 |
| Sum 5 | 32 mm lever | **Upheld** | Area 160 mm², 2,210 N, 31.7 mm |
| Sum 6 | 27 W and 48 W | **Upheld, incomplete** | mayr's 6.7 W needs an 8 V holding supply after 24 V and 60.6 W to open (brochure pp. 6 and 8) |
| 1 | Ekso and Indego lock knees, free hips | **Upheld** | Both index pages opened. K200574 covers EksoNR and Ekso GT, K173530 covers Indego |
| 2 | Ekso patent, brake in each knee | **Upheld** | Patent opened. It says "normally engaged". The release is reachable only when seated |
| 3 | ReWalk sinks | **Upheld, one point corrected** | Attack 6 |
| 4 | Pepper brakes lock with power off | **Upheld** | Guide and support page opened. Pins out means knee and hip locked |
| 5 | Pepper maker's patent | **Upheld** | Patent opened. It also states that the joint is blocked in a power outage |
| 6 | mayr Lean and Cobot values | **Upheld** | Brochure pp. 6, 8, 10. Add: one stop may take 650 J in the Lean 80, only 200 J in the Cobot 80. The Lean rotor is heavier: 44 against 26 × 10⁻⁶ kg·m² |
| 7 | Slim PM values | **Upheld, conditions missing** | Brochure p. 12, and attack 1 |
| 8 | ATO prices and times | **Upheld, one error** | Both pages opened. `parts.py` does **not** have $100 for the S080. Line 36 has 100 + 133: the gear is $100, the brake $133. So the price did not change |
| 9 | Hydraulic lock, 71 N·m | **Upheld** | Paper opened: [PMC4030381](https://pmc.ncbi.nlm.nih.gov/articles/PMC4030381). 43 ms is the valve without load. Unlocking under load takes at least 180 ms. The 0.85 kg leaves out about 2.5 kg of structure |
| 10 | Mechlok strut | **Upheld, incomplete** | Brochure text read. It also claims "2000lb rigid locking". On 60 mm that is 534 N·m, ten times the file's 53. The 200 lb is a working load, not the locking limit |
| 11 | No-back clutch | **Upheld** | Leaflet p. 2: 15 and 60 lb·ft, 5.25 and 5.75 in. No mass given |
| 12 | Two brakes on stage and lifts | **Upheld** | Both articles opened. Makers' summaries. The standards were not read |
| 13 | da Vinci arm brakes | **Partly upheld** | The notice says the arm may move in the power-off state and that all arm brakes will be inspected. It does **not** say that a brake failed. The heading "have failed quietly" goes too far. The staggered release is in the patent |
| 14 | Robotis actuator | **Upheld** | Manual opened: 0.32 N·m, 530 g, 100 ms, 30 %. No brake torque found. Price not checked |

## What to change in holding-stop.md

1. **Candidate table:** add KEB S1 05. Mark the Slim PM as "needs 24 V ±10 % and breaking-in, to be confirmed".
2. **Order:** ask mayr and KEB first, Kendrion third. KEB S1 05 is a lead, not a choice, until its mass and closing time are known.
3. **Sum 4:** remove "at most". Add the travel after the grip.
4. **Sum 1:** show 32 and 35 N·m side by side.
5. **Finding 8:** delete the sentence about $100.
6. **Finding 13:** change the heading to "Surgical arms use joint brakes, and a maker has had to inspect them all".
7. **Finding 3:** name ReWalk and cite the full paper.

## Experiment cards

| Question and why | Method | Expected by hand | Would change our minds | Load, priority |
|---|---|---|---|---|
| **R1. Can a magnet brake be broken in inside a knee?** If not, its guaranteed torque is not ours | Ask Kendrion about SP 611: to-and-fro breaking-in, interval, voltage window | 60 motor turns = 4 knee turns, so not by plain turning | A written to-and-fro procedure within 90° of the joint | Light, high |
| **R2. What are KEB S1 05's mass, closing time and holding voltage?** It may be the best spring brake | Ask KEB for the data sheet and the meaning of M4min120 | 67.5 N·m at the knee | Over 0.7 kg, or over 45 ms | Light, high |
| **R3. How far does a moving knee travel after the grip?** This decides 4 against 5.5 N·m | Existing whole-leg model, sinking at 0.5 m/s, brakes of 3.6, 4, 5 and 5.5 N·m | 62, 47, 30 and 25 mm after the grip | Less than 10 mm between the weakest and strongest | Heavy, high |

## What this review does not cover

- No brake price was looked up apart from the two ATO pages.
- Web pages were read through a summarising reader. The mayr, Kendrion, KEB, Mechlok and Carlyle Johnson documents were read as text.
- The FDA's own PDFs were not opened. The index pages were.
- The patents and the Robotis manual are long. Only the parts on brakes were checked.
- Whether too high a voltage closes a magnet brake again was searched once and not found. **Unverified.**
