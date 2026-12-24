# Second review 1 of the fall report: are the sources right?

**Every number I opened is in its source, for the right part and version. No finding rests on an invented value.** What needs correcting is the step from source to design. All five design changes stand only with a correction.

**The three corrections that matter most:**

1. **The weak hip-roll brake is a gear problem before it is a heat problem.** At 12:1 even a cold brake at its rating gives 4 × 12 = 48 N·m, below the 51.3 N·m peak.
2. **"Close the brakes at once" when the computer is silent clashes with two of our own pages.** One waits 100 ms. The other slows the joints first.
3. **"Hold does not stop a carrying leg" is too wide.** The carrying knee survived 24 of 24. The weak joints are hip roll and hip pitch.

Reading and hand sums only, 2026-12-23. Our own numbers are simulation. I did not read the other second reviews.

## Verdicts

| Finding | Change | Verdict | My evidence, short |
|---|---|---|---|
| 1 | Split the stop button: ask first, then a hardware timer closes brakes, resets and cuts | **Uphold with correction** | Numbers correct. Untested on a healthy robot. Needs an exit for a robot that is already falling |
| 1, second branch | Balance program silent: close brakes at once | **Uphold with correction** | The branch is needed. "At once" is untested and clashes with STOPBOARD line 285 and RECOVER line 241 |
| 2 | Knee and hip-roll brakes first | **Uphold with correction** | Table correct. Add hip pitch as third. Says nothing about arms |
| 3 | Plan for a brake weaker than its rating | **Uphold with correction** | Datasheet correct. At 12:1 the brake is short even when cold |
| 4 | Do not count moteus "hold" as a stop for a carrying leg | **Uphold with correction** | Code correct. Limit it to hip roll and hip pitch |
| 5 | A healthy robot's stop can fail | **Uphold**, no design change | All counts correct. Omits that the clips included dance and fight moves |
| 6 | State the push limit as unknown, 6 to 12 N·s | **Uphold** | 59%, 74% and 12 N·s all found in the originals |
| 7 | Reserve room for pads | **Uphold with correction** | Numbers correct. 35 mm is our sum for one target, not what the tested robot wore |
| 8 | A closed brake may overload the gear | **Uphold as a risk to test**, no change to build | 250 N·m is correct. The load is a guess |
| 9 | One joint's false alarm must not stop the legs | **Uphold** | Both sources say it |

## Details

### 1. The two-step button

