# Second review 3 of 3, area "support": most changes help, but nearly all need correction. Two do not help

*2026-12-23. Reading and hand sums only. Nothing was built, simulated or measured. Not a safety assessment.*

**My question:** if the finding is true, does the change fix it, what does it break, do we have it already, and is there something cheaper? I took outside facts as given unless I say that I opened them. I did not read the other second reviews of this area.

## The answer

- **The stop 5° below the arm works for one test only: holding still.** Five of the ten bench steps swing the arm from hanging, three of them by 50 to 70°. No close stop fits there.
- **The report does not say how the arm gets above its lower stop.** Our bench program has the same gap. It needs a loading order, or somebody will reach under a raised arm.
- **20 A cannot be one setting for the whole day.** Our own steps ask for up to 54 A. A limit per step can work.
- **The torque sensor needs no new part.** With the weight at the hand, a lower current and a 10° window keep it under its limit. What is missing is a check after every hard hit.
- **For the whole robot, three cheap text changes matter:** slack instead of "nearly tight", no balance before the feet carry weight, and more stages. The report misses the page that a builder would follow, `robot-stop-logic.md`.

## Verdicts

| Finding | Change | Verdict | Why, in one line |
|---|---|---|---|
| 1 | Movable padded stops, 5° below and above, from the first powered step | **Uphold with correction** | Right for holding. Impossible for the strokes. Loading order missing |
| 2a | Lowest current limit that does the step, 20 A instead of 60 A | **Uphold with correction** | Per step, not one number. Count the push during the squeeze: 13 J, not 7 J |
| 2b | TR76-46 is not a runaway pad | **Uphold** | 42 to 46 J against 34.5 J listed. Use a narrow window and less current, not a bigger pad |
| 3 | The stop can break the torque sensor: choose pad and window by it | **Not upheld as a design change.** Add one check | About 87 N·m by hand in the corrected set-up, against 150 |
| 4 | Balance does not start until both feet carry weight | **Uphold with correction** | At the start only. We found no foot sensor in our design |
| 5a | Name slack, stiffness and load together | **Uphold with correction** | Nobody can shop for "50 kN/m". Name a rope and a length |
| 5b | Load sensor in the line | **Uphold with correction** | Test 10 of `robot-stop-logic.md` already logs the rope force. Use it in every stepping run |
| 6 | Step on a slack line, not a "nearly tight" one | **Uphold** | One 0.3 m step already needs 62 mm. Three lines of ours say the opposite |
| 7 | More stages, line off per motion | **Uphold with correction** | Add the stages. Do not replace hours and button test by a clean run |
| 8 | 6 mm polycarbonate, not acrylic | **Uphold with correction** | A real buying choice. Only for the heavy joint's stand |
| 9 | Give each line an end date | **Not upheld** | A date pushes against the gate of finding 7 |
| Table | FAULTTREE 46: "hard stops" becomes "soft stops" | **Uphold with correction** | Heavy arm only. Our set-up test for small joints needs a rigid stop |
| Table | `part-12.md` 183 (row S10): operator's account, not our guess | Wording only | No builder acts differently |

## Details

### 1. The close stop

**What we have.** `studies/benchday/steps.py` 94 asks for bolted, padded stops below and above from step 0. Line 103 asks for stops within 10° below the lowest point of the work in the last step. MEASURE 63 lets the arm rest on its lower stop. Only `topics/BENCHDAY.md` is silent. So most of this change is one missing sentence.

**Where 5° does not fit.** Steps 3 and 5 to 8 swing around hanging. Step 6 goes 1.2 rad (69°) one way and 0.35 rad (20°) the other (`steps.py`, `slow()`). There the stops can only stand just outside the swing. A dead brake then still means up to 11 J (BENCHDAY 43).

**Where 5° is not 1.5 J.** The last step also lowers the arm by 1 rad, from 0.5 rad above level to 0.5 below (`joint/cases/work.py` 13). The stop must stand below the end of that path. Drive and brake dead at top speed, at level, weight at the hand:

