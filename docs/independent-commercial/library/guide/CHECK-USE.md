# Is the field guide useful? A critic's check

**Useful, yes. Fix five things first.** (1) Seven "missed" rules are partly followed. (2) Items 4, 8, 13 and 17 of the easy wins contain a wrong or incomplete number or step. (3) The brake and main-fuse edits are ranked too low. (4) The end stop is sized for a normal swing, not a runaway. (5) There is no rule for the battery, and none for ending the data bus.

*2026-12-23. Desk check of [FIELD-GUIDE](FIELD-GUIDE.md) and [EASY-WINS](EASY-WINS.md) against project pages and source code. Nothing was run, built or measured. Project numbers are simulation or hand sums. Another page, [CHECK-SOURCES](CHECK-SOURCES.md), checks the web sources; I did not repeat that.*

**Words.** *Bus:* the shared pair of data wires. *Termination:* a resistor at the end of the bus that stops signals bouncing back. *Yield:* the stress at which metal stays bent. *Middling brake:* 78 N·m at the joint. *Weak brake:* 60 N·m, the least the maker calls very likely.

## Fix these first

| # | Where | Problem | Change to |
|---:|---|---|---|
| 1 | Win 8, drive limits | On a loaded joint the limits can be wrong at every start, not only after a slip | Set the drive's angle from the output sensor first; do win 11 before win 8 |
| 2 | Win 17, steel shaft | Uses 120 N·m. Rule 8 uses 165, where the advised 650 MPa steel would bend | Settle the torque, then the steel |
| 3 | Win 13, shoulder brake | "At least 28" fails the guide's own 1.3 test when hot | At least 37 N·m cold. Size 80 (60 N·m) still passes |
| 4 | Win 4, stop distance | "98 to 145" compares two different brakes | 98 to about 125 mm, middling brake |
| 5 | Rule 10, end stop | 190 N·m is for 4.7 rad/s, not a runaway | State the speed; size again for the fastest possible swing |

### 1. Drive limits need a known zero

- The drive wakes knowing only the angle within one motor turn (moteus, `docs/guides/dual-encoders.md`, first point).
- Our range of ±70° is ±2.9 motor turns. So an arm resting at 60° (2.5 turns) can wake two or three turns out.
- Our robot computer keeps that offset to itself (`joint/host.py:38`). It does not correct the drive.
- Limits copied from the robot file would then be 48 to 72° off, or raise fault 39 on a healthy arm.
- **Fix:** set the position from the output angle, as `topics/STOPBOARD.md:241` already says. Or set `motor_position.output.reference_source`, which needs an output sensor wired to the drive. Neither has been tested here.
- *Evidence: code reading and maker's manual. Confidence: high for the cause, medium for the size.*

### 2. The shaft torque disagrees with itself

- [Gears](../gears/SECOND.md) gives 120 N·m and 517 MPa. That is the torque of a slipping brake.
- Rule 8 gives up to 165 N·m: the real arm at 4.7 rad/s with the strongest brake, without damping ([source](../followup/creeping-clamp.md)).
- Stress grows with torque: 517 × 165 ÷ 120 = **711 MPa, above 650**.
- One of the two is wrong for the shaft, or the steel is too weak. **Do not order until one figure is chosen.** With 165 and a margin of 1.3, the steel needs about 924 MPa.
- *Evidence: our hand sums. Confidence: high that they conflict, low on which is right.*

### 3. The shoulder brake minimum is only break-even

- 19.8 ÷ 0.7 = 28.3 N·m holds the load when hot, with nothing spare.
- Win 2 asks for 1.3 times: 19.8 × 1.3 = 25.7 N·m. Hot, that needs 25.7 ÷ 0.7 = **36.8 N·m cold**.
- [Motors](motors.md) rule 4 adds another 1.25: 46 N·m cold.
- **The knee is missing.** [Brake sizes](../followup/brake-sizes.md) puts it at 40 to 43 N·m in a deep crouch. Size 80 keeps 42 above 100 °C. That is no margin. Its own advice: keep the knee brake below 80 °C, or fit size 90. This belongs in win 13.

### 4. The stop-distance comparison