**What I checked.**
- [arXiv 2608.02809](https://arxiv.org/pdf/2608.02809), only version, section VII: four ways to break the link, three trials each, balanced standstill in 0.5 to 1.3 s every time. Correct.
- The same section leaves the other timing and reliability results to later work. So "stop-button tests are not reported" is correct.
- 0 of 12: 1 − 0.025^(1/12) = 0.26. Correct.
- ROBOTSTOP lines 47 and 49: 45 of 76 and 2 of 76. Correct, and all had one frozen joint, as the report says.

**What the report leaves out.** It cites [arXiv 2611.15928](https://arxiv.org/pdf/2611.15928) (version 2) only for the elbow limit. Section IV of that paper is about exactly this button, on a real 70 kg robot:
- *For the change:* its button cuts torque, and the authors say the robot then falls. In simulation, cutting torque while standing gave 124 J at the first impact. A 1.5 s crouch followed by damping gave 11 J.
- *Against it:* they chose the plain cut because it depends on no controller.
- *Against it:* with one of two balance programs the operator had to press in all 15 push trials, with the robot already losing balance. Asking that program to stand would not have helped.
- *Against it:* once the robot could not recover, the crouch did no better than the cut (243 against 202 J, simulation).

**Corrections.**
- Add an exit: if the body leans past a limit, do not wait for the timer. Which action is best then is open.
- Keep a direct cut that a person can always reach, not only "for the bench".
- By that paper's section IV-C, ISO 13850 allows an emergency stop of category 0 (cut now) or 1 (stop under control, then cut). A timer that always ends in the cut has the shape of category 1. Standing under power without a cut does not. I did not open the standard.

**Would change my mind:** card A. It should also include robots that are already falling when the button is pressed.

### 1, second branch. A silent balance program

**The board already has this branch, with a delay.** STOPBOARD line 285: no word from the robot computer for 100 ms means "pause". GUARD line 19 defines a pause as brakes closed while the drive keeps holding. Line 207 adds that our stop board lets the drive go after 45 ms instead. The report does not mention it.

**RECOVER lines 241 to 250 say something else.** There the drives go on for 30 ms, slow down, and the brakes close when all is still, after 0.25 s. With the computer dead in a fast crouch, 12 of 12 stayed up with that path and 9 of 12 without. That is too few to prove a gain, but nobody compared it with brakes at once.

**Closing all brakes in mid step is no rescue.** It felled 45 of 76. Letting the other drives hold felled 56 of 76, so brakes are the less bad of the two.

**Corrections.**
- Write "after the agreed silence limit", not "at once". One late message must not lock a walking robot.
- Choose one rule for STOPBOARD (100 ms) and RECOVER (0.25 s). Today they conflict.
- A message from the computer does not prove that the balance program is healthy. The sign of life must come from that program.

### 2. Which brakes first

**Table II of [arXiv 2602.05596v2](https://arxiv.org/pdf/2602.05596v2), full method, read in full.** Version 2 is the newest. Success is an episode of at least 20 s, in 4,096 parallel simulated robots.

| Joint | Locked | Limp | Gain from locking |
|---|---:|---:|---:|
| Knee | 81.3% | 0% | 81 points |
| Hip roll | 79.7% | 0% | 80 |
| Hip pitch | 70.7% | 57.8% | **13** |
| Ankle pitch | 64.4% | 61.9% | 3 |
| Ankle roll | 99.5% | 98.7% | 1 |
| Hip yaw | 91.9% | 97.5% | −6 |

The report's averages are correct: (91.9 + 70.7 + 64.4 + 99.5) / 4 = 81.6%, and (97.5 + 57.8 + 61.9 + 98.7) / 4 = 79.0%. **But the average hides hip pitch.** Our own STEPPING line 285 also has the carrying hip pitch as second weakest, 16 of 24.

**Limits of the source.**
- The robot had to keep walking. Ours only has to put a foot down and stand.
- "Locked" was a software spring, as the report says.
- The zeros belong to one training method. They do not prove that a limp knee is hopeless.
- One search for another humanoid with this comparison found only four-legged robots. That is weak evidence.

**Correction.** Order of tests: knee, hip roll, then hip pitch. The table covers leg joints only. It gives no reason to drop the brake on a loaded arm joint, which RECOMMENDATION line 71 asks for because a load can fall.

### 3. Brake grip

**The datasheet agrees.** mayr B.8981.EN, dated 15/11/2022, page 15, type 8981.29_01, size 80: 4 N·m nominal, tolerance +75%. Take off 10% above 60 °C, 20% above 80 °C and 30% from 100 to 120 °C. Our copy: `docs/datasheets/rev-e/mayr8981.pdf`.

**The same page is more cautious than we are.** It says the nominal value is very likely reached but cannot be guaranteed, because of wear, dirt and age. So "at least 4 N·m" in `studies/robotstop` is not a floor the maker promises.

| Brake on the motor shaft | At 12:1 | At 15:1 |
|---|---:|---:|
| Cold, 4 N·m | 48 N·m | 60 N·m |
| Above 100 °C, 2.8 N·m | 34 N·m | 42 N·m |
| Highest hip-roll torque in the walk | 51.3 N·m | not listed at 15:1 |

**Corrections.**
- Title it "at 12:1 the brake is short even when cold". This is one more reason for 15:1, which the project already prefers (STEPPING line 209).
- The 51.3 N·m is the highest moment of the worst robot that finished. The usual load, 24.4 N·m RMS, stays below every value in the table.
- Gear friction helps to hold. I did not count it.

### 4. moteus "hold"

**The code agrees.** `bldc_servo_control.h` lines 1586 to 1603, local copy at commit dfd74db of 2026-12-04: mode 10 passes 0.0 for feed-forward torque and 0.0 for velocity. The default is mode 12 (`bldc_servo_structs.h` line 654), and the default integral limit is 0. So nothing in the stock drive builds the lost torque up again.

**The sum agrees.** The walking study used 400 N·m/rad at the hip roll (`studies/stepping/__init__.py` line 81). 24.4 / 400 = 0.061 rad = 3.5°.

**Correction.** STEPPING line 285, with "hold" and our rule: hip roll 3 of 24, hip pitch 16 of 24, carrying knee 24 of 24. So write "do not count hold as a stop for a carrying hip roll or hip pitch". The sag as the cause is still a guess: the knee carries more torque (29.9 N·m RMS) with the same spring, and all 24 survived. **That fact speaks against sag alone.** The direction of the sag, sideways on one foot, may be what matters.

### 5. A healthy stop can fail

[arXiv 2609.02358](https://arxiv.org/pdf/2609.02358), only version: 173,259 of 179,650 is 96.4%. Real falls 3, 1, 1, 15 and 28 of 30. Correct, and falls were inferred from the program's own trace, as the report says.

**Add the conditions.** The 59 simulated clips span walking, dancing, fighting, sport and running. The five real ones were picked across the difficulty range. In the simulated clips the stop was triggered near the riskiest moment. So 28 of 30 is not a rate for a slow walk.

### 6. Push limit

- Stephens thesis, Table 8.1, p. 158, read as a page image: ankle row 0.31 model, 0.23 robot. 0.23 / 0.31 = 74%. Correct.
- Kiemel thesis: 3.9 N·s measured, 6.58 calculated. 3.9 / 6.58 = 59%. Correct.
- Walker3, [arXiv 2108.03826](https://arxiv.org/pdf/2108.03826), Table II: pushes 4 to 8 were 12 N·s, robot 43 kg. Correct. It stood on carpet, and the authors expected a bigger push to fail.

I did not recompute the hand limits of 8.1 and 11 to 14 N·s.

### 7. Pads

- [IEEE Spectrum](https://spectrum.ieee.org/airbags-could-protect-humanoid-robots-from-catastrophic-falls), through a page reader: 82 to 113 g, about 60 g and 23 g. Correct.
- The article is a second-hand report. The 2016 paper behind it was not opened by the researcher or by me.
- The article also gives well over 100 g for a face-first fall onto a **sport mat**. So "floor not given" holds for the 82 to 113 g range, not for every number. It also means that a soft mat alone may not be enough.
- [arXiv 2601.02857](https://arxiv.org/pdf/2601.02857): 42 kg, more than thirty falls. Correct.
- 4² / (2 × 23 × 9.81) = 0.035 m. Correct.

**Correction.** Do not reserve 35 mm on this evidence. The pads that paper tested as samples were 6, 12 and 18 mm. I found no number in its text for the thickness worn by the robot. That robot survived without a stated g value, so 23 g is our target, not a need anyone has shown. Reserve room, and leave the thickness open.

### 8. Gear load in a fall

- [REV's load ratings](https://docs.revrobotics.com/ion-build/motion/maxplanetary-system/load-ratings): half-inch hex socket fails at 250 N·m, still load, with a warning about shocks. Correct.
- √(1,614 × 0.128) × 5 = 72 N·m, plus 60 or 105 for the brake gives 132 to 177. With the stiffer gear, 88 + 105 = 193. Correct.
- The 5 rad/s is our guess. No source gives torque in a real fall. This supports card E, not a change of part.

### 9. False alarms

- [arXiv 2611.15928](https://arxiv.org/pdf/2611.15928), section III: steps cause torque peaks at the elbow above the authors' own cap, and that would switch off all motors in mid stride. Correct. They did not log how often.
- [IEEE Spectrum](https://spectrum.ieee.org/falling-robots), through a page reader: an arm encoder fault felled Digit. Now the arm would freeze and the robot stay up. Correct.

**One detail.** The elbow peak was real torque that met a badly chosen limit, not a false sensor reading. So our limits must be checked on a walking robot, not only on a bench arm.

## The contradictions table in the report

- STOPBOARD 49 and 74, ROBOTSTOP 32, 199 and RECOVER 241: the lines say what the report claims.
- **Missing row:** STOPBOARD 285 (100 ms, then brakes) against RECOVER 241 (0.25 s, then brakes).
- "13 of 14" for the hip roll comes from stored result files. I did not recount it.

## What I could not check

- The 2016 airbag paper and the ISO and IEC standards.
- Whether our simulation results are right. I compared pages with pages, not with new runs.
- The two IEEE Spectrum articles word for word. A page reader gave the answers.
