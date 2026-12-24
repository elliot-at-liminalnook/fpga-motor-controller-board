# Attack on the start sequence

2026-12-23. Review of [start-sequence.md](start-sequence.md). I read the page, its cited counts and the programs it names. Nothing was run, built or measured. Joint numbers are model inputs or hand sums.

**Verdict: the main idea stands, the page cannot be coded yet.** Keeping the stop wire open until settings and angle are proven is right. But three rules can leave a healthy joint unable to start. The "small stroke" passes a brake that never opened. And the board has no way to know that the computer did its checks.

**Fix first:** 1, 2 and 3. Each is a change of wording or of one number, not of parts.

## What breaks

| # | Problem | Kind | Severity | Confidence |
|---:|---|---|---|---|
| 1 | A joint that stopped with its arm raised can never start again | stuck | blocks | high |
| 2 | Without a good record nothing can ever make one, not even on the first day | stuck | blocks | high |
| 3 | The small stroke passes a closed brake and a frozen joint sensor | unsafe pass | blocks | high for the sum, medium for a real joint |
| 4 | The board opens the brake on the computer's word alone | unsafe pass | high | high |
| 5 | A restart needs the branch under 5 V, and nothing drains it | stuck | high | high; half admitted on the page |
| 6 | The contactor test ends in a state only a power cycle leaves | stuck | high | high |
| 7 | "Branch switch opens again" cannot be judged as written | uncheckable | high | high |
| 8 | Precharge by voltage needs a reading the program does not have | hidden cost | medium | high |
| 9 | Reset tests, their order and the 5 s limit clash | contradiction | medium | high for the sum |
| 10 | A second joint on the board can run out of its 10 s | stuck | medium | high for the sum |
| 11 | The brake push may load the gear as well as the brake | unsafe pass | medium | low |
| 12 | "Not a number refuses" refuses healthy drives if all settings are compared | false refusal | low | high |
| 13 | Two start tests vanished, and one source label is too strong | bookkeeping | low | high |

### 1. Arm raised, brake closed: no way back

**Sequence.** The joint works with the arm level. Any fault closes the brake and resets the drive. A person starts again. Requirement 11 refuses, because the arm must hang within 5°. The brake is closed, so the arm cannot get there. Every later start ends the same way.

- This is the normal case: a loaded arm rarely stops hanging.
- A hand release is no way out. None is described for our brake ([stop-button](../followup/stop-button.md), finding 10). It would also move the arm more than 100 mrad, and requirement 9 then refuses.
- **The page contradicts itself.** Requirement 11 says "repeat after about 8 hours or a shift". The state table runs the push at every start.

**Fix.** Push only when the last passed push is older than 8 hours. Store its time beside the record. If a push is due and the arm is not hanging, use a separate, named "bring the arm down" order with its own rules. That order does not exist yet and must be written. Until then say: this start works only from a hanging arm.

**It also saves money.** Skipping the push saves 4.5 s and one 18 to 20 A action at most starts.

### 2. No record, no start, no record

**Sequence.** Requirement 9 refuses when the record is missing or not clean. The person compares the arm with its mark, as told. Then nothing happens: no requirement says how the person's answer enters the system. A record is saved only after a run. A run needs a record.

- A new joint has no record, so **the first start ever is refused**.
- Every power cut leads here, by design (requirement 13).
- Open question 2 may add every fault stop to that list.

**Fix.** Add a requirement "a person accepts the angle": what is typed, on what screen, which limit it must meet, what is logged. Its first version can be the scale reading of open question 9, refused if it differs from the computed angle by more than 100 mrad. The start button alone must not count (3 votes, [angle](../angle/SECOND.md) 4).

### 3. The small stroke sees a stuck brake as a very good joint

**What the test must find:** a drag of 1.8 N·m or more (requirement 15).