- The simulated 98 mm belongs to a middling brake. The matching hand sum is 95 mm, and 121 with the real arm. Carried over: **about 125 mm** ([true arm](../followup/true-arm.md)).
- The 145 comes from a sum with the weak brake. With that brake the pair is 108 and 146.
- So the old tables are about a fifth to a quarter short, not a third: 98 ÷ 125 = 0.78, and 108 ÷ 146 = 0.74.
- **The refusal cannot be coded yet.** `joint/outside/data.py` stores torque and inertia but no mass. Add a mass first. Without one, 0.18 kg·m² only means "at least 17.2 kg".

### 5. The end stop

- The sum itself is right: 9.2 J of motion + 6.7 J of push = 15.9 J. Then 1.2 × 15.9 ÷ 0.1 rad = 191 N·m.
- But 4.7 rad/s is the test speed. A runaway drive pushes all the way. By hand, 50 N·m over 1 rad adds 50 J before the stop.
- Then 1.2 × (50 + 6.7) ÷ 0.1 = **about 680 N·m**, ignoring gravity, friction and the drive's speed limit.
- The chapter says to use the software's top speed ([mechanics](mechanics.md) 3). The field guide dropped that line.
- **Fix:** print "at 4.7 rad/s only". Then reduce the possible speed, or give the stop more travel.

## Wrong or incomplete statuses

I searched the main pages for all 21 "missed" rules.

| Rule | Guide says | Should say | Evidence |
|---|---|---|---|
| 1. Think before a run | Missed | **Partly.** Expected answers are a project rule, and bench predictions are locked in advance. The "already known?" question is missing | `CLAUDE.md`, Verification; `topics/FIRSTJOINT.md:103` |
| 10. End stop | Missed | **Partly.** Damped stops are advised "anyway". Not sized, not on the parts list | `topics/HOLDARM.md:158` |
| 18. Brake at 1.3 | Missed | **Partly.** Bench day already asks 3.6 N·m at the motor, or 54 at the joint: 3.1 times the load. Only the start test is weak | `topics/BENCHDAY.md:35`, `:89` |
| 28. Aim at the measured angle | Missed at restart | **Partly.** The turn is set again before any order. The first target is not named | `topics/STOPBOARD.md:241`; `topics/RESETSTOP.md:11` |
| 29. Sign, zero, turn | Missed | **Partly.** Sign is tested on bench day. The one-turn trap and its cure are written down. The saved-angle check is not built | `topics/BENCHDAY.md:34`; `COMMISSIONING.md:106`; `topics/VIRTUALJOINT.md:118` |
| 34. Joint zeros first | Missed | **Partly.** A page advises learning the joint offsets first: carry error fell from 3.1 to 0.7 mm in simulation. No bench step exists | `topics/CAPSTONE.md:38-39` |
| 40. Weight table | Missed | **Partly.** Added weight was counted, 30 to 43.5 kg. Two part weights are old guesses | `topics/ROBOTPACK.md:34` |
| 31. Damping | Followed | **Partly.** The method is followed. The setting gives 0.43 for the real arm, below the rule's 0.7 | Rule 31's own text |

**New count: 15 followed, 23 partly or not yet known, 14 missed.** It was 16, 15 and 21.

**"Missed" stands for 2, 8, 13, 16, 21, 25, 27, 30, 35, 37, 39, 41, 47 and 50.** Three need a note:

- **27:** the gap is admitted (`topics/VIRTUALJOINT.md:117`) and a [new order format](../specs/order-format.md) is written. It is designed, not adopted.
- **37:** "no hand-position test" is true for hardware. A simulated reach error exists (`topics/CAPSTONE.md:38`).
- **2:** one page already noticed that 0.18 is far too small for a hip (`topics/ROBOTPACK.md:167`). Nobody carried it over.

**Lesson:** the project often knows a trap on one page and forgets it on the page a builder follows. Copying the line across is the cheapest win of all.

## The top 20, sum by sum

"Right" means I repeated the arithmetic. It does not prove the inputs.

