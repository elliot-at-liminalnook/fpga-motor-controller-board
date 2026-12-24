# Second review: the stop button still hangs on one signal, and the board is no longer small

Attack on the repaired [small-stop-board.md](small-stop-board.md). 2026-12-23. Reading and hand sums only. Nothing was drawn, simulated, built or measured. Joint numbers are our simulation or estimates.

## Verdict

- **The first repair moved the hole, it did not close it.** PERMIT no longer depends on the latch. It now depends on one input and one signal, GO. If either sticks high, the stop button does nothing at this board: brake open, motor on.
- **The page fails its own test.** Open question 4 names the result that would change our minds: one stuck wire or chip that leaves "brake open and motor on after PERMIT falls". Its own fault row "PERMIT stuck high" is that result.
- **It is not small.** By our own block lists it needs about 32 to 36 chips and transistors per joint. The watching board needs about 15 per joint when four joints share it.
- **The guards added by the repairs are mostly untested at start.** They can be dead for months.
- **The core still stands:** two timers, two brake switches, a fast clamp, reset at once, supply later.
- **Do not simulate this version in the big comparison yet.** Fix M1 to M6 on paper first. Then count it against a version with a small processor (card B).

**Words.** *PERMIT, OPEN, ARM, latch, clamp, opening push:* as in the specification. *GO:* its name for "PERMIT high and rails good". *Hidden:* no listed test finds it. *Comparator:* a chip that says whether a voltage is above a limit. *Freewheel diode:* carries the coil current when the plus switch opens.

## Must fix

### M1. One stuck GO disconnects the stop button

| Step | What happens |
|---|---|
| Before | The PERMIT input chip, or the gate that makes GO, sticks high. Nobody sees it until the daily step 8 |
| Demand | A person presses the button. PERMIT falls |
| Board | Latch clear, both brake switches, reset, stop wire and supply-off all take their order from GO. None moves |
| Result | **Brake open, motor on.** Only the computer, or something outside this board, can end it |

- **If only the PERMIT input sticks,** the rail watchers still reach GO. If the GO gate sticks, they are lost too.
- **What could save it:** [robot-stop-logic](robot-stop-logic.md), requirement 32, gives the button a second contact that drops the main contactor. The small-board page never asks for it. It is slow: that page's hand sum is 0.31 s to grip, for a whole robot.
- **Repair:**
  1. Two separate input chips for PERMIT. One blocks the plus switch and works the reset. The other blocks the minus switch, opens the stop wire and clears the latch.
  2. No shared GO gate. Each half gets its own.
  3. Make the button's second contact to the contactor a requirement of this page.
  4. Report both halves, or a dead one stays hidden.
- **What the repair leaves:** the PERMIT wire itself is still single. Only the second contact covers a short on it (M2).
- *Type:* logic reading. *Confidence:* high for the logic as written. *Affects:* drawing, R7, fault table, question 4.

### M2. PERMIT touching OPEN also defeats the button

- Both wires come from the computer and probably share a cable. The page gives no voltage level for either.
- The button opens PERMIT. OPEN is still high, and through the short it holds PERMIT high.
- Result: **brake open, motor on,** until the computer drops OPEN. The page tells it to do so "whenever PERMIT is low". If it reads the shorted wire, it reads high.
- PERMIT touching 3.3 V does the same. Dropping OPEN then closes the brake, but the board still gives no reset. What 24 V does to the input is open (R22).
- If one PERMIT wire serves all joints, one such short defeats the button for all of them. The page does not say whether it is shared.
- **Repair:** state level, input current, pull-down and sharing for PERMIT, OPEN and ARM. Keep PERMIT away from every wire that is normally high. Let the computer read the button on its own contact.
- *Type:* logic reasoning. *Confidence:* high for the logic, unknown for the likelihood. *Affects:* R7, R22, fault table.

### M3. When the board loses power, the reset and the supply cut come together

- R19 demands at least 3 ms between them. The fault row "Board loses power" says all go "together". The two contradict each other.
- [RESETSTOP](../../topics/RESETSTOP.md), rule 2 (our simulation): a heavy joint at a normal 60 A reaches **57.2 V** when both come at once. The maker's limit is 54 V. With a stuck drive it is over 200 V. With 3 ms between them it is 42.6 V.
- The 57.2 V row is borderline: it assumes capacitors that keep 40 % of their marked value.
- A slow contactor obeys the rule by accident. A fast electronic switch does not.
- The larger board has the same gap and calls it "not solved yet".
- **Repair:** the outside switch must stay on for at least 3 ms after its order disappears, from its own stored energy. Write it as a requirement on that device.
- *Type:* our simulation plus reading. *Confidence:* high for the contradiction, medium for 57.2 V. *Affects:* R19, fault table.

