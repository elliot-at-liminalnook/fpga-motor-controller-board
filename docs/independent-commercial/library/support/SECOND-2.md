# Second review 2, area "support": the changes mostly stand, but the stop needs a smaller radius and a supply limit

*2026-12-23. Lens: physics and engineering. Hand sums and reading only. Nothing built, simulated or measured. Not a safety assessment. Reviews 1 and 3 were not read.*

## The answer

- **The stops, the slack line and the "feet loaded" rule stand.** Each needs a correction.
- **The report is too mild about the torque sensor.** It leaves out the motor's push and the gear's springiness. With both, the 60 A case passes 150 N·m even with the weight at the hand.
- **It is too gloomy about the runaway.** A 20 A limit, a current-limited supply and a stop at half the radius bring it inside listed pad ratings, by hand.
- **The feet-loaded lock has no sensor to read.** I found no foot load sensor in our robot pages.
- **Not upheld:** taking the line off per motion *instead of* per hour, and an end *date* for each line.

## Verdicts

| Finding | Change | Verdict | Main reason |
|---|---|---|---|
| 1 | Padded stops below and above from the first powered step; 5° below the arm | **Uphold with correction** | Sums right. 5° suits holding tests only. Steps 6 to 8 of BENCHDAY sweep up to 70° |
| 2 | TR76-46 is not a runaway pad | **Uphold** | 46 J by my sum, against 43 J emergency |
| 2 | "A runaway is the unsolved case" | **Not upheld as worded** | True at 60 A on a stiff supply. At 20 A and 10° it is about 10 J |
| Design 2 | Lowest current limit that does the step | **Uphold with correction** | 7.4 J against 16.1 J. Add a supply current limit |
| 3 | Stop can break the sensor before the gear; choose pad and window for it | **Uphold with correction** | Direction right, values too low. Halve the stop radius |
| 4 | Balance does not start until both feet report weight | **Uphold with correction** | Nothing on the robot reports foot load yet. Start-only rule |
| 5 | Line no stiffer than 50 kN/m, slack only as needed, load sensor in the line | **Uphold with correction** | All six cells right. State the sink as well as the force |
| 6 | Step on a slack line, not a nearly tight one | **Uphold** | Geometry forces 62 mm at 0.3 m to the side |
| 7 | More stages in FALSESTOP | **Uphold** | Each stage adds one new load path |
| 7 | "Per motion, not per hour" | **Not upheld** | Two different questions. Keep both counts |
| 8 | 6 mm polycarbonate, not acrylic | **Uphold with correction** | Energy and momentum are both below the tested shot. Only for the tested size and edge |
| 9 | Give each line an end date | **Not upheld** | A date is not evidence. Use a pass mark |

## Details

### Finding 1: the lower stop

- 5° is 0.0873 rad. 17.28 × 0.0873 = 1.51 J. 0.4 × 0.0873 = 35 mm. Both match.
- **Does a healthy brake stop fit inside 5°?** Worst case: the drive dies with the arm level and at rest, light arm, brake closes after 32 ms.
  - Free fall: 17.28 ÷ 0.308 = 56 rad/s². After 0.032 s: 1.8 rad/s and 1.6°.
  - Braking: (60 − 17.3) ÷ 0.308 = 139 rad/s². That adds 1.8² ÷ (2 × 139) = 0.012 rad = 0.7°.
  - Gear play adds up to 30 mrad = 1.7°. Total about 4°.
  - So 5° just clears it. Less than 5° would hide whether the brake worked.
- **Correction:** write "5° below the arm for holding tests; just outside the stroke for moving tests".
- `steps.py` already asks for bolted padded stops at step 0. The change is to the BENCHDAY page, not to the plan.

### Finding 2 and design change 2: the runaway

**The pad sum is right.** (74.7 + 17.3) × 0.349 = 32.1 J. The squeeze adds 92 × 0.046 ÷ 0.3 = 14.1 J. Total 46 J. The ACE sheet, p. 101, lists 34.5 J and 43 J.

**The 7.9 m/s figure does not belong to a narrow window.**
- Full speed at 37.8 V needs 107 J (light arm) or 289 J (weight at the hand).
- At 92 N·m that takes 107 ÷ 92 = 1.16 rad = 67°, or 180°.
- Through 20° the light arm reaches √(2 × 32 ÷ 0.308) = 14.4 rad/s, or 4.3 m/s at 0.3 m. The heavy one reaches 2.6 m/s. Both are under the pad's 5 m/s.
- The speed limit matters only with wide stops, or if the 60 A limit fails too.