**Hand sum, stuck brake.**
- The drive pulls like a spring: 400 / 15² = 1.78 N·m per rad at the motor, integral part 0 (`joint/outside/data.py`, lines 21, 31, 35).
- A stroke of 50 mrad at the joint is 0.05 × 15 = 0.75 rad at the motor. If the motor cannot turn, the torque rises to 1.78 × 0.75 = 1.33 N·m.
- Its damping adds 0.069 N·m·s × 1.5 rad/s = 0.10 N·m. Total 1.43 N·m, **less than 1.8. The motor never moves.**
- On the way back the torque falls along the same line. Up and down differ only by the damping: half the difference is **0.10 N·m**.
- The limit is 0.7. A healthy joint may show 0.48. So the closed brake looks better than a healthy joint.
- Both sensors stand still, so they agree. The board's own path limit is 100 mrad and stays quiet.

**Hand sum, frozen joint sensor.** The motor travels at most 50 mrad. The refusal limit is 65 mrad of disagreement. If the two agreed at the start, a frozen sensor shows at most 50 and **passes**. It is caught only if they already differed by more than 15 mrad in the right direction.

**The stroke is also too short for a healthy joint.** Friction of 0.48 N·m holds the motor back by 0.48 / 1.78 / 15 = 18 mrad. Play takes up to 30. That leaves 50 − 18 − 30 = 2 mrad at the joint sensor. "Both sensors move" cannot be judged.

**What follows.** A fully closed brake is caught later, on the first real move, when the joint is 100 mrad (40 mm) off its path. A drag of 1.8 to 2.7 N·m is never caught ([brake-low-supply](../followup/brake-low-supply.md), sum 12), and it heats the brake.

**Fix.** Order 100 mrad and judge **travel**, not only torque:

| Reading | Healthy, worst | Drag 1.8 N·m | Frozen joint sensor | Refuse below |
|---|---:|---:|---:|---:|
| Motor travel | 100 − 18 = 82 mrad | 100 − 67 + 4 = 37 mrad | 82 mrad | 50 mrad |
| Joint sensor travel | 82 − 30 = 52 mrad | less than 37 mrad | 0 | 25 mrad |

- 67 mrad is 1.8 / 1.78 / 15. The 4 is the damping: 0.10 / 1.78 / 15.
- The hand then moves 40 mm. Up and down take 1 s each, inside the 4 s limit.
- These limits are my first values. Card A must confirm them.

### 4. Nobody makes sure the checks were done

**Sequence.** A program error skips the settings, the memory check or the push. The computer sends the "open" order. The board opens the brake.

- `decide.h`, state READY, asks for three things only: the open order, a warm watcher and a live angle.
- The page never says **which message** moves the board from PROVE to READY, or what the board checks before it obeys.
- So purpose 1 ("only after … each been checked in this start") is a promise about the computer, and no requirement tests it.

**Fix.** Add a requirement for the two steps. Split the proof by who can see it:

| The board can see it itself | It needs the computer's word |
|---|---|
| Fit check, fault 66 with no pulse, coil check, arm still during a push, push current in the drive's reports | Settings, memory check |

- The board refuses "open" unless its own column is complete **in this start**.
- For the other column the computer sends one message with the start's number, so an old one does not count.
- **Test:** leave out each step once. Every omission must end with the brake closed.

### 5. The branch stays full after a stop

**Sequence.** A drive resets while the joint runs. The page sends the joint "back to state 3 through a new start". A new start begins with requirement 1: branch below 5 V. The branch is still on, near 37.8 V. The screen says "Wait." Nothing discharges it, so waiting may not help.

- The page admits under requirement 19 that draining is "not solved". It does not say that this stops **every** restart.
- Today's program restarts with the branch on: it keeps the switch closed (`keep` in `sb_branch`). The page drops that without a word.
- A shared branch restarts only when all its joints are idle (`idle` in `stopboard.c`). The neighbour must be braked first.

**Fix.** Make draining a step before OFF. Switch off, then turn the 1.0 Ω clamp on for 6 ms.
- Two drives: 1.0 Ω × 2.4 mF = 2.4 ms. From 37.8 to 5 V takes 2.4 × ln(37.8 / 5) = 4.9 ms. Energy: ½ × 2.4 mF × 37.8² = 1.7 J.
- [leg-power](leg-power.md) already has such a DRAIN state.