| # | Sum | Result |
|---:|---|---|
| 1 | 17.3 ÷ 0.4 = 43 N | Right. Bench day indeed never mentions removing the motor |
| 2 | 1.3 × 17.3 = 22.5; ÷ 15 = 1.50 N·m | Right |
| 3 | 0.349 rad × 400 = 140 N·m | Right as a request, not as an outcome. See below |
| 4 | (17.28 ÷ 9.81)² ÷ 4.4 = 0.705 | Right. The 145 mm is not comparable |
| 5 | 1,582 to 146 is 91% | Right. One job alone supplies 1,171 of the 1,436 runs saved |
| 6 | Kd 25.5; 5.4 Hz; 7.6 and 4.8 Hz | Right. The advice clashes with itself. See below |
| 7 | 4.5° × 20 = 90 electrical degrees | Right |
| 8 | 70 × 15 ÷ 360 = 2.9 turns | Right. The step is unsafe alone |
| 9 | 776 Ω; 94 °C; 15,800 Ω; 35 °C at 25 °C | Right. moteus fixes 4050 in `fw/thermistor.h` |
| 10 | None | "An hour a joint" is 24 hours for the robot |
| 11 | 24° × 0.4 m = 168 mm | Right |
| 12 | None | - |
| 13 | 19.8 ÷ 0.7 = 28 | Right, but the wrong test |
| 14 | None | - |
| 15 | 1 − 0.05^(1/10) = 26% | Right. Twenty clean closings alone still allow 14% |
| 16 | None | - |
| 17 | 120 N·m | Clashes with 165 |
| 18 | 98 to 129 mm | Not repeated. It uses the same weak-brake sum as the 145 |
| 19 | 8 × 0.35 = 2.8 kg; 1.13 | Right |
| 20 | None | - |

All 20 scores follow from their stated inputs.

- **Win 3: a 20° jump should trip a fault.** 20° is 0.83 motor turn. Our settings list switches the drive off at 0.5 turn, about 0.54 at 15:1 (`topics/PACKAGE.md:150`). So the likelier harm is a dropped arm until the brake grips. The wider walking limit of about 1.3 turns would let the jump happen. The planned simulation should expect a fault.
- **Win 6: more damping makes the loop faster.** By hand, crossover rises from 4.2 Hz at today's Kd to 5.4 Hz. The aluminium shaft's spring is at 4.8 Hz. So **do not raise Kd on that shaft.** Fit steel, measure stiffness, then choose Kp and Kd together. A lower Kp is the other way out.

## Ranked too low or too high

**One scoring fault explains most of this.** Wins 13, 14 and 17 are charged for a part, although the listed job is a line of text. Win 2 is not charged for its test.

| Win | Now | Should be | Why |
|---|---|---|---|
| 13. Shoulder brake | 13th, 2.0 | **Joint 2nd, 4.0** | The edit is free: 5 × 1 × 0.8 ÷ 1. A brake must be bought anyway. It prevents buying the wrong one |
| 14. Main fuse in the drawing | 14th, 2.0 | **Joint 2nd, 4.0** | Same sum. It is one symbol on one line |
| 17. Torque table | 17th, 1.6 | **About 6th, 3.2** | The table is free. Split off the shaft order, which must wait |
| End stop | Outside | **A gate, not a score** | The page itself says it is needed before any powered swing. Print such duties above the ranking |
| 3. First target | 3rd, 4.0 | 3.2 | Its gain comes only with hardware, so readiness is 0.8 by the page's own scale |
| 8. Drive limits | 8th, 2.6 | After 11 | It depends on a proven zero |
| 15. Twenty closings | 15th, 1.9 | Lower, or reworded | The gain is in using the spread, not in ten more clicks. See below |
| 5. Three questions | 5th | Keep, but not as safety | It saves computer time only |