**A supply limit does more than a bigger pad.** Early steps run at 24 V from a bench supply. Constant power P from rest gives θ = ⅔ × √(2P/J) × t^1.5 and energy P × t.

| Supply limit | Window | Time, light arm | From the supply | Plus capacitors and gravity |
|---:|---:|---:|---:|---:|
| 1 A, 24 W | 20° | 0.12 s | 2.9 J | 2.9 + 0.7 + 6.0 = 9.6 J |
| 5 A, 120 W | 20° | 0.07 s | 8.5 J | 8.5 + 0.7 + 6.0 = 15 J |
| No limit, 60 A | 20° | - | 26 J | 32 J |

- These are before the squeeze. The supply's own output capacitors are left out.
- **Moving tests need this most.** Between stops at −30° and 80° the window is 1.92 rad. At 60 A the motor could add 74.7 × 1.92 = 143 J, about the TR100-60's emergency rating of 146 J before the squeeze. At 1 A it adds 9 to 13 J.
- 20 A still lifts the arm: 20 × 0.083 × 15 = 24.9 N·m against 17.3. Holding needs 13.9 A.
- 20 A does **not** suit the brake test: 4 N·m needs 4 ÷ 0.083 = 48 A. That step stays on the closed brake, near hanging.
- **What stays open:** a runaway on the battery, at full current, in a wide window.

### Finding 3: the peak at the sensor

**The pad behaves like a plain spring, and that supports the report's factor.** On ACE's chart for the TR93-57, 50 J needs 31 mm. That gives k = 2 × 50 ÷ 0.031² = 104 kN/m, and 3.2 kN at 31 mm. The force chart shows about the same. Scaled the same way, I get about 51 kN/m for the TR67-40.

**What is missing, 1: the motor's push.** The part between motor and arm carries

T = Tm + (Jr ÷ J) × (Ts − Tm − Tg)

Tm is motor torque, Ts stop torque, Tg gravity, Jr the rotor's 0.128 kg·m² and J the total.
- Weight at the hand, pad at rated force: 74.7 + 0.154 × (698 − 92) = **168 N·m**. The report says 107.
- Light arm: 74.7 + 0.416 × 606 = **327 N·m**. The report says 290.

**What is missing, 2: the gear is a spring.** The rotor swings on 1,614 N·m/rad while the arm stops. I solved the two masses by hand with a linear pad of 4,550 N·m/rad.
- Weight at the hand: natural speeds 71 and 128 rad/s. Peak twist is about 1.7 times the rigid answer.
- Light arm: 91 and 196 rad/s, about 1.3 times.
- Gear play and friction are left out. The stiffness itself is an estimate, half to one and a half times.

| Case, pad at 0.3 m | Report, light / weight at hand | With gear spring, no push |
|---|---:|---:|
| 5° drop, TR67-40 | 57 / 21 N·m | about 60 / 30 |
| Fall from level, TR67-40 | 178 / 66 | about 210 / 105 |
| TR76-46 at rated energy | 290 / 107 | about 370 / 180 |

- The sensor's last limit is 150 N·m (PARTS). So for the arm we would build, a fall from level passes and a 60 A runaway does not.
- The report says "the second arm is closer". I agree: 4.40 kg at 0.4 m is already 0.70 kg·m², so 0.18 cannot be that arm.

**Correction the report missed: move the stop inwards.** Energy fixes torque × angle. The same pad at 0.15 m gives twice the angle, so about half the torque. It also halves the speed at the pad: 26.4 × 0.15 = 4.0 m/s, inside the 5 m/s limit even at 37.8 V.

Worked case, 20 A, 10° window, TR67-40, 7.4 J at first touch:

| Stop radius | Squeeze | Pad energy | Stop torque | Sensor, weight at hand |
|---:|---:|---:|---:|---:|
| 0.30 m | 20 mm | 10 J | 305 N·m | about 95 N·m |
| 0.15 m | 23 mm | 14 J | 180 N·m | about 60 N·m |