### 6. The contactor test kills the start, and the robot

- Requirement 19 drops the main contactor in CHARGE. In the program that is state `B_DROP`. **It has no exit.** The comment in `stopboard.h` says only a power cycle ends it.
- The contactor feeds the whole robot, so starting one joint would take the supply from all others.
- As drawn, the board itself is fed through that contactor ([cutting](../stopboards/cutting.md)). The agreed repair moves the logic ahead of it, but leaves the brake supply behind it ([stopboards](../stopboards/SECOND.md) 7). So the 24 V rail that requirement 1 just approved goes away too.

**Fix.** Take this test out of the joint's start. Do it once at robot power-up, before any joint starts, with its own way back.

### 7. The branch switch test has no answer

- The row says "current and voltage follow the order". After a good cut the capacitors hold the branch near 37 V. STOPBOARD corrected this very point ("Do not judge the cut by the branch voltage").
- The drives are in reset, so almost no current flows before or after. A stuck switch and a good one look alike.

**Fix.** The drain of point 5 is the test. Under 5 V after 6 ms: the switch opened. Still near 37 V with about 38 A: it is stuck. A stuck switch then costs the clamp 37.8² / 1.0 × 6 ms = 8.6 J, against the 50 to 72 J it is rated for (STOPBOARD, `clamp_time`). This also replaces the separate 1 ms clamp test.

### 8. "2 V missing" needs a second voltmeter

- "Missing" is battery voltage minus branch voltage. The page itself counts "two readings".
- `signals.csv` lists volts before and after the switch. The program's pin list has **one** branch voltage input (PB0 in `pins.csv`), and `sb_raw` carries one.
- A fixed 37.8 V instead would refuse a half-empty battery.

**Fix.** Say that one analog pin and one divider must be added. "New electronic parts: none" is then wrong.

### 9. Reset tests do not fit into PROVE as written

- Requirement 19 resets the drive twice in PROVE. Each reset erases the position and closes the lock, so the work before it is lost. The page does not fix the order inside PROVE.
- If each of the three wakes repeats requirement 6 with a full settings read: 3 × (0.035 + 1.6) = **4.9 s**. The limit is 5 s. The state table says 0.2 to 2 s.

**Fix.** Do both reset tests first. Then run requirement 6 once: 0.1 + 1.6 = 1.7 s at least, even with the full read. Or do the reset tests once a day, like the delay chain.

### 10. Ten seconds is for one joint

- One start order wakes **every** joint of the board, up to four (`b->go` reaches each joint). Each may stay in READY for 10 s.
- Two pushes in turn: 0.17 + 2 × (4.5 + 0.1) = 9.4 s. The first joint's opening adds 0.8 s: 10.2 s. The second joint is refused.
- The page covers one joint, which is honest. But the limits live in a board built for four.

**Fix.** State it as a limit: one joint per start, or READY's time counts from that joint's own turn.

### 11. Does all of the push reach the brake?

- The push gives 1.5 N·m at the motor shaft. The gear hangs on the same shaft, with up to 0.48 N·m of friction in the model.
- If the gear carries that much, the brake sees 1.5 − 0.48 = 1.02 N·m. Holding 17.3 N·m needs 17.3 / 15 = 1.15 N·m. **A brake too weak for its load could pass.**
- Against this: a good brake turns 5° at most, and the gear's play may be larger than that. Then the gear carries little. Nobody has measured it.

**Fix.** List it under "false comfort". Settle it in the bench procedure: push with and without the gear attached.

### 12. Some correct settings are "not a number"

- moteus uses that value for "switched off" in about ten defaults, for example `max_power_W` and `default_velocity_limit` (`bldc_servo_structs.h` 530, 623).
- Requirement 7 refuses any such value. `conf.py`, `same`, does too. Open question 6 wants to compare **all** settings. Every healthy drive would then fail.