### M4. The counter needs a clock, and one dead clock removes the guard as well

- R11a now wants the push "timed by a counter". A counter needs a clock. No clock is named, given a tolerance or counted.
- An ordinary resistor-capacitor clock may be no better than the ± 11 % timer it replaces. The limit is ± 10 %.
- If the 0.6 s check, the 3 s lock-out and the 2 s window use the same clock, a clock that stops during a push leaves 24 V on the coil **and** stops the check that should notice.
- The page prices that case at 105 to 127 mm of drop, against 16.
- **Repair:** name the clock and its tolerance. Time the 0.6 s check from a separate part.
- *Type:* logic reasoning. *Confidence:* high that the page is silent, medium for the consequence. *Affects:* R11a, R11e, part count.

### M5. A logic supply that is too high is still open, and it can hold everything at "run"

R6 has no levels, so the largest common failure has no design. The data sheets allow a first proposal:

| Limit | Proposal | Why |
|---|---|---|
| Too low | Stop below 3.0 V | The sheets give input limits for 3.0 to 3.6 V |
| Too high | Stop above 3.6 V | Same. The chips still work up to 5.5 V, so a watcher on the same rail can still act |
| Clamp | Keep the rail under 5.5 V, never above 6.5 V | 5.5 V is the operating limit, 6.5 V the absolute one |
| Dips | Any dip under 3.0 V clears the latch | The latch keeps its memory only down to 1.5 V |