- Cost: the arm overruns the stop by 9° instead of 4°. The pad's face turns by the same angle, and the sheet gives no side-angle limit. Ask the maker.
- Bearing and frame force stay about the same, near 1.0 to 1.2 kN.

### Finding 4: the feet-loaded lock

- The physics is sound. A balance program turns the body by pushing on the floor. In the air the same orders only swing the legs, the tilt error stays, and the orders grow.
- **There is no signal for it.** STEPPING says our walker uses joint angles and the tilt filter. A search of the topic pages found a foot switch only as another robot's part (ROBOTS 39).
- Motor current is a poor stand-in. A straight leg carries weight with almost no knee torque.
- **Correction:** use the load cell already proposed for the line, plus one switch or load sensor per foot. This is a new part and new wiring, so it needs a requirement.
- "Both feet" applies at the start only. While walking, one foot is always up. There the rule is "neither foot loaded: stop balancing".
- The press reports are weak evidence. The sum of effects carries this change, not the news stories. Card 4 should come before any wiring.

### Findings 5 and 6: the line

W = 43.5 × 9.81 = 427 N. F = W + √(W² + 2kWh).

| Slack | 25 kN/m | 50 kN/m | 124 kN/m | Sink at 50 kN/m |
|---:|---:|---:|---:|---:|
| 60 mm | 1,636 N | 2,083 N | 2,983 N | 60 + 42 = 102 mm |
| 120 mm | 2,083 N | 2,729 N | 4,016 N | 120 + 55 = 175 mm |

- All six of the report's cells agree.
- **Swinging adds little.** A weight let go at angle θ pulls W × (3 − 2 cos θ) at the bottom. For 30° that is 1.27 W, or 115 N more than hanging. Added to 2.73 kN it makes about 2.85 kN. A jump or a motor-driven thrash is not covered.
- **Correction:** make 3 kN the *working* load, with the maker's own safety factor on top. It must not be the breaking load.
- **Correction:** write the sink next to the force. A soft line protects the frame and lets the knees reach the floor sooner.
- **Limit of this check:** the stiffnesses come from hard drops with a second-hand mass. Card 3 must measure our line.
- Side step: √(0.7² + 0.3²) − 0.7 = 0.062 m. A nearly tight line under a fixed hook would therefore pull at every step.

### Finding 7: stages

- The paper says one trial per clip, 177 clips, and a subset judged safe was repeated ([arXiv 2609.26420](https://arxiv.org/pdf/2609.26420), read as text).
- Zero in 177 speaks only against a rate above about 3 ÷ 177 = 1.7% per motion, for that robot and program.
- A clean motion says nothing about how often a healthy drive stops for no reason. FALSESTOP's 9,480 joint-hours answer that.
- **Keep the hours. Add the new stages and "line never loaded" beside them.**

### Finding 8: the panel

- Worst throw: 0.5 × 4.40 × 10.6² = 247 J, and 4.40 × 10.6 = 47 kg·m/s.
- Tested and stopped by 6 mm: 0.5 × 1.25 × 50² = 1,562 J, and 63 kg·m/s. We are below both, by 6.3 and 1.3 times.
- I took the test values from the project's reading and did not reopen the paper.
- **Correction:** specify the edge grip and the sheet size too. Our arm sweeps 0.8 m, so a 500 mm sheet needs a frame bar or a larger, untested sheet.
- The panel must not be the stop for a bolted-on arm. That was not tested either.

### Finding 9: end date

- Teams' opinions show a cost in time. They do not show when a line is safe to remove.
- A calendar date would remove it whether or not the robot had passed. Replace it with "ends when the stage's pass mark is met".

## Order of the first tests

*Proposal only, not approved for use. Any hardware step needs the owner's written yes first.*

1. Card 1, stand without motor. Add the 0.15 m stop hole as a second case.
2. Card 2, torque through the gear. Include motor push, gear spring, play and both radii. My table is the hand expectation.
3. Card 4, balance program while hanging, before buying foot sensors.
4. Card 3, line with a dead weight, before any hung robot.

## What I could not check

- The pad's curve at our size. ACE offers it on request.
- The gear's real stiffness and play.
- Whether the bench supply limits current fast enough. Its output capacitors are unknown.
- The press stories, the ATRIAS and Digit papers and the DGUV text beyond a word search. My verdicts do not rest on them.