**Fix.** Refuse if the drive's value and the file's value are not both numbers or both "not a number". For every guard, the file itself may not hold "not a number".

### 13. Bookkeeping

- **Lost without a word:** STOPBOARD's list tests the 12 V rail and the power watcher's test input. The page neither places nor drops them. The second one also drops "run", so it belongs with the daily test.
- **Requirement 16, "3 votes":** the votes in [orders](../orders/SECOND.md) 3 are for refusing orders without a readable angle. "First order is the measured position" has no vote. The angle count lists the opposite, "stay here", with one vote.
- **States "exist in `decide.h`":** the names do, the times do not. The program enters RUN after about 20 ms of good pulses, not after 0.8 s. So the end-of-push check and the 600 ms wait fall into RUN, and nobody on the board enforces the wait.
- **The cost table is short.** It omits the longer opening push (`full` is 280 steps, 140 ms), the check at its end, the battery reading, the drain and the messages of point 4.

## What I tried and could not break

| Claim | Result |
|---|---|
| Lock after every start; any stop opens it | Holds. `joint.patch` 879 tests 2 flags of 7, and a stop calls `Acknowledge()` |
| Fault 66 and no pulse with the wire open | Holds by reading. The drive leaves "stopped", the next control step stops it, and starting up is not among the pulse states |
| A missing stop pin setting | Caught by the same test: the drive would start and give no fault 66 |
| Clearing the watcher on entering READY | Holds. `sb_step` wipes it, so the turn is counted anew |
| Precharge sums | 53 and 106 ms, 66 A, 4.8 W and 24 J are right |
| Settings tolerance | Matches `conf.py` |
| Opening push of 200 ms | mayr B.8981.EN p. 18 gives a 70 ms release time and allows 2 to 3 times that |
| 65, 100, 107 and 306 mrad | Match the angle count. With the sensor's worst error two of them shift by 1 mrad; no limit changes |
| Hours, 120 (60 to 280) | Match `hours.csv` |

## Costs that buy little

- **Push at every start:** see point 1. The cited guidance asks for 8 hours or a shift.
- **Two extra resets at every start:** each needs a wake and a new position. Daily is enough unless a reason is given.
- **Fit check in two places:** cheap, since the board already does the sum. But it is one sensor and one check, as the page says.

## Experiment cards

**Card A. Can the small stroke find a stuck brake?**
- *Why:* it is the last check before real orders.
- *Method:* virtual joint, start from a hanging arm. Plant a drag of 0, 1.0, 1.8, 2.7 and 7 N·m, and a frozen joint sensor. Strokes of 50 and 100 mrad.
- *Expected by hand:* at 50 mrad, a drag of 1.8 N·m or more gives a half difference near 0.10 N·m and passes. At 100 mrad the travel limits refuse 1.8 N·m and more, and the frozen sensor.
- *Would change our minds:* the 50 mrad stroke refuses 1.8 N·m, or the 100 mrad stroke refuses healthy machines.
- *Load, priority:* light, 1.

**Card B. Walk every stop back to a start.**
- *Why:* points 1, 2, 5 and 6 are all dead ends.
- *Method:* list each way a joint can stop, times arm hanging or not, record clean or not, branch full or empty. Search the board and computer rules for a path back to RUN with one person's actions.
- *Expected by hand:* as written, only "hanging, clean, empty" has a path.
- *Would change our minds:* a path I missed.
- *Load, priority:* light, 1. Do it before coding.

**Card C. Leave out one check at a time.**
- *Why:* point 4.
- *Method:* board program with a computer that skips one step per run.
- *Expected by hand:* today every omission still opens the brake.
- *Would change our minds:* any omission that is refused already.
- *Load, priority:* light, 1.

## Not checked

- The DGUV and mayr leaflets behind the factor 1.3 were not reopened. I relied on the brake count.
- What a drive in reset draws, and how fast a branch empties by itself: **unverified**.
- I read the programs. I did not run them.