**Win 15 contradicts another page.** [ALREADY-KNOWN](ALREADY-KNOWN.md) job 13 advises ten cool clicks per brake. Both can be right. With ten, use mean + 4.0 standard deviations; with twenty, 3.3. [NIST's formula](https://www.itl.nist.gov/div898/handbook/prc/section2/prc263.htm) gives me 3.94 and 3.27 by hand, and NIST warns that it is rough at ten or fewer.

## Vague rules, made usable

| Rule | Problem | Say instead |
|---|---|---|
| 3 | "Fit to your own actuator" has no order or pass mark | "Weigh the arm, then fit friction from slow strokes both ways, then inertia from fast ones" (bench day's order) |
| 5 | "The worst three" of what? | "The three inputs that move your result most" |
| 17 | No sum | "Energy = ½ × inertia × speed². Compare it with ½ × C × (V_limit² − V_full²)" |
| 20 | Averaging is only hinted at | "Average the up and down currents" |
| 26 | The sum gives travel before the drive reacts, not the whole stop | Add "then add the slowing distance" |
| 30 | No safe fraction exists, so a builder cannot apply it | "Print both frequencies. If they are within a factor of 2, stop and measure stiffness." The factor 2 is my judgement |
| 46 | "Another chip" does not say what proves life | Move the "every task has reported" line into the rule itself |

**Too long for the bench.** The guide has 52 rules in nine groups. Add one card with the ten to use on the first joint: 44, 43, 10, 18, 29, 28, 13, 14, 49, 17.

## Well-known rules still missing

**A. Fuse at the battery, and check the fuse's direct-current voltage.**
- **Rule:** the first part after battery plus is a fuse rated above the full pack voltage, 37.8 V for nine cells.
- **Why:** many car-type fuses are rated 32 V. Above that they may fail to stop the current.
- **Fails when:** the short current exceeds the fuse's breaking rating, or an arc keeps the current below the melting level.
- **Strength:** strong for voltage; maker's specification.
- **Source:** Littelfuse MIDI 498 sheet, 32 V DC and 1,000 A (`docs/datasheets/littelfuse_midi_498.pdf`). Fuse beside the source: Mersen guide, as cited in [fuses](../battery/fuses.md), not reopened by me.
- **Check:** read the DC voltage printed on the fuse. One minute.
- **Our status: partly.** `topics/SHORT.md:125` rejected the 32 V part, and `:151` asks for a main fuse. The board drawing has none.

**B. Balance-charge a lithium pack, stay with it, and stop at 3 V a cell.**
- **Rule:** use a charger that watches each cell; never above 4.2 V or below 3 V a cell; never leave it charging alone.
- **Why:** pack voltage hides one bad cell.
- **Fails when:** a cell is already damaged. Watching does not prevent a fire.
- **Strength:** medium: university guidance with its own incidents. The cell maker's limits come first.
- **Source:** [MIT guidance](https://ehs.mit.edu/wp-content/uploads/2019/09/Lithium_Battery_Safety_Guidance.pdf), section 4.3, PDF p. 6.
- **Check:** read every cell voltage before and after a charge. Ten minutes.
- **Our status: missed** on the main pages. [Battery fires](../battery/fire.md) has it.

**C. Put 120 Ω at both ends of the data bus, and nowhere else.**
- **Rule:** with power off, high to low should then read about 60 Ω.
- **Why:** an open end reflects the signal, and errors look like random drive faults.
- **Fails when:** side branches are long. TI quotes at most 0.3 m at 1 Mbit/s; moteus data runs at 5.
- **Strength:** strong: the chip maker and the drive maker agree.
- **Source:** [TI SLLA270](https://www.ti.com/lit/an/slla270/slla270.pdf), sections 4.5 and 4.8. moteus `docs/reference/pinouts.md:25-36`: its drives contain no resistor, and runs over 0.5 m likely need both ends. The 60 Ω is arithmetic: two 120 Ω in parallel.
- **Check:** one meter reading, power off. One minute.
- **Our status: missed.** A search for "terminat" found it on no main page.

**Considered and left out:** "outer loop ten times slower" and "inertia matching". The chapters rejected both with reasons, and I agree.

## Limits

- I checked statuses by targeted searches of the main pages. A rule written in unusual words could have escaped me.
- My runaway and crossover figures are rough hand sums with our unmeasured inputs.
- I opened the sources for rules B and C, the MIDI 498 sheet, the NIST page and the moteus files named here. I did not reopen the guide's other web sources.
- This is not a safety assessment.