- *Source:* TI [SN74LVC1G74](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) SCES794G, sections 6.1 and 6.3; [SN74LVC1G123](https://www.ti.com/lit/ds/symlink/sn74lvc1g123.pdf) SCES586E, section 5.1.
- *Open:* how fast a failed converter pulls the rail up, and whether clamp and fuse win.
- *Type:* maker's specification; the levels are our proposal. *Confidence:* high for the ratings. *Affects:* R6.

### M6. The new guards have no test at start

| Guard | Does a listed step prove it can act? |
|---|---|
| R5a, no push on a weak rail | No |
| R5b, trip on a sagging rail | No |
| R6, logic supply watcher | No |
| R11e, push too weak | No. Step 5 only shows that it does not complain |
| R11e, push stuck on | No, same |
| R23, 3 s lock-out | No. Step 6 waits 4 s and so avoids it |
| R10, eight edges | No. Step 3 tests silence, not one edge |
| Supply-off output | **Step 7 demands it, but R21 has no such report** |
| Direct PERMIT path | Only by hand after service. The working latch hides it in step 8 |

- **Repair:** add the supply-off state to R21. For the rest, either add a way to test each guard or list it openly as hidden. Every test input costs a wire.
- *Type:* reading. *Confidence:* high. *Affects:* self-test, R21.

## Should fix

| No. | Problem | Evidence | Repair |
|---|---|---|---|
| S1 | **1.1 A is too close to a missing push.** Holding voltage alone gives 8.8 / 8.05 = 1.09 A at −20 °C, and 1.00 A at 0 °C | mayr B.8981.EN pp. 13, 15; ± 10 % on 8 V. Hand sum | About 1.25 ± 0.1 A, to be tested. The weakest good push by hand: 21.6 V, coil at 120 °C, 171 ms, time constant 83 ms: 1.62 × 0.87 = 1.41 A |
| S2 | **An almost empty battery may lock the brake shut.** R5a wants 22.6 V to the end and gives no tolerance. With ± 0.3 V it may refuse at 22.9 V. An earlier page finds 22.7 to 23.5 V left at 3.4 A | [Low supply count](../followup/brake-low-supply-COUNT.md); estimate | State the tolerance. Decide at which battery level the robot must already sit |
| S3 | **The 8 V source is missing from the parts list.** A separate supply needs a switch for the push and a diode per joint. Chopping needs a clock and a correction | Question 6 leaves it open. At a fixed share, 21.6 to 26.4 V gives exactly 7.2 to 8.8 V: no room for any error | Choose, then count again |
| S4 | **A shorted diode there spreads.** If joints share the 8 V supply, one push puts 24 V on every held coil: four coils ask for about 10 A. The rail sags and all its joints stop | Logic reasoning | One 8 V source per joint, or a fuse and a diode check |
| S5 | **The freewheel diode has no fault row.** Open, it leaves the plus switch to absorb the coil's energy. We count 0.4 J when holding. The candidate switch is rated for 40 mJ, one pulse | TI [TPS1H200A-Q1](https://www.ti.com/lit/ds/symlink/tps1h200a-q1.pdf) SLVSEE0E, section 5.1 | Add the row. A destroyed plus switch leaves only the minus switch |
| S6 | **The lock-out can open a brake late.** OPEN rises during the 3 s, nothing happens, then the brake opens by itself. The computer may be moving the drive against a closed brake, or opening another one | The page does not say whether OPEN must fall again | OPEN raised during the lock-out is ignored until it falls. Report "push finished" |
| S7 | **The brake rule and the state table disagree.** The table lets OPEN act only after 8 good edges. The rule under the drawing lists latch, timer, GO and OPEN, not the edges | Reading | Add "good pulses seen" to the rule |
| S8 | **Nothing says what clears "pulses seen".** Never cleared, the next start trips at once. Stuck at "not seen", a silent drive closes the brake but gets no reset | Reading | Clear it when the latch clears; simulate the race |
| S9 | **Collecting 264 wires with bus chips may freeze PERMIT.** Such an output can hold its last state when the computer dies | Reasoning; no chip chosen | PERMIT never passes through a bus chip |
| S10 | **R5a must act faster than R5b.** Two pushes at once pull the rail down. R5a should end them before R5b trips every joint after 1 ms | R5a has no time | R5a within 0.2 ms, our proposal |
| S11 | **There is no operator light at all.** A person with the ARM button cannot see which joint is stopped, or why. One press re-arms every stopped joint | Search of the page | See below |
| S12 | **Slow supply ramps are not tested.** R9 switches 100 times, but not slowly | Reading | Add a ramp of 1 s and dips to 1, 2 and 2.8 V |

**About the light.** A lamp on the latch would lie in the worst case: with a stuck latch it shows "armed" while the brake is closed and the drive is in reset. With a stuck GO it also shows "armed", and that is true. Drive it from what happened: coil current gone **and** reset pin low. A dark lamp must never mean "safe". No light makes it safe to be within reach.

## Single failures

*"Demand" is the next moment a stop is needed. "Off" assumes a drive that obeys its reset; a failed driver chip needs the supply cut. "Lamp" is what a lamp on the latch **would** show; none is specified. "Start" and "daily" are the steps of the page's self-test. From the logic as written, not simulated.*

### Inputs and memory

| Failure | Motor on demand | Brake on demand | Lamp | Found |
|---|---|---|---|---|
| **PERMIT input or GO stuck high, button pressed** | **On** | **Open** | Armed | Daily |
| GO stuck low | Off at once | Closes | Stopped | At once |
| **PERMIT shorted to OPEN or to a supply** | **On** | **Open** | Armed | Perhaps at the next start: OPEN is then low and may pull PERMIT down. Depends on the output chips |
| PERMIT broken | Off, load drops onto the brake | Closes | Stopped | At once |
| OPEN stuck high, planned stop | Holds | Stays open | Armed | Next start: cannot arm |
| OPEN broken | **Works on against the brake** | Closes | Armed | Computer |
| ARM wire flickers | A stopped joint wakes without a person, brake closed | Closed | Armed | Nobody, unless the lamp is watched |
| Latch or its clear gate stuck "armed", drive silent | **No reset, no cut** | Closes through both timers | Armed | Start, step 7 |
| Same, button pressed | Reset and cut, but forgotten when PERMIT returns | Closes, may reopen | Armed | Start, step 7 |
| Latch stuck "stopped" | Off | Closed | Stopped | At once |
| "Pulses seen" stuck low | No reset for a silent drive, if the 2 s window has passed | Closes | Armed | Start, step 7 |
| Health wire broken, shorted, or its input stuck at a level | Off | Closes | Stopped | At once |
| Health wire open and noisy | **Frozen drive missed** | **Open** | Armed | Hidden |

### Timers

| Failure | Motor on demand | Brake on demand | Lamp | Found |
|---|---|---|---|---|
| W1 or W2 stuck on | Off, by the other | Closes | Stopped | Start, step 7 |
| W1 or W2 stuck off | Off | Closes | Stopped | At once |
| W1 or W2 slow | Off, by the other | Closes on time | Stopped | Hidden, harmless alone |
| Waking window never ends | A quiet drive stays powered | Closed | Armed | Daily, step 3 |
| Supply-off delay stuck "no" | Reset works, **supply never cut** | Closes | Stopped | Hidden: no report |
| Supply-off delay too short | Off, drive may see 57 V or more | Closes | Stopped | Hidden |
| Push timer stuck on, guard alive | Holds, then pushes a closed brake until the computer acts | Closes after 0.6 s | Armed | At once |
| **Push timer and guard share a dead clock** | Off | **Up to 81 ms to grip** | Stopped | Coil heat only |
| Push timer stuck off | Turns against a half-open brake, if the guard also misses it (S1) | Closed by the guard | Armed | At once |
| Lock-out dead | – | A loose OPEN wire may overheat the clamp | – | Hidden |

### Power side and supplies

| Failure | Motor on demand | Brake on demand | Lamp | Found |
|---|---|---|---|---|
| Plus switch or plus wire at 24 V | Off | Closes fast through the minus side. Above 1.45 A the guard acts earlier | Stopped | At once, or step 6 |
| Minus switch or clamp shorted, or minus wire to ground | Off | **Slow, 90 to 200 ms** | Stopped | Start, step 6 |
| Either switch open, or coil wire broken | Works on until the computer acts | Closes | Armed | Computer |
| Clamp open | Off | Closes. The minus switch may be destroyed, usually unseen | Stopped | Hidden |
| Freewheel diode open | Off | Closes. The plus switch may be destroyed | Stopped | Hidden |
| Freewheel diode shorted | Drops the 24 V rail | Closes, perhaps on every joint of that rail | Stopped | At once |
| Reset transistor open, or lead broken or at 3.3 V | Off through the stop wire if the program lives, else at the cut | Closes | Stopped | Start, step 4 or 7 |
| Reset transistor shorted | Off | Closes | Stopped | At once |
| Stop wire shorted low, or its transistor on | Off, by reset | Closes | Stopped | Hidden |
| Stop wire broken | Off | Closes | Stopped | At once |
| 24 V rail missing | Off, by R5b | Closes | Stopped | At once |
| R5b comparator stuck "good", rail sags | **Works on** | Drops out at an unknown level | Armed | Hidden |
| 8 V missing | Works on until the computer acts | Closes after the push | Armed | Computer |
| **Board without power** | Reset and cut **together** (M3) | Closes | Dark | At once |
| 3.3 V rises slowly | Reset held by the drive's own 3.3 V | Closed, if both switches have pull-downs (not stated) | Unclear | Not tested |
| 3.3 V dips for a moment | Stopped, if the watcher works | Closes | Stopped | At once |
| Same, watcher dead | **Unknown:** the latch may wake armed | Unknown | Unknown | Hidden |
| **3.3 V too high** | **Unknown, may stay on** | **Unknown** | Unknown | No design (M5) |
| Restart after any of these | Off until ARM | Closed until ARM and OPEN | Stopped | R9, correct on paper |

## Is it still small?

**Counted the same way for all three:** chips, transistors and diodes that do a job. Resistors, capacitors, connectors and converters are left out. My count from block lists, not from drawings. Confidence: medium for the order, low for exact numbers.

| | Plain relay (timer and bought brake module) | Small stop board, as specified | Watching board, without the supply cut |
|---|---:|---:|---:|
| Per joint | about 4 | **32 to 36**, before M1, M4 and S3 | 13, plus 9 shared by up to 4 joints |
| One joint | about 4 | 32 to 36 | 22 |
| Four joints | about 16 | **128 to 144** | **61** |
| Wires to the computer, per joint | about 2 | 11 | A bus |
| Program to prove | None | None on the board, but the computer runs its test | About 120 h |
| Hidden failures, by the project's lists | Few parts, but one stuck timer or module keeps the brake open until the next start | **About 15** (10 in the tables, 5 more in M6) | 6, listed in STOPBOARD |
| Stop button defeated by one part | Yes: the timer's clear path | Yes: GO (M1) | Not shown: its walk tests drive faults, not the button |

- **Watching board:** 9 shared = processor, three bus chips, U1 to U4, U11. 13 per joint = U5, U6, U12, Q1 to Q4, U7, U8, Q5, Q6, D5, D6. Source: [STOPBOARD](../../topics/STOPBOARD.md), blocks and "Each part, broken". Its angle chip, one more per joint, is left out.
- **Relay:** timer, input buffer, level shifter, module. Source: [relay page](../stopboards/relay.md), candidate A.
- **The hidden counts are not like for like.** STOPBOARD's six come from a computer walk over its parts. Mine come from reading.
- **What this means:** leaving out the processor saves the program, about 120 h by our own table. It does not save parts, wires or hidden failures.

**A better shape to compare.** Keep in plain hardware only what must end a stop: two timers, two PERMIT inputs, latch, reset, two brake switches, clamp. Give the push, levels, lock-out, window and reports to a small processor that can refuse to open the brake but can never hold it open. My rough count is 20 to 24 parts and about 4 wires per joint. That is an estimate, not a design.

## Do the three judges' reasons still hold?

| Reason | Holds? | Why |
|---|---|---|
| The relay leaves the motor on in 28 of 154 runs; a reset cures it | **Yes, on paper** | R14 and R18 do that. Still never simulated |
| The cure costs only about 276 − 220 = 56 hours | **No** | 276 was made for 22 to 25 parts. The page itself calls it too low. Nobody has a new figure |
| Doubled timers cure a stuck timer | **Yes** | I found no single timer that costs the brake |
| Stop memory | **Partly** | One latch. If it sticks, the stop is not remembered |
| No processor, so it is the small step | **No** | More parts than the watching board, even for one joint |
| A lying health signal defeats it: 119 of 154 for the relay, 25 with both boards | **Yes** | Unchanged. It remains the reason for the watching board |
| Fuse, main contactor and stop button must work without it | **Yes, and now essential** | With M1 it is the only thing left. The specification must repeat it |
| Watching board before a joint works unwatched | **Yes** | Nothing here changes it |
| Draw nothing yet | **Yes, more strongly** | M1 to M6 |

**In short:** the *function* the judges chose still makes sense. This *circuit* no longer earns their vote by being small and cheap. The 3 to 0 was for a guard whose parts nobody had counted.

## Attacked and not broken

| Claim | Check |
|---|---|
| PERMIT dips: under 5 µs ignored, 0.1 ms remembered | Possible with 10 kΩ and 2.2 nF: 22 µs × ln(3.3 / 1.2) = 22 µs to 22 µs × ln(3.3 / 0.89) = 29 µs. Levels at 3 V: TI SN74LVC1G17 sheet, VT− row |
| Health filter limit 1.48 V | Lowest rising threshold at 3 V, same sheet |
| R1, 0.44 to 0.55 ms | Table values give it. The curve, read by eye, may give 0.43 ms. The margin stays 2.1 |
| "Clear" wins over the ARM edge | SN74LVC1G74, table 8-1. Needs 2.7 ns, section 6.6 |
| Timer wakes quiet at power-up | SN74LVC1G123, p. 1, glitch-free reset |
| R3, 3.3 A at −20 °C | 9.55 × (1 − 0.00393 × 40) = 8.05 Ω; 26.4 / 8.05 = 3.3 A |
| TPS1H200A is too small | 2.5 A nominal, limit from 3.5 A, sections 5.3 and 5.5. Its own delay is up to 90 µs before the output even starts to fall, so read R13 as "orders within 0.1 ms" |
| Push 140 to 210 ms, 24 V and 8 V | mayr pp. 15, 18, opened again |
| R23, about 3 s | 125 K / 75 K/W = 1.7 W; 3.5 J / 1.7 W = 2.1 s |
| 3.35 A for four joints | 2.51 + 3 × 6.7 / 24 = 3.35 A |

## Experiment cards

*Proposals only. Any hardware step needs the owner's decision first.*

| Card | Why it matters | Method | By hand | Would change our minds | Load, priority |
|---|---|---|---|---|---|
| **A.** Does any one stuck signal leave brake open and motor on after PERMIT falls? | The stop button | Logic model. Force every signal high, then low, one at a time, in all five states. Short PERMIT to OPEN. Repeat with M1 repaired | As written: PERMIT input, GO and the short fail. Repaired: only a short on the PERMIT wire itself | The written logic already passes | light, 1 |
| **B.** Is a small processor the smaller board? | Decides which guard goes into the comparison | Count parts, wires, hidden failures and hours for the shape above, by the same rules | 20 to 24 parts, 4 wires | More than 32 parts, or a way for its program to hold the brake open | reading, 1 |
| **C.** Does the high-rail clamp win? | One failure could hold everything on | Circuit simulation: 24 V short into the 3.3 V converter, fuse and clamp, slow and fast | No basis for a number | Rail above 6.5 V for any time | light, 2 |

## Not checked

- Prices, hours beyond the sums above, the drive code, and the stored runs behind 28, 119 and 25 of 154.
- The brake's gate driver and its supply: neither is chosen on the page.
- Two failures at once, except where a hidden one is named.
- Data sheets were local copies. No web search was made.