- Speed: 0.5 × 0.83 kg·m² × (4.7 rad/s)² = 9.2 J.
- Height: 17.28 N·m × sin(0.5 + 0.087) = 17.28 × 0.554 = 9.6 J.
- Squeeze of a TR67-40 at 0.3 m: 0.040 ÷ 0.3 = 0.133 rad, times about 14.3 N·m = 1.9 J.
- Total: **20.7 J**, against 23 J listed (33 J in an emergency; [ACE TR sheet](https://clcautomation.github.io/documents/pdf/ace/ft_tr.pdf), p. 101, opened in our copy). It fits, barely.

**A stop that is too close would hide the result.** The locked prediction expects the hand to move 58 to 71 mm in a planned stop and up to 148 mm when the computer goes silent (VIRTUALJOINT 270, 276). At 0.4 m, 5° is only 35 mm. So measure the 5° from the lowest point of the planned path, never from where the brake is tested. From level there are then 0.587 × 400 = 235 mm, which is enough.

**The new danger.** `steps.py` 103 says that the drive lifts the arm, "never by hand", and wants a stop just under the work. An arm that starts hanging would have to pass that stop. Someone would then fit it under a raised, powered arm. That breaks our first rule. [stand.md](stand.md) has the answer, but the report dropped it: supply unplugged, raise the **bare** arm, set stop and pin, then fit the weight.

**Final wording:** "Holding and lowering tests: stops 5° outside the planned path. Strokes: stops just outside the swing, pads for the full energy. Fit stops and weight only with the supply unplugged and the arm pinned."

### 2. Current limit

**It works, and it is free.** Downwards through 10°, pad TR67-40, push during the squeeze included:

| Limit | To first contact | During the squeeze | Total | Listed |
|---|---:|---:|---:|---:|
| 60 A | 92 × 0.175 = 16 J | 92 × 0.133 = 12 J | 28 J | 23 J: too much |
| 20 A | (24.9 + 17.3) × 0.175 = 7.4 J | 42.2 × 0.133 = 5.6 J | **13 J** | 23 J: fine |

**Why 20 A cannot stay all day.** Our steps ask for this much torque (`steps.py`, divided by 0.083 N·m/A):

| Step | Most torque asked | Current |
|---|---:|---:|
| Winding | 2.5 N·m | 30 A |
| Slow strokes | 3.0 N·m | 36 A |
| Quick strokes | 4.2 N·m | 51 A |
| Brake grip | 4.5 N·m | 54 A |

- The brake test has since been cut to 3.2 N·m, which is 39 A ([bench count](../bench/SECOND.md), change 1).
- Holding needs about 12 A (VIRTUALJOINT 268), so 20 A suits that test.
- Lifting 1 rad in 0.4 s needs about 25 A with the light arm and 40 A with the weight at the hand, by hand.

**What it can break.** A limit that is touched lets the arm lag. In one early run the board read the drive's "at my limit" code as a fault and dropped the arm by 382 mm (VIRTUALJOINT 172). That is repaired in our board only.

**What we have.** The program already sends a torque limit with every order. The bench count (change 6) already asks for a supply limit per step. The missing piece is the drive's own `servo.max_current_A` per step, now 60 A (`data.py` 34).

**What it does not fix.** A failed transistor or frozen outputs ignore the limit. Then the supply limit and the stop action count. The report rightly calls that case open.

### 3. Torque sensor

- The bad rows of the report belong to the light arm or to the withdrawn pad. For the arm that it calls "closer to one we would build", the falls give 21 and 66 N·m, against a last limit of 150.
- A 60 A runaway into the TR76-46 would pass it: 107 N·m plus the motor's push, up to 74.7 × 0.85 = 63, makes 170.
- With 20 A and a 10° window it does not. 13 J is less than the 17.3 J fall, so under 66 N·m, plus 24.9 × 0.85 = 21. That is **about 87 N·m at most, an estimate**.
- So change 2 already cures finding 3. No other flange, pad or gear follows.
- If the stop acts on the arm and the arm has its own bearings, a broken flange costs $135 (PARTS) and drops nothing past the stop.

**The worse case is a flange that is bent and still reads.** Cheap cure: after every hard hit, read zero with the arm hanging, repeat the weighed-arm comparison, and check gear play. The kit has all three readings.

### 4. Feet loaded

- **Not handled today.** In `robot-stop-logic.md`, OPENING leads to RUN 0.6 s after the last brake opens. It says "robot on its support" and nothing about feet.
- **Smallest change:** one more condition for OPENING to RUN.
- **How would it know?** A word search of our pages found no foot sensor in our own design. Two ways without one: the line's load sensor reads low, or a person confirms it from outside the reach.
- **Do not copy the second half of [sequence.md](sequence.md),** "hold still if neither foot carries weight". A wrong reading in mid step would then freeze a healthy walking robot. The report leaves it out. Keep it out.
- Card 4 (light) should come before any program work.

### 5 and 6. The line

- **Slack is right, and the correction must reach two more lines.** `robot-stop-logic.md` 18 and 122 still say "nearly tight", with 1.8 to 2.7 kN. The report's table lists only `standards/SECOND.md`.
- **What slack costs:** 120 mm on 25 kN/m stretches 2,100 ÷ 25,000 = 84 mm more, so the robot drops 204 mm. By hand a knee needs about 0.36 m to reach the floor (0.35 m thigh and shin). The knees clear in a straight drop. Hands and swinging are not checked.
- **A shopping rule that works:** at least 0.6 m of dynamic climbing rope, no sling, and slack no longer than the motion needs. The 25 kN/m comes from harder drops, so card 3 must confirm it.
- **Cheaper than exact sums:** choose hook and frame well above 3 kN. Only the robot's own lifting eyes are then a tight design.
- **"Never loaded" needs a number.** Test 10 already uses 45 N, a tenth of the weight. Use the same. For a yes or no answer, a thin thread across the slack that breaks when the rope pulls would do.

### 7. Stages

- **The gap is real.** FALSESTOP 186 to 188 goes from an arm to a whole robot, then drops the tether after counting false stops.
- **Danger in the short wording.** "Line off per motion, not per hour" can be read as one clean run. The 177 motions ran on a mature controller. In our simulation 14 of 224 robots fell by themselves. One clean run would pass about 94 % of the time with such a program.
- **So all of these are needed:** the hours in FALSESTOP, a tested button rule, and many clean runs of that motion with the line under 45 N. 59 clean runs speak against a fall rate of 5 % or more, if runs are independent.
- "All joints on a desk" and "hanging, balance locked" cost nothing but time. Uphold both.

### 8. Panel

- It changes a purchase: MEASURE 175 says only "larger guard", and "plexiglass" is the wrong plastic.
- **Not for everything.** The 35 mm lever in MEASURE 168 carries weights of 100 and 200 g. No 6 mm panel is needed there.
- **The panel is not a stop.** The tests used loose, blunt weights, not a bolted arm. The stops must keep the arm away from it, and people stay outside its reach anyway.

### 9. End date

The source is an opinion of some teams, whose robots differ from ours. A calendar date gives a reason to take the line off a robot that has not passed. Finding 7 already ends the line, motion by motion, with evidence.

### FAULTTREE, "hard stops"

COMMISSIONING 5 finds a slipping coupling by pushing on the end stop. Line 182 warns that a soft stop could look like a slip. So write: "padded stops for the heavy arm; the small-joint set-up test keeps its rigid stop". FALSESTOP 186 already says "soft stop" for the arm. The heavy coupling still has to be proven to 84 N·m by other means (BENCHDAY 7), so padded stops do not replace that proof.

## If only three things are done

1. Write the loading order and the stop rule per step into BENCHDAY and `steps.py`.
2. Set the drive's current limit per step, 20 A for holding.
3. Replace "nearly tight" by "short, measured slack" in `robot-stop-logic.md` and `standards/SECOND.md`, and add "feet carry weight" to OPENING.

## What I did not check

- The outside sources, except the ACE table. The press reports, the polycarbonate paper and the gantry papers were taken as given.
- The factor of 3 for the pad's peak force. My 87 N·m rests on it.
- Prices of panel, pads, rope and load sensor.
- Whether the real arm will have its weight at the hand. With the light arm the flange margin is smaller.
